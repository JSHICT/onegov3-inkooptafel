"""Plek B, de uitleg: alles getest met een nepmodel. Er gaat in deze tests niets naar buiten."""

from __future__ import annotations

import copy
import json
from datetime import datetime, timezone

import pytest

from motor import CASES_DIR, bereken
from motor.regels import laad_case
from motor.uitleg import leg_uit, schone_invoer
from motor.uitleg.controle import Afgekeurd, controleer
from motor.uitleg.greenpt import NietBereikbaar, lees_sleutel
from motor.uitleg.invoer import toegestane_ids
from motor.uitleg import nepmodel
from motor.uitleg.uitleg import OngeldigeUitkomst

NU = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(scope="module")
def case():
    return laad_case(CASES_DIR / "ggd-forensisch.yaml")


@pytest.fixture(scope="module")
def uitkomst(case):
    return bereken(case, nu=NU)


def _model(antwoord):
    """Een nepmodel dat een vast antwoord geeft en onthoudt wat het kreeg."""
    gezien = {}

    def roep(inst, sleutel, berichten):
        gezien["inst"], gezien["sleutel"], gezien["berichten"] = inst, sleutel, berichten
        return antwoord(berichten) if callable(antwoord) else antwoord
    return roep, gezien


def _goed(berichten):
    invoer = json.loads(berichten[-1]["content"])
    ids = [e["id"] for e in invoer["eisen"]]
    return json.dumps({"samenvatting": f"Het niveau is {invoer['niveau']['seal']}.",
                       "alineas": [{"tekst": f"Eis {ids[0]} gaat naar het bestek.", "eis_ids": ids[:2]},
                                   {"tekst": "De rest volgt uit de regels.", "eis_ids": [ids[-1]]}]})


def _leg_uit(uitkomst, roep, tmp_path, **kw):
    return leg_uit(uitkomst, roep=roep, sleutel=lambda: "test-sleutel", nep=False,
                   logmap=tmp_path, nu=NU, **kw)


# ---------- schone invoer

def test_verstuurde_invoer_bevat_geen_aanschaf_organisatie_of_casenaam(case, uitkomst):
    invoer = schone_invoer(uitkomst)
    tekst = json.dumps(invoer, ensure_ascii=False)
    assert set(invoer) == {"niveau", "tellers", "eisen"}
    assert case["aanschaf"]["omschrijving"] not in tekst
    assert case["aanschaf"]["organisatie"] not in tekst
    assert case["aanschaf"]["kort"] not in tekst
    assert case["naam"] not in tekst
    assert "ggd" not in tekst.lower()
    assert "redenering" not in invoer["niveau"]


def test_verstuurde_invoer_heeft_per_eis_alleen_id_titel_lijst_reden(uitkomst):
    invoer = schone_invoer(uitkomst)
    t = uitkomst["tellers"]
    assert len(invoer["eisen"]) == t["eisen"] + t["actielijst"] + t["controleren"] + t["weggelaten"]
    for e in invoer["eisen"]:
        assert set(e) == {"id", "titel", "lijst", "reden"}
        assert e["lijst"] in {"bestek", "actielijst", "controleren", "weggelaten"}
        assert e["reden"]
    teksten = {r["tekst"] for k in ("eisen", "actielijst", "controleren", "weggelaten") for r in uitkomst[k]}
    alles = json.dumps(invoer, ensure_ascii=False)
    assert not any(len(t) > 80 and t in alles for t in teksten), "volledige eistekst meegestuurd"


def test_het_model_krijgt_precies_de_schone_invoer(uitkomst, tmp_path):
    roep, gezien = _model(_goed)
    _leg_uit(uitkomst, roep, tmp_path)
    assert json.loads(gezien["berichten"][-1]["content"]) == schone_invoer(uitkomst)
    assert gezien["berichten"][0]["role"] == "system"
    assert "niet" in gezien["berichten"][0]["content"].lower()


# ---------- controle

def test_goed_antwoord_gaat_door_de_controle(uitkomst, tmp_path):
    roep, _ = _model(_goed)
    u = _leg_uit(uitkomst, roep, tmp_path)
    assert u["status"] == "ok"
    assert u["alineas"] and all(a["eis_ids"] for a in u["alineas"])


def test_verzonnen_id_in_de_lijst_wordt_geweigerd(uitkomst, tmp_path):
    roep, _ = _model(json.dumps({"samenvatting": "Kort.",
                                 "alineas": [{"tekst": "Iets.", "eis_ids": ["SVB-A-DS-99"]}]}))
    u = _leg_uit(uitkomst, roep, tmp_path)
    assert u["status"] == "afgekeurd"
    assert u["melding"].startswith("De uitleg kwam niet door de controle")
    assert "SVB-A-DS-99" in u["melding"]
    assert "alineas" not in u


def test_verzonnen_id_in_de_tekst_wordt_geweigerd(uitkomst, tmp_path):
    echt = schone_invoer(uitkomst)["eisen"][0]["id"]
    roep, _ = _model(json.dumps({"samenvatting": "Zie ook JSHICT-AI-01.",
                                 "alineas": [{"tekst": "Iets.", "eis_ids": [echt]}]}))
    u = _leg_uit(uitkomst, roep, tmp_path)
    assert u["status"] == "afgekeurd" and "JSHICT-AI-01" in u["melding"]


@pytest.mark.parametrize("ruw", [
    "Hier is uw uitleg: het niveau is SEAL-3.",
    '{"samenvatting": "x", "alineas": [',
    '[{"tekst": "x", "eis_ids": ["SVB-A-DS-01"]}]',
    "",
])
def test_ongeldige_json_wordt_geweigerd(uitkomst, tmp_path, ruw):
    roep, _ = _model(ruw)
    u = _leg_uit(uitkomst, roep, tmp_path)
    assert u["status"] == "afgekeurd"
    assert u["melding"].startswith("De uitleg kwam niet door de controle")


def test_alinea_zonder_id_en_extra_velden_worden_geweigerd():
    ok = {"SVB-A-DS-01"}
    with pytest.raises(Afgekeurd, match="noemt geen eis-ID"):
        controleer(json.dumps({"samenvatting": "x", "alineas": [{"tekst": "y", "eis_ids": []}]}), ok)
    with pytest.raises(Afgekeurd, match="niet zijn gevraagd"):
        controleer(json.dumps({"samenvatting": "x", "alineas": [{"tekst": "y", "eis_ids": ["SVB-A-DS-01"]}],
                               "advies": "voeg eis toe"}), ok)
    with pytest.raises(Afgekeurd, match="te lang"):
        controleer(json.dumps({"samenvatting": "woord " * 200,
                               "alineas": [{"tekst": "y", "eis_ids": ["SVB-A-DS-01"]}]}), ok)


def test_codeblok_om_het_hele_antwoord_mag_weg():
    ruw = '```json\n{"samenvatting": "x", "alineas": [{"tekst": "y", "eis_ids": ["SVB-A-DS-01"]}]}\n```'
    assert controleer(ruw, {"SVB-A-DS-01"})["samenvatting"] == "x"


# ---------- zonder sleutel, zonder verbinding

def test_zonder_sleutel_nette_melding_en_niets_verstuurd(uitkomst, tmp_path):
    voor = copy.deepcopy(uitkomst)
    roep, gezien = _model(_goed)
    u = leg_uit(uitkomst, roep=roep, sleutel=lambda: None, nep=False, logmap=tmp_path, nu=NU)
    assert u["status"] == "geen_sleutel"
    assert u["melding"].startswith("Geen GreenPT-sleutel ingesteld")
    assert gezien == {}, "er is toch iets naar het model gestuurd"
    assert uitkomst == voor, "de selectie of de tellers zijn veranderd"
    assert not list(tmp_path.iterdir())


def test_uitleg_verandert_de_uitkomst_nooit(uitkomst, tmp_path):
    voor = copy.deepcopy(uitkomst)
    for antwoord in (_goed, "geen json"):
        roep, _ = _model(antwoord)
        _leg_uit(uitkomst, roep, tmp_path)
    assert uitkomst == voor


def test_niet_bereikbaar_geeft_nette_melding(uitkomst, tmp_path):
    def kapot(inst, sleutel, berichten):
        raise NietBereikbaar("geen verbinding (URLError)")
    u = _leg_uit(uitkomst, kapot, tmp_path)
    assert u["status"] == "niet_bereikbaar" and u["melding"].startswith("GreenPT niet bereikbaar")


def test_voorbeeldbestand_of_rommel_wordt_niet_uitgelegd(uitkomst):
    with pytest.raises(OngeldigeUitkomst):
        leg_uit({"eisen": []})
    nep = copy.deepcopy(uitkomst)
    nep["meta"]["voorbeeld"] = True
    with pytest.raises(OngeldigeUitkomst):
        leg_uit(nep)


# ---------- logboek

def test_logboek_heeft_invoer_antwoord_controle_en_geen_sleutel(uitkomst, tmp_path):
    roep, _ = _model(_goed)
    _leg_uit(uitkomst, roep, tmp_path)
    roep, _ = _model("geen json")
    _leg_uit(uitkomst, roep, tmp_path)
    bestand = tmp_path / "greenpt-20261209.jsonl"
    regels = [json.loads(r) for r in bestand.read_text(encoding="utf-8").splitlines()]
    assert len(regels) == 2
    assert regels[0]["controle"] == {"geslaagd": True, "reden": None}
    assert regels[1]["controle"]["geslaagd"] is False
    for r in regels:
        assert {"tijd", "model", "invoer", "antwoord", "controle", "prompt", "prompt_sha256"} <= set(r)
        assert r["invoer"] == schone_invoer(uitkomst)
    assert "test-sleutel" not in bestand.read_text(encoding="utf-8")


def test_voorbeeldregel_in_het_logboek_heeft_dezelfde_vorm():
    from motor import TEAM_DIR
    regel = json.loads((TEAM_DIR / "logboek" / "VOORBEELD.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert {"tijd", "model", "invoer", "antwoord", "controle", "finish_reason", "usage"} <= set(regel)
    # Een echte, goedgekeurde aanroep (9 december 2026), zonder sleutel en zonder aanschaftekst.
    assert regel["nepmodel"] is False and regel["controle"] == {"geslaagd": True, "reden": None}
    assert regel["finish_reason"] == "stop" and regel["denken"] == "none"
    assert set(regel["invoer"]) == {"niveau", "tellers", "eisen"}
    # De voorbeeldregel heeft de invoer zoals die nu wordt verstuurd: de bestek-teller heet 'bestek'.
    tellers = regel["invoer"]["tellers"]
    assert "eisen" not in tellers and {"bestek", "totaal_in_de_set"} <= set(tellers)
    invoer = regel["invoer"]
    controleer(regel["antwoord"], toegestane_ids(invoer), invoer=invoer)   # ook door de getallencontrole


# ---------- de aanroep: denken uit, JSON als antwoordvorm, en een duidelijke melding bij 'length'

def test_body_zet_denken_uit_en_vraagt_json():
    from motor.uitleg.greenpt import body_voor
    from motor.uitleg.uitleg import instellingen
    inst = instellingen()
    body = body_voor(inst, [{"role": "user", "content": "x"}])
    assert body["reasoning_effort"] == "none"
    assert body["response_format"] == {"type": "json_object"}
    assert body["model"] == inst["model"] and body["max_tokens"] == inst["max_tokens"]
    assert "sleutel" not in json.dumps(body).lower()


def test_wachttijd_is_20_seconden_voor_een_live_demo():
    from motor.uitleg.uitleg import instellingen
    assert instellingen()["wachttijd_seconden"] == 20


def test_time_out_geeft_niet_bereikbaar_op_het_scherm(uitkomst, tmp_path, monkeypatch):
    """Nep-urlopen die een time-out gooit, via de echte roep_aan: er gaat niets over het netwerk."""
    from motor.uitleg import greenpt
    gezien = {}

    def te_traag(verzoek, timeout):
        gezien["timeout"] = timeout
        raise TimeoutError("timed out")

    monkeypatch.setattr(greenpt.urllib.request, "urlopen", te_traag)
    u = leg_uit(uitkomst, roep=greenpt.roep_aan, sleutel=lambda: "nep-sleutel-voor-de-test",
                nep=False, logmap=tmp_path, nu=NU)
    assert gezien["timeout"] == 20
    assert u["status"] == "niet_bereikbaar"
    assert u["melding"].startswith("GreenPT niet bereikbaar (geen verbinding (TimeoutError))")
    assert "De eisenset hierboven is volledig" in u["melding"]


def test_roep_aan_stuurt_de_body_en_leest_finish_reason_en_usage(monkeypatch):
    """Nep-urlopen: er gaat niets over het netwerk."""
    from motor.uitleg import greenpt
    from motor.uitleg.uitleg import instellingen
    gestuurd = {}

    class Antw:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                               "usage": {"prompt_tokens": 10, "completion_tokens": 5}}).encode()

    def nep_urlopen(verzoek, timeout):
        gestuurd["body"] = json.loads(verzoek.data)
        gestuurd["kop"] = dict(verzoek.header_items())
        return Antw()

    monkeypatch.setattr(greenpt.urllib.request, "urlopen", nep_urlopen)
    a = greenpt.roep_aan(instellingen(), "test-sleutel", [{"role": "user", "content": "x"}])
    assert gestuurd["body"]["reasoning_effort"] == "none"
    assert gestuurd["body"]["response_format"] == {"type": "json_object"}
    assert "test-sleutel" not in json.dumps(gestuurd["body"])
    assert a.tekst == "{}" and a.finish_reason == "stop" and a.usage["completion_tokens"] == 5


def _uitgelopen_model(finish_reason, tekst=""):
    from motor.uitleg.greenpt import Antwoord
    usage = {"prompt_tokens": 1200, "completion_tokens": 2000,
             "completion_tokens_details": {"reasoning_tokens": 2000}}
    return lambda inst, sleutel, berichten: Antwoord(tekst=tekst, finish_reason=finish_reason, usage=usage)


@pytest.mark.parametrize("finish_reason, tekst", [("length", ""), ("length", '{"samenvatting": "Het ni'),
                                                   ("stop", "")])
def test_model_dat_uit_zijn_ruimte_loopt_geeft_een_duidelijke_melding(uitkomst, tmp_path, finish_reason, tekst):
    u = _leg_uit(uitkomst, _uitgelopen_model(finish_reason, tekst), tmp_path)
    assert u["status"] == "afgekeurd"
    assert u["melding"].startswith("Het model liep uit zijn ruimte")
    assert "2000" in u["melding"]
    assert "samenvatting" not in u


def test_logregel_heeft_finish_reason_en_tokens_maar_geen_sleutel(uitkomst, tmp_path):
    from motor.uitleg.greenpt import Antwoord
    usage = {"prompt_tokens": 1200, "completion_tokens": 900}

    def roep(inst, sleutel, berichten):
        return Antwoord(tekst=_goed(berichten), finish_reason="stop", usage=usage)
    assert _leg_uit(uitkomst, roep, tmp_path)["status"] == "ok"
    tekst = (tmp_path / "greenpt-20261209.jsonl").read_text(encoding="utf-8")
    regel = json.loads(tekst.splitlines()[0])
    assert regel["finish_reason"] == "stop" and regel["usage"] == usage
    assert regel["denken"] == "none" and regel["antwoordvorm"] == "json_object"
    assert "test-sleutel" not in tekst


# ---------- tellers met duidelijke namen, en de getallencontrole

def test_model_krijgt_de_bestekteller_als_bestek_en_een_kant_en_klaar_totaal(uitkomst):
    t, m = uitkomst["tellers"], schone_invoer(uitkomst)["tellers"]
    assert "eisen" not in m, "de teller 'eisen' werd gelezen als 'alle eisen'"
    assert m["bestek"] == t["eisen"] and m["actielijst"] == t["actielijst"]
    assert m["totaal_in_de_set"] == t["eisen"] + t["actielijst"] + t["controleren"]
    assert m["weggelaten_door_niveau"] + m["weggelaten_door_scope"] == m["weggelaten"]
    assert "eisen" in uitkomst["tellers"], "de uitkomst van de motor zelf verandert niet"


def _antwoord_met(tekst, invoer):
    eid = invoer["eisen"][0]["id"]
    return json.dumps({"samenvatting": "Samenvatting zonder getallen.",
                       "alineas": [{"tekst": tekst, "eis_ids": [eid]}]})


def _invoer_van(case):
    return schone_invoer(bereken(laad_case(CASES_DIR / f"{case}.yaml"), nu=NU))


# Echte foute zinnen uit de modeltest van 9 december (docs/MODELTEST.md, ronde 1).
@pytest.mark.parametrize("case, zin, fout", [
    ("bag-purmerend-seal3", "Van de 114 eisen uit de bibliotheek blijven er 38 over: 17 in het bestek "
     "en 21 op de actielijst.", "17"),
    ("bag-purmerend-seal3", "Op dit niveau horen 38 eisen: 27 in het bestek voor de leverancier, 21 op "
     "de actielijst die u zelf uitvoert.", "27"),
    ("bag-purmerend", "Van de 114 eisen uit de bibliotheek blijven er 17 over: 12 daarvan zet u zelf als "
     "opdrachtgever op de actielijst, 5 zijn eisen aan de leverancier in het bestek.", "5"),
    ("ggd-forensisch", "Er zijn 37 eisen opgenomen: 27 in het bestek voor de leverancier, 19 op de "
     "actielijst die u zelf regelt, en 10 die voorlopig blijven staan.", "27"),
    ("menging-ggd-ai-bestuur-seal4", "Er zijn 87 eisen: 60 in het bestek (aan de leverancier) en 27 op "
     "de actielijst (u regelt ze zelf).", "60"),
    ("menging-kantoorsuite-cloud", "Er zijn 38 eisen opgenomen: 26 in het bestek (die u aan de "
     "leverancier vraagt), 20 op de actielijst (die u zelf inricht).", "26"),
])
def test_een_verkeerd_getal_wordt_afgekeurd(case, zin, fout):
    invoer = _invoer_van(case)
    with pytest.raises(Afgekeurd, match=f"de uitleg noemt {fout}, maar dat getal komt niet uit de regels"):
        controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


# Echte goede zinnen uit dezelfde test: die moeten erdoor blijven komen.
@pytest.mark.parametrize("case, zin", [
    ("menging-hosting-zonder-cloud", "53 eisen zijn weggelaten, met een reden: 41 omdat ze bij een hoger "
     "niveau horen en 12 omdat ze niet bij deze aankoop passen. De bibliotheek telt 114 eisen."),
    ("menging-kantoorsuite-cloud", "Er zijn 38 eisen die in het bestek komen. Vier eisen blijven op de "
     "controleren-lijst staan tot u een antwoord heeft. De vier lijsten staan hieronder."),
    ("menging-kantoorsuite-cloud", "Ook vraagt u om een verwerkersovereenkomst volgens artikel 28 AVG "
     "(JSHICT-AVG-28) en een SOC 2 Type II of gelijkwaardig (SVB-B-OS-02), op niveau SEAL-3."),
    ("menging-zelf-beheerd-zonder-persoonsgegevens", "Van de 114 eisen in de bibliotheek blijven er 24 "
     "over: 4 komen in het bestek, 20 op uw eigen actielijst."),
])
def test_een_goed_getal_en_getallen_uit_de_eistitels_komen_erdoor(case, zin):
    invoer = _invoer_van(case)
    controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


@pytest.mark.parametrize("zin", [
    "Er staan geen eisen op de lijst controleren.",
    "Er is niets weggelaten door het niveau of door de scope.",
    "Er zijn 0 eisen in de lijst controleren.",          # mag nog steeds: 0 is een teller
])
def test_geen_en_niets_bij_een_lege_lijst_komen_door_de_controle(zin):
    invoer = _invoer_van("menging-ggd-ai-bestuur-seal4")   # controleren = 0, weggelaten = 0
    assert invoer["tellers"]["controleren"] == 0 and invoer["tellers"]["weggelaten"] == 0
    controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


# Echte foute zinnen uit ronde 3 (9 december) en vormen die erop lijken: 'geen' of 'niets' bij een
# lijst die niet leeg is.
@pytest.mark.parametrize("case, zin, lijst", [
    ("menging-kantoorsuite-cloud", "Er is niets weggelaten: 41 eisen vielen af door het niveau en 11 door "
     "de scope.", "weggelaten"),
    ("menging-zelf-beheerd-zonder-persoonsgegevens", "Er is niets weggelaten: 85 eisen vervielen door het "
     "niveau en 5 door de scope van deze aankoop.", "weggelaten"),
    ("menging-kantoorsuite-cloud", "Er staan geen eisen op de lijst 'controleren'.", "controleren"),
    ("ggd-forensisch", "Op de lijst controleren staan geen eisen.", "controleren"),
    ("bag-purmerend", "Er staan geen eisen op de actielijst.", "actielijst"),
    ("bag-purmerend", "Het bestek bevat geen eisen.", "bestek"),
])
def test_geen_bij_een_lijst_die_niet_leeg_is_wordt_afgekeurd(case, zin, lijst):
    invoer = _invoer_van(case)
    assert invoer["tellers"][lijst] > 0
    with pytest.raises(Afgekeurd, match=f"maar er staan {invoer['tellers'][lijst]} eisen bij {lijst}"):
        controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


@pytest.mark.parametrize("case, zin, goed", [
    # Echte zin uit ronde 4 (BAG op SEAL-2): klopt, want 0 door de scope en 85 door het niveau.
    ("bag-purmerend", "In totaal zijn 85 eisen weggelaten, allemaal door het niveau. Geen eisen zijn "
     "weggelaten door de scope.", True),
    ("bag-purmerend", "Door de scope is niets weggelaten.", True),
    ("bag-purmerend", "Geen eisen zijn weggelaten door het niveau.", False),             # 85
    ("menging-kantoorsuite-cloud", "Geen eisen zijn weggelaten door de scope.", False),  # 11
])
def test_geen_bij_weggelaten_door_scope_of_niveau_kijkt_naar_die_deelteller(case, zin, goed):
    invoer = _invoer_van(case)
    antwoord = _antwoord_met(zin, invoer)
    if goed:
        controleer(antwoord, toegestane_ids(invoer), invoer=invoer)
    else:
        with pytest.raises(Afgekeurd, match="weggelaten door"):
            controleer(antwoord, toegestane_ids(invoer), invoer=invoer)


@pytest.mark.parametrize("zin", [   # echte goede zinnen uit ronde 3: 'geen' slaat niet op een lijst
    "Ook zijn eisen weggelaten omdat uw bestuur geen extra autonomie heeft gevraagd.",
    "Een ander deel valt weg door de scope: er zit geen AI in de dienst en het proces is niet kritiek.",
    "Er is geen verzwarende factor, dus het blijft bij SEAL-3.",
    "U hoeft dus niets meer uit te zoeken voordat de selectie rond is.",
])
def test_geen_dat_niet_over_een_lijst_gaat_komt_erdoor(zin):
    invoer = _invoer_van("menging-kantoorsuite-cloud")     # alle lijsten niet leeg
    controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


def test_prompt_vraagt_geen_in_plaats_van_0_en_geen_herhaling():
    from motor import REGELS_DIR
    from motor.uitleg.uitleg import instellingen
    prompt = (REGELS_DIR / instellingen()["prompt"]).read_text(encoding="utf-8")
    assert '"geen eisen"' in prompt and 'niet "0 eisen"' in prompt
    assert 'nooit "geen" of "niets"' in prompt
    assert "Er is niets weggelaten" not in prompt, "dit voorbeeld nam het model letterlijk over (ronde 3)"


def test_prompt_vraagt_de_vier_aantallen_in_de_samenvatting_zonder_voorbeeldgetallen():
    from motor import REGELS_DIR
    from motor.uitleg.uitleg import instellingen
    prompt = (REGELS_DIR / instellingen()["prompt"]).read_text(encoding="utf-8")
    regel = next(r for r in prompt.split("\n- ") if r.startswith("de samenvatting noemt altijd vier aantallen"))
    for woord in ("bestek", "actielijst", "controleren", "weggelaten"):
        assert woord in regel
    # Les uit ronde 3a: geen voorbeeldzin met vaste getallen, die neemt het model over.
    import re
    assert not re.search(r"\d", regel), "geen vaste getallen in de regel over de samenvatting"
    assert "noem elk aantal één keer" in prompt


def test_uitgeschreven_aantal_wordt_ook_getoetst():
    invoer = _invoer_van("menging-kantoorsuite-cloud")     # controleren = 4
    with pytest.raises(Afgekeurd, match="zeven"):
        controleer(_antwoord_met("Zeven eisen blijven staan.", invoer), toegestane_ids(invoer), invoer=invoer)


def test_grens_een_bestaand_getal_bij_de_verkeerde_lijst_valt_niet_op():
    """Bekende grens: de controle toetst of een getal uit de tellers komt, niet bij welke lijst het
    hoort. DeepSeek schreef bij de GGD '19 eisen aan de leverancier (bestek)'; 19 is de actielijst.
    Met de teller 'bestek' in de invoer zou dit minder vaak moeten gebeuren (ronde 2 in MODELTEST.md)."""
    invoer = _invoer_van("ggd-forensisch")
    zin = "Van de 114 eisen blijven er 37 over: 19 eisen aan de leverancier (bestek)."
    controleer(_antwoord_met(zin, invoer), toegestane_ids(invoer), invoer=invoer)


def test_leg_uit_keurt_een_verkeerd_getal_af_met_de_reden(uitkomst, tmp_path):
    def fout(berichten):
        invoer = json.loads(berichten[-1]["content"])
        return _antwoord_met("Er zijn 99 eisen in het bestek.", invoer)
    roep, _ = _model(fout)
    u = _leg_uit(uitkomst, roep, tmp_path)
    assert u["status"] == "afgekeurd" and "de uitleg noemt 99" in u["melding"]


# ---------- nepmodel en sleutel lezen

def test_nepmodel_gaat_door_dezelfde_controle(uitkomst, tmp_path):
    u = leg_uit(uitkomst, nep=True, logmap=tmp_path, nu=NU)
    assert u["status"] == "ok" and u["nepmodel"] is True
    assert "Nepmodel" in u["samenvatting"]
    assert set(i for a in u["alineas"] for i in a["eis_ids"]) <= toegestane_ids(schone_invoer(uitkomst))
    assert u["model"] == nepmodel.NAAM


def test_sleutel_uit_omgeving_of_env_bestand(tmp_path):
    env = tmp_path / ".env"
    assert lees_sleutel("GREENPT_API_KEY", env, omgeving={}) is None
    env.write_text('# commentaar\nANDERS=x\nexport GREENPT_API_KEY="abc 123"\n', encoding="utf-8")
    assert lees_sleutel("GREENPT_API_KEY", env, omgeving={}) == "abc 123"
    assert lees_sleutel("GREENPT_API_KEY", env, omgeving={"GREENPT_API_KEY": "uit-omgeving"}) == "uit-omgeving"
