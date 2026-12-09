"""De IBD-lijst met kritieke processen van gemeenten (opdracht 71).

Een gekozen proces is ALLEEN informatie: het niveau verandert er niet door. Wat het niveau wel
kan verhogen, is het antwoord van de inkoper zelf op 'formeel_kritiek'.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from motor import bereken, ibd
from motor.stap1 import InvoerFout

TEAM = Path(__file__).resolve().parents[1]
BESTAND = TEAM / "regels" / "ibd-kritieke-processen.yaml"
NIVEAUS = ["SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]

# Een aankoop die zonder formele aanwijzing licht uitkomt: niet kritiek, korte uitval geen probleem.
LICHT = {"naam": "licht", "antwoorden": {"gevolg_72u": "beperkt", "noodoplossing": "ja",
                                          "B3": "meer-dan-40-werkuren", "B7": None, "V3": "nee", "V5": "nee"},
         "scope": {}}


def _licht(**extra):
    inv = {k: (dict(v) if isinstance(v, dict) else v) for k, v in LICHT.items()}
    inv["antwoorden"] = {k: v for k, v in inv["antwoorden"].items() if v is not None}
    for k, v in extra.items():
        if k == "antwoorden":
            inv["antwoorden"].update(v)
        else:
            inv[k] = v
    return inv


def test_zeventien_processen_met_geldige_scores():
    doc = ibd.lijst()
    assert [p["nr"] for p in doc["processen"]] == list(range(1, 18))
    for p in doc["processen"]:
        assert p["domein"] and p["proces"]
        for s in ibd.SCORES:
            assert isinstance(p[s]["score"], int) and 1 <= p[s]["score"] <= 5, (p["nr"], s)
            assert 0 < len(p[s]["tekst"].split()) <= 12, (p["nr"], s)


def test_geen_informatiesystemen_en_geen_overige_processen():
    tekst = BESTAND.read_text(encoding="utf-8")
    sleutels = {k for p in ibd.lijst()["processen"] for k in p}
    assert sleutels == {"nr", "domein", "proces", *ibd.SCORES}
    # productnamen uit de kolom 'Informatiesystemen' van de bron horen hier niet
    for naam in ("RAAS", "Key2", "civision", "Teams", "LCMS", "GBA-V"):
        assert naam not in tekst


def test_licentiekop_is_aanwezig():
    kop = "".join(r for r in BESTAND.read_text(encoding="utf-8").splitlines(keepends=True) if r.startswith("#"))
    kop = " ".join(kop.replace("#", " ").split())
    assert ('"Vereniging van Nederlandse Gemeenten / Informatiebeveiligingsdienst voor gemeenten", licentie '
            'onder: CC BY-NC-SA 4.0') in kop
    assert "DIT BESTAND valt daarom ook onder CC BY-NC-SA 4.0" in kop
    assert "Lijst kritieke processen gemeente BIO2" in kop and "versie 1.1" in kop
    assert "vertrekpunt voor de CISO" in kop
    bron = ibd.lijst()["bron"]
    assert bron["licentie"] == "CC BY-NC-SA 4.0"
    assert bron["naamsvermelding"] == "Vereniging van Nederlandse Gemeenten / Informatiebeveiligingsdienst voor gemeenten"


def _bag(**antwoorden):
    from motor.regels import laad_case
    c = laad_case(TEAM / "cases" / "bag-purmerend.yaml")
    a = {k: v for k, v in {**c["antwoorden"], **antwoorden}.items() if v is not None}
    return bereken({**c, "antwoorden": a})


def test_formeel_kritiek_geeft_kritiek_en_een_hoger_niveau():
    """De BAG: de proceseigenaar zegt 'kern' (SEAL-2). Is hetzelfde proces formeel als kritiek
    aangewezen (en geen oordeel ingevuld), dan wordt het kritiek en SEAL-3."""
    zonder = _bag()
    met = _bag(oordeel=None, formeel_kritiek=True)
    assert zonder["profiel"]["proceskritikaliteit"] == "kern" and zonder["niveau"]["seal"] == "SEAL-2"
    assert met["profiel"]["proceskritikaliteit"] == "kritiek"
    assert NIVEAUS.index(met["niveau"]["seal"]) > NIVEAUS.index(zonder["niveau"]["seal"])


def test_formeel_kritiek_maakt_het_niveau_zeker_in_plaats_van_voorzichtig():
    """Zonder oordeel en zonder formele aanwijzing houdt de tool voorzichtig SEAL-3 aan
    (niveau.yaml, bij_onbekend). Met formeel_kritiek is het hetzelfde niveau, nu met een reden."""
    zonder = bereken(_licht())
    met = bereken(_licht(antwoorden={"formeel_kritiek": True}))
    assert zonder["profiel"]["proceskritikaliteit"] != "kritiek"
    assert "voorzichtig" in zonder["niveau"]["herkomst"]
    assert met["profiel"]["proceskritikaliteit"] == "kritiek"
    assert "voorzichtig" not in met["niveau"]["herkomst"]
    assert met["niveau"]["seal"] == zonder["niveau"]["seal"] == "SEAL-3"


def test_het_oordeel_van_de_proceseigenaar_gaat_in_de_toets_voor():
    """toets.py van de starter (ongewijzigd): 'oordeel' wint van 'formeel_kritiek'. Daarom zegt
    het scherm bij de oordeelvraag dat de inkoper dan 'Kritiek' kiest."""
    assert _bag(formeel_kritiek=True)["profiel"]["proceskritikaliteit"] == "kern"
    js = (TEAM / "app" / "static" / "variant-c.js").read_text(encoding="utf-8")
    assert "v.id === 'oordeel' && antwoorden.formeel_kritiek === true" in js


def test_formeel_kritiek_nee_verandert_niets():
    assert bereken(_licht(antwoorden={"formeel_kritiek": False}))["niveau"] == bereken(_licht())["niveau"]


@pytest.mark.parametrize("nr", [1, 4, 9, 13, 17, ibd.GEEN])
def test_een_proces_kiezen_verandert_het_niveau_niet(nr):
    zonder = bereken(_licht())
    met = bereken(_licht(ibd_proces=nr))
    for veld in ("niveau", "profiel", "dacc", "tellers", "eisen", "weggelaten", "controleren", "actielijst"):
        assert met[veld] == zonder[veld], veld
    assert "ibd" not in zonder
    assert met["ibd"]["bron"]["licentie"] == "CC BY-NC-SA 4.0"
    if nr != ibd.GEEN:
        assert met["ibd"]["proces"]["nr"] == nr and "CISO" in met["ibd"]["melding"]
    else:
        assert met["ibd"]["proces"] is None


@pytest.mark.parametrize("fout", [0, 18, "3", True])
def test_een_onbekend_proces_geeft_een_nette_fout(fout):
    with pytest.raises(InvoerFout):
        bereken(_licht(ibd_proces=fout))


def test_het_model_stelt_proces_en_formeel_kritiek_niet_voor():
    from motor.voorstel.vragen import NIET_VOORGESTELD, alle_vragen
    assert {"ibd_proces", "formeel_kritiek"} <= set(NIET_VOORGESTELD)
    assert not {"ibd_proces", "formeel_kritiek"} & {v["id"] for v in alle_vragen()}


def test_het_scherm_vult_formeel_kritiek_niet_vooraf_in():
    """Alleen een klik van de inkoper zet formeel_kritiek; nergens anders in het scherm."""
    js = (TEAM / "app" / "static" / "variant-c.js").read_text(encoding="utf-8")
    plekken = re.findall(r"\.formeel_kritiek\s*=(?!=)", js)   # toewijzingen, geen vergelijkingen
    assert len(plekken) == 1
    assert "antwoorden.formeel_kritiek = optie.sleutel === 'ja'" in js


def test_export_noemt_proces_en_naamsvermelding():
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is er niet")
    uit = bereken(_licht(ibd_proces=4))
    import json
    script = ("const E=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d)"
              ".on('end',()=>process.stdout.write(E.maakMarkdown(JSON.parse(s))))")
    md = subprocess.run([node, "-e", script, str(TEAM / "app" / "static" / "export.js")],
                        input=json.dumps(uit), capture_output=True, text=True, encoding="utf-8", check=True).stdout
    assert "## Proces volgens de IBD (ter informatie)" in md
    assert "4. Uitbetalen uitkeringen en verstrekken voorschotten" in md
    assert "Vereniging van Nederlandse Gemeenten / Informatiebeveiligingsdienst voor gemeenten" in md
    assert "CC BY-NC-SA 4.0" in md
