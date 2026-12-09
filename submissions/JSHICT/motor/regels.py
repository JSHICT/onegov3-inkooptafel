"""De regels en de bibliotheek inlezen en controleren.

Een fout in een regelbestand geeft een duidelijke melding in plaats van een stille,
verkeerde uitkomst.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from inkooptafel import catalog

from . import BIBLIOTHEEK, REGELS_DIR

DOELGROEPEN = {"leverancier", "opdrachtgever", "beheerder"}
STERKTES = {"sterk", "middel"}
BIJ_TWIJFEL = {"controleren"}
SOORTEN = {"basis", "vervolg", "afgeleid"}


class RegelFout(ValueError):
    """Een regelbestand klopt niet."""


def _ja(w) -> bool:
    return w is True or w == "ja"


def _check_blokken(blokken, vlagnamen: set[str], waar: str, extra: set[str] = frozenset()) -> None:
    if not isinstance(blokken, list):
        raise RegelFout(f"{waar}: verwacht een lijst blokken (- een_van: ...)")
    for b in blokken:
        if not isinstance(b, dict) or not isinstance(b.get("een_van"), dict) or not b["een_van"]:
            raise RegelFout(f"{waar}: elk blok heeft de vorm '- een_van: {{vlag: ja}}'")
        for vlag in b["een_van"]:
            if vlag not in vlagnamen | extra:
                raise RegelFout(f"{waar}: onbekende vlag '{vlag}' (niet in vlaggen.yaml)")


@lru_cache(maxsize=1)
def vlaggen() -> dict:
    doc = catalog.load_yaml(REGELS_DIR / "vlaggen.yaml")
    vl = doc["vlaggen"]
    namen = set(vl)
    gezien: set[str] = set()
    for naam, v in vl.items():
        for veld in ("soort", "vraag", "uitleg", "kort"):
            if not v.get(veld):
                raise RegelFout(f"vlaggen.yaml: {naam} mist '{veld}'")
        if v["soort"] not in SOORTEN:
            raise RegelFout(f"vlaggen.yaml: {naam}: soort moet een van {sorted(SOORTEN)} zijn")
        if v["soort"] == "vervolg":
            if not v.get("toon_als") or not v.get("als_verborgen"):
                raise RegelFout(f"vlaggen.yaml: vervolgvraag {naam} heeft toon_als en als_verborgen nodig")
            _check_blokken(v["toon_als"], namen, f"vlaggen.yaml: {naam}.toon_als")
            for b in v["toon_als"]:
                for ouder in b["een_van"]:
                    if ouder not in gezien:
                        raise RegelFout(f"vlaggen.yaml: {naam} hangt af van '{ouder}'; zet die vraag eerder")
        gezien.add(naam)
    return doc


@lru_cache(maxsize=1)
def bibliotheek() -> list[dict]:
    """SVB-bibliotheek plus onze extra eisen, gecontroleerd tegen het starter-schema."""
    svb = catalog.load_yaml(BIBLIOTHEEK)["requirements"]
    extra = catalog.load_yaml(REGELS_DIR / "extra-eisen.yaml")["requirements"]
    alles = {"requirements": svb + extra}
    fouten = catalog.validate("requirements", alles)
    if fouten:
        raise RegelFout("bibliotheek past niet in requirements.schema.json:\n  " + "\n  ".join(fouten))
    ids = [r["id"] for r in alles["requirements"]]
    dubbel = {i for i in ids if ids.count(i) > 1}
    if dubbel:
        raise RegelFout(f"dubbele eis-ID's: {sorted(dubbel)}")
    return alles["requirements"]


@lru_cache(maxsize=1)
def voorwaarden() -> dict:
    """Per eis-ID: doelgroep, beoordeeld, applies_when, reden, citaat, sterkte."""
    vw = dict(catalog.load_yaml(REGELS_DIR / "voorwaarden.yaml")["eisen"])
    extra = catalog.load_yaml(REGELS_DIR / "extra-eisen.yaml")["eisen"]
    for k in extra:
        if k in vw:
            raise RegelFout(f"{k} staat zowel in voorwaarden.yaml als in extra-eisen.yaml")
    vw.update(extra)
    namen = set(vlaggen()["vlaggen"])
    status = {r["id"]: r.get("normative_status") for r in bibliotheek()}
    for eid, v in vw.items():
        waar = f"voorwaarden: {eid}"
        if eid not in status:
            raise RegelFout(f"{waar}: deze eis bestaat niet in de bibliotheek")
        if v.get("doelgroep") not in DOELGROEPEN:
            raise RegelFout(f"{waar}: doelgroep moet een van {sorted(DOELGROEPEN)} zijn")
        if v.get("beoordeeld") not in ("ja", "nee", True, False):
            raise RegelFout(f"{waar}: beoordeeld moet ja of nee zijn")
        if "applies_when" in v:
            _check_blokken(v["applies_when"], namen, waar)
            if status[eid] == "wettelijk" and not _ja(v.get("voorwaarde_uit_de_wet")):
                raise RegelFout(f"{waar}: een wettelijke eis mag geen scopevoorwaarde hebben")
            heeft_reden = bool(v.get("reden")) or all(b.get("reden") for b in v["applies_when"])
            if not heeft_reden:
                raise RegelFout(f"{waar}: een voorwaarde heeft een reden bij weglaten nodig")
            for veld in ("citaat", "citaat_uit"):
                if not v.get(veld):
                    raise RegelFout(f"{waar}: '{veld}' ontbreekt; geen citaat = geen voorwaarde")
            if v.get("sterkte") not in STERKTES:
                raise RegelFout(f"{waar}: sterkte moet sterk of middel zijn")
            for b in v["applies_when"]:
                if "bij_twijfel" not in b:
                    continue
                if b["bij_twijfel"] not in BIJ_TWIJFEL:
                    raise RegelFout(f"{waar}: bij_twijfel moet een van {sorted(BIJ_TWIJFEL)} zijn")
                if v.get("sterkte") != "middel":
                    raise RegelFout(f"{waar}: bij_twijfel hoort alleen bij sterkte middel; "
                                    "bij sterk noemt het citaat het kenmerk letterlijk en is er geen twijfel")
                if not (b.get("twijfel_reden") or "").strip():
                    raise RegelFout(f"{waar}: bij_twijfel heeft een twijfel_reden nodig")
    return vw


# Namen die niveau.yaml in 'als' mag gebruiken naast de vlaggen (de motor vult ze zelf in).
NIVEAU_EXTRA = {"B_score"}


def in_woorden(naam: str) -> str:
    """Een interne naam (vlag of B_score) als stukje zin voor de inkoper.

    Eén tabel: 'kort' in vlaggen.yaml voor de vlaggen, 'namen_in_zinnen' in begrippen.yaml voor
    de rest. Staat een naam nergens, dan liever een fout dan een technische naam in de uitkomst.
    """
    vl = vlaggen()["vlaggen"]
    if naam in vl:
        return " ".join(vl[naam]["kort"].split())
    tabel = begrippen().get("namen_in_zinnen") or {}
    if naam in tabel:
        return " ".join(str(tabel[naam]).split())
    raise RegelFout(f"geen gewone woorden voor '{naam}': zet hem in begrippen.yaml, namen_in_zinnen")


@lru_cache(maxsize=1)
def niveau() -> dict:
    doc = catalog.load_yaml(REGELS_DIR / "niveau.yaml")
    namen = set(vlaggen()["vlaggen"])
    for r in doc["profielregels"]:
        if r["profiel"] not in doc["koppeling"]:
            raise RegelFout(f"niveau.yaml: onbekend profiel {r['profiel']}")
        if r["als"]:
            _check_blokken(r["als"], namen, f"niveau.yaml: regel {r['naam']}", extra=NIVEAU_EXTRA)
            for blok in r["als"]:
                for naam in blok.get("een_van", {}):
                    in_woorden(naam)          # elke naam moet in gewone woorden kunnen
    af = doc.get("afwijken") or {}
    for veld in ("waarschuwing_lager", "weggelaten_door_lager"):
        tekst = af.get(veld) or ""
        if "{gekozen}" not in tekst or "{toets}" not in tekst:
            raise RegelFout(f"niveau.yaml: afwijken.{veld} ontbreekt of mist {{gekozen}} of {{toets}}")
    return doc


@lru_cache(maxsize=1)
def bronnen() -> dict:
    return {s["id"]: s for s in catalog.load("sources")["sources"]}


@lru_cache(maxsize=1)
def begrippen() -> dict:
    """De uitleg voor de lezer: begrippen, bronlabels en de zinnen op de actielijst.

    Hier staat geen enkele beslissing in; alleen hoe de uitkomst wordt opgeschreven.
    """
    doc = catalog.load_yaml(REGELS_DIR / "begrippen.yaml")
    for veld in ("begrippen", "bronnen_legenda", "actielijst_zinnen", "actielijst_redenen", "toetsredenen",
                 "namen_in_zinnen"):
        if not doc.get(veld):
            raise RegelFout(f"begrippen.yaml: '{veld}' ontbreekt of is leeg")
    for g in doc["begrippen"]:
        if not g.get("term") or not g.get("uitleg") or not (g.get("bron") or {}).get("bestand"):
            raise RegelFout(f"begrippen.yaml: begrip {g.get('term') or g} mist term, uitleg of bron")
        bron_id = g["bron"].get("bron_id")
        if bron_id and bron_id not in bronnen():
            raise RegelFout(f"begrippen.yaml: begrip {g['term']}: bron_id '{bron_id}' staat niet in data/sources.yaml")
    return doc


DEKKING = {"volledig", "gedeeltelijk"}


def sov_uit_label(label: str) -> list[str]:
    """De SOV-doelen die letterlijk in een source_label staan, bijv. 'EU | SOV-3 / SOV-6 | ...'."""
    return sorted(set(re.findall(r"SOV-[1-8]", label or "")))


@lru_cache(maxsize=1)
def kruisverwijzing() -> dict:
    """Per eis-ID: SOV-doel en koppelingen met GIBIT of de VNG-cloudhandreiking (S4).

    Verandert niets aan de selectie; het wordt alleen bij de eis in de uitkomst gezet.
    """
    doc = catalog.load_yaml(REGELS_DIR / "kruisverwijzing.yaml")
    bib = {r["id"]: r for r in bibliotheek()}
    docs = doc.get("bronnen") or {}
    for b, info in docs.items():
        if b not in bronnen():
            raise RegelFout(f"kruisverwijzing.yaml: bron '{b}' staat niet in data/sources.yaml")
        if not info.get("document") or not info.get("url"):
            raise RegelFout(f"kruisverwijzing.yaml: bron '{b}' mist document of url")
    for eid, e in (doc.get("eisen") or {}).items():
        waar = f"kruisverwijzing.yaml: {eid}"
        if eid not in bib:
            raise RegelFout(f"{waar}: deze eis bestaat niet in de bibliotheek")
        if "sov" in e and e["sov"] != sov_uit_label(bib[eid].get("source_label")):
            raise RegelFout(f"{waar}: sov {e['sov']} komt niet overeen met het source_label")
        for k in e.get("koppelingen", []):
            if k.get("bron") not in docs:
                raise RegelFout(f"{waar}: koppeling met onbekende bron '{k.get('bron')}'")
            for veld in ("plaats", "citaat"):
                if not (k.get(veld) or "").strip():
                    raise RegelFout(f"{waar}: '{veld}' ontbreekt; geen citaat = geen koppeling")
            if k.get("dekking") not in DEKKING:
                raise RegelFout(f"{waar}: dekking moet een van {sorted(DEKKING)} zijn")
        if not e.get("sov") and not e.get("koppelingen"):
            raise RegelFout(f"{waar}: geen sov en geen koppelingen; laat de eis dan weg")
    return doc


def kruisverwijzing_voor(eid: str, label: str) -> dict | None:
    """Het veld 'kruisverwijzing' voor één eis in de uitkomst, of None als er niets is."""
    doc = kruisverwijzing()
    e = (doc.get("eisen") or {}).get(eid)
    if not e:
        return None
    uit: dict = {}
    if e.get("sov"):
        uit["sov"] = list(e["sov"])
        uit["sov_herkomst"] = f"source_label '{label}' (EU Cloud Sovereignty Framework)"
    if e.get("koppelingen"):
        uit["koppelingen"] = [
            {
                "bron": k["bron"],
                "document": " ".join(doc["bronnen"][k["bron"]]["document"].split()),
                "plaats": k["plaats"],
                "url": doc["bronnen"][k["bron"]]["url"],
                "citaat": " ".join(k["citaat"].split()),
                "dekking": k["dekking"],
            }
            for k in e["koppelingen"]
        ]
    return uit


WOORDEN_MAX = 30  # richtlijn is ongeveer 25; de test houdt een kleine marge aan


@lru_cache(maxsize=1)
def gewone_taal() -> dict:
    """Per eis-ID één zin in gewone taal: wat de eis voor de inkoper betekent.

    Verandert niets aan de selectie; de zin komt alleen bij de eis in de uitkomst
    (veld 'betekent_voor_u'). Een eis zonder zin krijgt dat veld niet.
    """
    doc = catalog.load_yaml(REGELS_DIR / "eisen-in-gewone-taal.yaml")
    ids = {r["id"] for r in bibliotheek()}
    uit = {}
    for eid, zin in (doc.get("eisen") or {}).items():
        waar = f"eisen-in-gewone-taal.yaml: {eid}"
        if eid not in ids:
            raise RegelFout(f"{waar}: deze eis bestaat niet in de bibliotheek")
        zin = " ".join((zin or "").split())
        if not zin:
            raise RegelFout(f"{waar}: lege zin; laat de eis dan weg")
        if len(zin.split()) > WOORDEN_MAX:
            raise RegelFout(f"{waar}: {len(zin.split())} woorden; houd het bij ongeveer 25")
        uit[eid] = zin
    return uit


def actielijst_reden(geval: str) -> str:
    for r in begrippen()["actielijst_redenen"]:
        if r["geval"] == geval:
            return " ".join(r["zin"].split())
    raise RegelFout(f"begrippen.yaml: geen actielijst_reden voor '{geval}'")


def vergeet() -> None:
    """Lees de regelbestanden bij de volgende aanroep opnieuw in (na een wijziging in de YAML)."""
    for f in (vlaggen, bibliotheek, voorwaarden, niveau, bronnen, begrippen, kruisverwijzing,
              gewone_taal):
        f.cache_clear()


def laad_case(pad: Path) -> dict:
    return catalog.load_yaml(pad)
