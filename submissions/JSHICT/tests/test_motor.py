"""Tests op de regels en de motor. Draaien vanuit submissions/JSHICT:  python -m pytest

Elke testaankoop in cases/ wordt bij elke testronde opnieuw doorgerekend.
"""

from __future__ import annotations

import itertools
import re
from datetime import datetime, timezone
from pathlib import Path

import pytest

from motor import CASES_DIR, bereken, regels
from motor.regels import laad_case
from motor.stap1 import InvoerFout
from motor.voorwaarde import voorwaarde
from motor.vragen import effectieve_scope, zichtbare_vragen

NU = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
CASES = sorted(CASES_DIR.glob("*.yaml"))
LIJSTEN = ("eisen", "actielijst", "controleren", "weggelaten")


def uitkomst(naam: str) -> dict:
    return bereken(laad_case(CASES_DIR / f"{naam}.yaml"), nu=NU)


def blijft(u: dict) -> set[str]:
    return {r["id"] for k in ("eisen", "actielijst", "controleren") for r in u[k]}


@pytest.fixture(scope="module", params=CASES, ids=[p.stem for p in CASES])
def case(request) -> dict:
    return bereken(laad_case(request.param), nu=NU)


# ------------------------------------------------------------------ elke testaankoop

def test_spoor_is_leesbaar_en_de_technische_vorm_staat_ernaast(case):
    for k in LIJSTEN:
        for r in case[k]:
            assert len(r["spoor"]) == len(r["spoor_technisch"]) >= 1
            for zin in r["spoor"]:
                assert zin[0].isupper() and zin.rstrip().endswith((".", ":")), zin
                assert "->" not in zin and "_" not in zin and " = " not in zin, zin


def test_spoor_noemt_de_vraag_in_gewone_woorden():
    u = uitkomst("bag-purmerend-seal3")
    rec = next(r for r in u["eisen"] if r["id"] == "SVB-A-DS-03")
    assert "Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier." in rec["spoor"]
    assert any(t.startswith("voorwaarde leverancier_beheert_dienst = ja") for t in rec["spoor_technisch"])


def test_minstens_vijf_testaankopen():
    assert len(CASES) >= 5


def test_dezelfde_invoer_geeft_dezelfde_uitvoer(case):
    pad = next(p for p in CASES if laad_case(p)["naam"] == case["naam"])
    assert bereken(laad_case(pad), nu=NU) == case


def test_elke_eis_staat_in_precies_een_lijst(case):
    ids = [r["id"] for k in LIJSTEN for r in case[k]]
    assert len(ids) == len(set(ids)) == case["tellers"]["bibliotheek"] == len(regels.bibliotheek())


def test_elke_eis_heeft_een_bekende_bron(case):
    bekend = set(regels.bronnen())
    for k in LIJSTEN:
        for r in case[k]:
            assert r["bron"]["id"] in bekend, r["id"]


def test_elke_weggelaten_eis_heeft_een_nederlandse_reden(case):
    for r in case["weggelaten"]:
        assert r["soort"] in {"niveau", "scope"}
        assert r["reden"].strip(), r["id"]
        assert not re.search(r"\b(applies|only when|scope does not)\b", r["reden"]), r["id"]
        assert re.search(r"\b(de|het|een|is|geen|deze|u|uw)\b", r["reden"]), r["id"]


def test_wettelijke_eisen_vallen_nooit_weg_door_de_scope(case):
    for r in case["weggelaten"]:
        if r["status"] == "wettelijk" and r["soort"] == "scope":
            vw = regels.voorwaarden().get(r["id"], {})
            assert vw.get("voorwaarde_uit_de_wet") == "ja", f"{r['id']} viel weg door de scope"


def test_controleren_heeft_open_vragen_en_reden(case):
    for r in case["controleren"]:
        if r.get("open_vragen"):
            assert r["reden"].startswith("Blijft staan"), r["id"]
        else:
            # geen open vraag: dan is het een twijfelgeval (bij_twijfel: controleren)
            assert r.get("twijfel") and "Ga na of uw aankoop" in r["reden"], r["id"]


def test_uitvoer_volgt_het_contract(case):
    for veld in ("profiel", "niveau", "eisen", "weggelaten", "controleren", "actielijst",
                 "tellers", "voorstellen", "meta"):
        assert veld in case
    for veld in ("proceskritikaliteit", "B", "I", "V", "redenen"):
        assert veld in case["profiel"]
    for veld in ("seal", "herkomst", "redenering"):
        assert veld in case["niveau"]
    for veld in ("eisen", "weggelaten", "controleren", "actielijst", "bibliotheek"):
        assert veld in case["tellers"]
    for r in case["eisen"]:
        for veld in ("id", "titel", "tekst", "dimensie", "status", "doelgroep", "bron", "spoor"):
            assert veld in r
        assert {"id", "label", "url"} <= set(r["bron"]) and r["spoor"]
    for r in case["weggelaten"]:
        assert {"id", "titel", "soort", "reden"} <= set(r)
    for k in ("controleren", "actielijst"):
        for r in case[k]:
            assert {"id", "titel", "reden"} <= set(r)


# ------------------------------------------------------------------ de democases (M1)

ZEVEN_VERSCHILLEN = {
    "SVB-B-DS-02",  # sleutelbeheer buiten de cloudaanbieder
    "SVB-B-DS-06",  # extra datacontroles
    "SVB-B-DS-09",  # extra contracteisen bij bijzondere gegevens
    "SVB-B-OS-01",  # risicoanalyse statelijke dreigingen
    "SVB-B-OS-21",  # verstoringsscenario's
    "SVB-B-TS-06",  # alternatief landingspad
    "SVB-B-TS-12",  # herstel- en doorstartcomponenten
}
# Van die zeven rust het deel dat bij BAG niet klopt op de ABRO-bronlijn ("niet generiek voor
# iedere workload"), niet op de eistekst. Bij twijfel: controleren (besluit 9 december).
TWIJFEL_BIJ_BAG = {"SVB-B-DS-02", "SVB-B-OS-01"}


def test_bag_en_ggd_op_seal3_verschillen_precies_op_zeven_eisen():
    bag, ggd = uitkomst("bag-purmerend-seal3"), uitkomst("ggd-forensisch")
    assert bag["niveau"]["seal"] == ggd["niveau"]["seal"] == "SEAL-3"
    zeker = lambda u: {r["id"] for k in ("eisen", "actielijst") for r in u[k]}  # noqa: E731
    assert blijft(ggd) - zeker(bag) == ZEVEN_VERSCHILLEN
    assert blijft(bag) - blijft(ggd) == set()
    weg_bij_bag = {r["id"]: r["reden"] for r in bag["weggelaten"]}
    controle_bij_bag = {r["id"]: r for r in bag["controleren"]}
    assert set(controle_bij_bag) == TWIJFEL_BIJ_BAG
    for eid in ZEVEN_VERSCHILLEN - TWIJFEL_BIJ_BAG:
        assert weg_bij_bag[eid].strip()


def test_bag_komt_indicatief_uit_op_seal2_en_ggd_op_seal3():
    assert uitkomst("bag-purmerend")["niveau"]["seal"] == "SEAL-2"
    assert uitkomst("ggd-forensisch")["niveau"]["seal"] == "SEAL-3"


def test_wederverkoper_zet_beheerderseisen_op_de_actielijst():
    u = uitkomst("reseller-ggd-hn")
    actie = {r["id"] for r in u["actielijst"]}
    assert {"SVB-A-DS-02", "SVB-A-TS-02"} <= actie  # logging en back-up: dat doet u zelf
    weg = {r["id"] for r in u["weggelaten"] if r["soort"] == "scope"}
    assert {"SVB-A-DS-03", "SVB-A-OS-01", "SVB-A-TS-07"} <= weg


# ------------------------------------------------------------------ K1: onbekend

@pytest.mark.parametrize("vlag", ["cloud", "ai", "ketenkoppeling", "extra_eisen_bestuur",
                                  "gevoelige_gegevens", "leverancier_beheert_dienst"])
def test_onbekende_vlag_geeft_controleren_en_nooit_weggelaten(vlag):
    invoer = laad_case(CASES_DIR / "bag-purmerend-seal3.yaml")
    invoer["scope"][vlag] = None
    u = bereken(invoer, nu=NU)
    afhankelijk = {eid for eid, vw in regels.voorwaarden().items()
                   if any(vlag in b["een_van"] for b in vw.get("applies_when", []))}
    for r in u["weggelaten"]:
        if r["soort"] == "scope" and r["id"] in afhankelijk:
            # mag alleen weg als een ander blok zeker niet klopt
            vw = regels.voorwaarden()[r["id"]]
            fout = [b for b in vw["applies_when"] if vlag not in b["een_van"]]
            assert fout, f"{r['id']} viel weg terwijl '{vlag}' onbekend is"
    assert u["controleren"], "minstens een eis moet op controleren komen"
    for r in u["controleren"]:
        if r["id"] in TWIJFEL_BIJ_BAG and not r.get("open_vragen"):
            assert r.get("twijfel")  # staat er al om een andere reden
            continue
        assert vlag in r["open_vragen"]


def test_onbekend_bij_alles_laat_niets_wegvallen_door_scope():
    vl = regels.vlaggen()["vlaggen"]
    scope = {n: None for n, v in vl.items() if v["soort"] != "afgeleid"}
    u = bereken({"scope": scope}, nu=NU)
    assert u["tellers"]["weggelaten_scope"] == 0
    assert u["niveau"]["herkomst"] == "indicatief, voorzichtig"


# ------------------------------------------------------------------ AVG

def _avg(u: dict) -> str:
    for k in LIJSTEN:
        if any(r["id"] == "JSHICT-AVG-28" for r in u[k]):
            return k
    raise AssertionError("AVG-eis ontbreekt")


def test_persoonsgegevens_ja_met_verwerker_geeft_een_avg_eis_in_het_bestek():
    u = bereken({"scope": {"persoonsgegevens": True, "leverancier_beheert_dienst": True}}, nu=NU)
    assert any(r["bron"]["id"] == "avg" for r in u["eisen"])


def test_persoonsgegevens_ja_en_beheer_onbekend_geeft_controleren():
    u = bereken({"scope": {"persoonsgegevens": True}}, nu=NU)
    assert _avg(u) == "controleren"


def test_geen_verwerker_laat_de_avg_eis_weg_met_reden():
    u = bereken({"scope": {"persoonsgegevens": True, "leverancier_beheert_dienst": False}}, nu=NU)
    weg = {r["id"]: r for r in u["weggelaten"]}
    assert "verwerker" in weg["JSHICT-AVG-28"]["reden"]


def test_persoonsgegevens_nee_laat_de_avg_eis_weg_met_reden():
    u = bereken({"scope": {"persoonsgegevens": False, "leverancier_beheert_dienst": True}}, nu=NU)
    weg = {r["id"]: r for r in u["weggelaten"]}
    assert "28 AVG" in weg["JSHICT-AVG-28"]["reden"]


# ------------------------------------------------------------------ de vragenboom

def _alle_scopes():
    namen = [n for n, v in regels.vlaggen()["vlaggen"].items() if v["soort"] != "afgeleid"]
    for combi in itertools.product([True, False, None], repeat=len(namen)):
        yield dict(zip(namen, combi))


def test_vragenboom_toont_geen_vraag_waarvan_toon_als_niet_klopt():
    vl = regels.vlaggen()["vlaggen"]
    getest = 0
    for scope in _alle_scopes():
        waarden, _, getoond = effectieve_scope(scope)
        for vraag in getoond:
            v = vl[vraag["vlag"]]
            assert v["soort"] != "afgeleid"
            if v["soort"] == "vervolg":
                zichtbaar, *_ = voorwaarde(v["toon_als"], waarden, onbekend_is_waarde=True)
                assert zichtbaar is True, (vraag["vlag"], scope)
        getoonde_namen = {g["vlag"] for g in getoond}
        for naam, v in vl.items():
            if v["soort"] == "basis":
                assert naam in getoonde_namen
            if v["soort"] == "vervolg":
                zichtbaar, *_ = voorwaarde(v["toon_als"], waarden, onbekend_is_waarde=True)
                assert (naam in getoonde_namen) == zichtbaar, (naam, scope)
        getest += 1
    vragen = sum(1 for v in vl.values() if v["soort"] != "afgeleid")
    assert getest == 3 ** vragen


def test_cloudvraag_verdwijnt_bij_eigen_beheer_en_opgegeven_antwoord_telt_niet():
    assert "cloud" not in zichtbare_vragen({"leverancier_beheert_dienst": False})
    assert "cloud" in zichtbare_vragen({"leverancier_beheert_dienst": None})
    waarden, herkomst, _ = effectieve_scope({"leverancier_beheert_dienst": False, "cloud": True})
    assert waarden["cloud"] is False and "genegeerd" in herkomst["cloud"]


def test_kritiek_proces_wordt_afgeleid_en_niet_gevraagd():
    with pytest.raises(InvoerFout):
        bereken({"scope": {"kritiek_proces": True}}, nu=NU)
    u = bereken({"antwoorden": {"formeel_kritiek": True}}, nu=NU)
    assert u["scope"]["kritiek_proces"] is True
    assert "kritiek_proces" not in {g["vlag"] for g in u["vragen"]}


def test_geheim_in_de_toets_maakt_gevoelige_gegevens_ja():
    u = bereken({"antwoorden": {"V3": "ja"}, "scope": {"persoonsgegevens": False}}, nu=NU)
    assert u["profiel"]["V"] == "geheim" and u["scope"]["gevoelige_gegevens"] is True


# ------------------------------------------------------------------ de regels zelf

def test_elk_eis_id_in_de_regels_bestaat_in_de_bibliotheek():
    ids = {r["id"] for r in regels.bibliotheek()}
    assert set(regels.voorwaarden()) <= ids


def test_k3_alle_a_eisen_en_twintig_b_eisen_zijn_beoordeeld():
    vw = regels.voorwaarden()
    bib = {r["id"]: r for r in regels.bibliotheek()}
    a = [i for i, r in bib.items() if r.get("profile") == "A" and r["source"] != "avg"]
    assert all(vw[i]["beoordeeld"] == "ja" for i in a) and len(a) == 28
    b = [i for i, v in vw.items() if i.startswith("SVB-B-") and v["beoordeeld"] == "ja"]
    assert len(b) == 20


def test_wettelijke_svb_eisen_hebben_geen_voorwaarde():
    for r in regels.bibliotheek():
        if r.get("normative_status") == "wettelijk":
            vw = regels.voorwaarden().get(r["id"], {})
            assert "applies_when" not in vw or vw.get("voorwaarde_uit_de_wet") == "ja", r["id"]


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().strip(".").lower()


def test_citaten_uit_de_eistekst_staan_echt_in_de_eistekst():
    bib = {r["id"]: r for r in regels.bibliotheek()}
    for eid, vw in regels.voorwaarden().items():
        if vw.get("citaat_uit") != "eistekst":
            continue
        tekst = _norm(bib[eid]["text"])
        for stuk in re.split(r"\[[^\]]*\]", vw["citaat"]):
            if _norm(stuk):
                assert _norm(stuk) in tekst, f"{eid}: '{stuk.strip()}' staat niet in de eistekst"


def test_niveau_afwijken_vraagt_een_reden():
    with pytest.raises(InvoerFout):
        bereken({"niveau_keuze": "SEAL-4"}, nu=NU)
    u = bereken({"niveau_keuze": "SEAL-4", "niveau_reden": "kroonjuweel"}, nu=NU)
    assert u["niveau"]["seal"] == "SEAL-4" and u["niveau"]["herkomst"] == "eigen keuze"


def test_een_regel_aanpassen_verandert_de_uitkomst(monkeypatch):
    """Onderhoud (S5): een andere voorwaarde in de regels geeft een andere uitkomst."""
    basis = uitkomst("bag-purmerend-seal3")
    assert "SVB-B-DS-07" in {r["id"] for r in basis["weggelaten"]}
    origineel = regels.voorwaarden()
    aangepast = dict(origineel)
    aangepast["SVB-B-DS-07"] = {k: v for k, v in origineel["SVB-B-DS-07"].items() if k != "applies_when"}
    monkeypatch.setattr(regels, "voorwaarden", lambda: aangepast)
    nieuw = uitkomst("bag-purmerend-seal3")
    assert "SVB-B-DS-07" in {r["id"] for r in nieuw["eisen"]}


def test_onbekende_vlag_in_de_scope_is_een_fout():
    with pytest.raises(InvoerFout):
        bereken({"scope": {"maatwerk": True}}, nu=NU)


MACHINETAAL = re.compile(r"bepaald door|proceskritikaliteit|stap 1|->|^[BIV] \S+:|_")


def test_profielredenen_zijn_zinnen_voor_een_inkoper(case):
    p = case["profiel"]
    assert p["redenen"] and p["redenen_technisch"]
    for zin in p["redenen"]:
        assert not MACHINETAAL.search(zin), zin
        assert zin[0].isupper() and zin.endswith("."), zin
    # De technische vorm blijft bewaard, voor wie de toets wil nalopen.
    assert p["redenen_technisch"][0].startswith("proceskritikaliteit ")


def test_afgeleide_vraag_heeft_een_gewone_herkomst(case):
    herkomst = case["scope_herkomst"]["kritiek_proces"]
    assert herkomst.startswith("Niet gevraagd, maar afgeleid uit de classificatietoets.")
    assert not MACHINETAAL.search(herkomst), herkomst


@pytest.mark.parametrize("pad", CASES, ids=[p.stem for p in CASES])
def test_geen_repopad_in_wat_een_inkoper_leest(pad):
    c = laad_case(pad)
    for veld in (c.get("niveau_reden") or "", c.get("naam") or "", str(c.get("aanschaf") or "")):
        assert not re.search(r"docs/|\.md\b|par\. \d", veld), f"{pad.name}: {veld}"


def test_cases_staan_in_eigen_map():
    assert all(Path(p).parent == CASES_DIR for p in CASES)


# ------------------------------------------------------------------ bij twijfel: controleren

def test_twijfelgeval_gaat_naar_controleren_met_abro_reden():
    u = uitkomst("bag-purmerend-seal3")  # cloud ja, geen gevoelige gegevens, proces niet kritiek
    weg = {r["id"] for r in u["weggelaten"]}
    controle = {r["id"]: r for r in u["controleren"]}
    for eid in TWIJFEL_BIJ_BAG:
        assert eid not in weg, f"{eid} viel weg terwijl het een twijfelgeval is"
        r = controle[eid]
        assert r["twijfel"] is True and "open_vragen" not in r
        assert "de ABRO zegt dat deze maatregel niet voor iedere dienst nodig is" in r["reden"]
        assert r["reden"].endswith("Ga na of uw aankoop zo'n geval is.")
        assert any("twijfelgeval" in s for s in r["spoor"])
        assert any("bij_twijfel: controleren" in s for s in r["spoor_technisch"])


def test_twijfel_geldt_niet_voor_het_harde_deel_van_de_voorwaarde():
    # Geen cloud: dat deel staat letterlijk in de eistekst en laat de eis gewoon wegvallen.
    invoer = laad_case(CASES_DIR / "bag-purmerend-seal3.yaml")
    invoer["scope"]["cloud"] = False
    u = bereken(invoer, nu=NU)
    weg = {r["id"]: r for r in u["weggelaten"]}
    for eid in TWIJFEL_BIJ_BAG:
        assert weg[eid]["soort"] == "scope" and "geen clouddienst" in weg[eid]["reden"]


def test_twijfel_met_open_vraag_noemt_beide():
    invoer = laad_case(CASES_DIR / "bag-purmerend-seal3.yaml")
    invoer["scope"]["cloud"] = None
    u = bereken(invoer, nu=NU)
    r = {x["id"]: x for x in u["controleren"]}["SVB-B-DS-02"]
    assert r["open_vragen"] == ["cloud"] and r["twijfel"] is True
    assert r["reden"].startswith("Blijft staan") and "Daarnaast:" in r["reden"]


def test_bij_twijfel_alleen_bij_sterkte_middel():
    for eid, vw in regels.voorwaarden().items():
        for b in vw.get("applies_when", []):
            if "bij_twijfel" in b:
                assert vw["sterkte"] == "middel" and b["twijfel_reden"].strip(), eid


# ------------------------------------------------------------------ eisen in gewone taal

def test_betekent_voor_u_bij_beoordeelde_eisen_en_nergens_anders():
    beoordeeld = {eid for eid, vw in regels.voorwaarden().items() if vw.get("beoordeeld") in ("ja", True)}
    assert len(beoordeeld) == 49 and set(regels.gewone_taal()) == beoordeeld
    u = uitkomst("menging-ggd-ai-bestuur-seal4")  # SEAL-4: alle eisen in beeld
    gezien = set()
    for k in LIJSTEN:
        for r in u[k]:
            if r["id"] in beoordeeld:
                assert r["betekent_voor_u"].strip(), r["id"]
                gezien.add(r["id"])
            else:
                assert "betekent_voor_u" not in r, r["id"]
    assert gezien == beoordeeld


def test_gewone_taal_is_kort_en_spreekt_u_aan():
    for eid, zin in regels.gewone_taal().items():
        assert len(zin.split()) <= 30, eid
        assert re.search(r"\b[Uu]w?\b", zin), f"{eid}: spreek de lezer aan met u"
