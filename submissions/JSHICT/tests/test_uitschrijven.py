"""De knop 'Uitschrijven' bij vraag 1 (motor/uitschrijven.py, POST /api/uitschrijven).

De harde regel: het model verzint geen feiten. Een signaalwoord buiten de haken dat niet in de
invoer stond, en de uitkomst wordt geweigerd. Een open vraag tussen haken telt bij de voorstellen
daarna niet als feit. Er gaat nooit een echte aanroep naar GreenPT in deze tests.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from motor import uitschrijven as u
from motor.uitleg import greenpt
from motor.voorstel import nepmodel
from motor.voorstel.controle import controleer as controleer_voorstel, zonder_open_vragen
from motor.voorstel.vragen import alle_vragen

WMO = "Wmo-portaal voor inwoners, SaaS, met koppeling naar ons zaaksysteem"
SERVER_PY = Path(__file__).resolve().parents[1] / "app" / "server.py"


def _model(tekst, finish_reason="stop"):
    def roep(inst, sleutel, berichten):
        roep.berichten = berichten
        roep.sleutel = sleutel
        return greenpt.Antwoord(tekst=json.dumps({"tekst": tekst}, ensure_ascii=False), finish_reason=finish_reason,
                                usage={"prompt_tokens": 400, "completion_tokens": 160},
                                impact={"energy": {"total": 2602, "unit": "Wms"},
                                        "emissions": {"total": 58, "unit": "ugCO2e"}})
    return roep


def _echt(tekst_model, invoer=WMO, tmp_path=None, **kw):
    return u.schrijf_uit({"tekst": invoer}, roep=_model(tekst_model, **kw), sleutel=lambda: "test-sleutel",
                         nep=False, logmap=tmp_path)


# ---------- de controle op signaalwoorden

GOED = ("De gemeente schaft een Wmo-portaal aan voor inwoners. Het is een SaaS-dienst in de cloud van "
        "de leverancier, met een koppeling naar ons zaaksysteem. Inwoners gebruiken het om "
        "[welke aanvragen precies?] te doen. Er wordt gewerkt met [welke gegevens van inwoners?]. "
        "De dienst mag [hoe lang uitvallen?].")


def test_een_eerlijke_uitkomst_komt_door(tmp_path):
    uit = _echt(GOED, tmp_path=tmp_path)
    assert uit["status"] == "ok" and uit["tekst"] == GOED
    assert uit["model"] == "deepseek-v4.1-flash-1017" and uit["nepmodel"] is False


@pytest.mark.parametrize("toegevoegd, onderwerp", [
    ("De dienst gebruikt AI om aanvragen te beoordelen.", "AI"),
    ("Het portaal verwerkt medische gegevens van inwoners.", "medische of bijzondere gegevens"),
    ("Het portaal verwerkt het BSN van inwoners.", "persoonsgegevens"),
    ("Het is een kritiek proces voor de gemeente.", "kritiek"),
    ("Er draait een chatbot in het portaal.", "AI"),
])
def test_een_verzonnen_feit_buiten_de_haken_wordt_geweigerd(toegevoegd, onderwerp, tmp_path):
    uit = _echt(GOED + " " + toegevoegd, tmp_path=tmp_path)
    assert uit["status"] == "geweigerd" and uit["tekst"] is None
    assert onderwerp in uit["reden"] and "Vraag 1 is niet veranderd" in uit["melding"]


def test_hetzelfde_woord_tussen_haken_mag_wel(tmp_path):
    uit = _echt(GOED + " [Zit er AI in, en zijn er medische gegevens of een BSN?]", tmp_path=tmp_path)
    assert uit["status"] == "ok"


def test_een_woord_uit_dezelfde_groep_als_de_invoer_mag():
    """'SaaS' in de invoer: 'cloud' in de uitkomst is geen nieuw feit. 'koppeling' -> 'gekoppeld'."""
    assert u.nieuwe_signalen(WMO, "Een SaaS-dienst in de cloud, gekoppeld aan het zaaksysteem.") == []


def test_een_cloud_die_niet_in_de_invoer_stond_wordt_gemeld():
    assert u.nieuwe_signalen("roosterpakket", "Een roosterpakket in de cloud.") == ["cloud ('cloud')"]


@pytest.mark.parametrize("ruw, reden", [
    ("geen json", "geen JSON"),
    ('{"iets": "anders"}', "geen veld 'tekst'"),
])
def test_kapot_antwoord_wordt_geweigerd(ruw, reden, tmp_path):
    uit = u.schrijf_uit({"tekst": WMO}, roep=lambda *a: greenpt.Antwoord(tekst=ruw, finish_reason="stop"),
                        sleutel=lambda: "x", nep=False, logmap=tmp_path)
    assert uit["status"] == "geweigerd" and reden in uit["reden"]


def test_haken_die_niet_kloppen_en_te_lang_worden_geweigerd(tmp_path):
    assert _echt("Een portaal [voor wie? en verder", tmp_path=tmp_path)["status"] == "geweigerd"
    assert "te lang" in _echt("woord " * 200, tmp_path=tmp_path)["reden"]


def test_uitgelopen_model_wordt_geweigerd(tmp_path):
    assert _echt(GOED, finish_reason="length", tmp_path=tmp_path)["status"] == "geweigerd"


def test_niet_bereikbaar_geeft_een_nette_melding(tmp_path):
    def weg(*a):
        raise greenpt.NietBereikbaar("geen verbinding (URLError)")
    uit = u.schrijf_uit({"tekst": WMO}, roep=weg, sleutel=lambda: "x", nep=False, logmap=tmp_path)
    assert uit["status"] == "niet_bereikbaar" and uit["tekst"] is None and "niet veranderd" in uit["melding"]


# ---------- wat er naar het model gaat, en het logboek

def test_alleen_de_tekst_gaat_naar_het_model(tmp_path):
    roep = _model(GOED)
    u.schrijf_uit({"tekst": WMO, "antwoorden": {"B3": "x"}, "organisatie": "Gemeente X"}, roep=roep,
                  sleutel=lambda: "test-sleutel", nep=False, logmap=tmp_path)
    assert json.loads(roep.berichten[-1]["content"]) == {"tekst": WMO}
    assert "verzint geen feiten" in roep.berichten[0]["content"]


def test_logboek_heeft_model_energie_en_co2_maar_geen_sleutel(tmp_path):
    _echt(GOED, tmp_path=tmp_path)
    bestand = next(tmp_path.glob("uitschrijven-*.jsonl"))
    inhoud = bestand.read_text(encoding="utf-8")
    regel = json.loads(inhoud.splitlines()[-1])
    assert regel["model"] == "deepseek-v4.1-flash-1017" and regel["invoer"] == WMO
    assert regel["impact"]["energie_wh"] > 0 and regel["impact"]["co2_gram"] > 0
    assert regel["controle"]["geslaagd"] is True
    assert "test-sleutel" not in inhoud


def test_een_geweigerde_uitkomst_staat_ook_in_het_logboek(tmp_path):
    _echt(GOED + " Met AI.", tmp_path=tmp_path)
    regel = json.loads(next(tmp_path.glob("uitschrijven-*.jsonl")).read_text(encoding="utf-8").splitlines()[-1])
    assert regel["controle"]["geslaagd"] is False and "AI" in regel["controle"]["reden"]


@pytest.mark.parametrize("invoer", [{}, {"tekst": ""}, {"tekst": "   "}, {"tekst": 5}, {"tekst": "x" * 1001}, []])
def test_foute_invoer_geeft_een_zin(invoer, tmp_path):
    with pytest.raises(u.OngeldigeInvoer):
        u.schrijf_uit(invoer, nep=True, logmap=tmp_path)


# ---------- het nepmodel

@pytest.mark.parametrize("tekst", [WMO, "roosterpakket", "licenties voor een kantoorpakket"])
def test_nepmodel_herschrijft_eerlijk(tekst, tmp_path):
    uit = u.schrijf_uit({"tekst": tekst}, nep=True, logmap=tmp_path)
    assert uit["status"] == "ok" and uit["nepmodel"] is True and uit["model"] == u.NEPMODEL_NAAM
    assert tekst in uit["tekst"] and "[" in uit["tekst"]
    assert 55 <= len(uit["tekst"].split()) <= 120
    assert u.nieuwe_signalen(tekst, uit["tekst"]) == []
    assert uit["impact"]["bron"].startswith("nepmodel")


def test_zonder_sleutel_werkt_de_knop_met_het_nepmodel(tmp_path):
    uit = u.schrijf_uit({"tekst": WMO}, sleutel=lambda: None, nep=False, logmap=tmp_path)
    assert uit["status"] == "ok" and uit["nepmodel"] is True


def test_nepmodel_vraagt_niet_naar_wat_er_al_staat():
    tekst = u.nep_tekst(WMO)
    assert "[wie beheert het" not in tekst          # SaaS staat er al
    assert "[welke systemen" not in tekst           # de koppeling staat er al
    assert "[voor wie" not in tekst                 # voor inwoners staat er al


# ---------- een open vraag is geen feit voor de voorstellen daarna

def test_open_vragen_tellen_niet_mee_voor_de_voorstellen():
    tekst = u.nep_tekst("roosterpakket")
    vragen = [{"id": v["id"]} for v in alle_vragen()]
    assert "gegevens" in tekst and "systemen" in tekst
    assert nepmodel.voorstellen(tekst, vragen) == []


def test_voorstel_met_een_citaat_uit_een_open_vraag_gaat_weg():
    omschrijving = "Een roosterpakket. Er wordt gewerkt met [welke persoonsgegevens?]."
    ruw = json.dumps({"voorstellen": [{"vraag": "persoonsgegevens", "waarde": "ja", "citaat": "persoonsgegevens",
                                       "reden": "De omschrijving noemt persoonsgegevens."}]})
    goed, weg = controleer_voorstel(ruw, omschrijving, alle_vragen())
    assert goed == [] and "open vraag" in weg[0]["reden"]


def test_zonder_open_vragen_laat_de_rest_staan():
    assert zonder_open_vragen("Een SaaS-dienst [voor wie?] met AI").split() == ["Een", "SaaS-dienst", "¦", "met", "AI"]


# ---------- de route, en dat er niets in de antwoorden verandert

@pytest.fixture(scope="module")
def adres(tmp_path_factory):
    spec = importlib.util.spec_from_file_location("inkooptafel_server_uitschrijven", SERVER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.Afhandelaar.log_message = lambda *a, **k: None
    logmap = tmp_path_factory.mktemp("logboek")
    echte = mod.uitschrijven.schrijf_uit
    mod.uitschrijven.schrijf_uit = lambda invoer: echte(invoer, nep=True, logmap=logmap)  # nooit GreenPT
    server = mod.maak_server(0)
    draad = threading.Thread(target=server.serve_forever, daemon=True)
    draad.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    mod.uitschrijven.schrijf_uit = echte


def _post(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as fout:
        return fout.code, json.loads(fout.read())


def test_route_met_het_nepmodel(adres):
    status, uit = _post(adres + "/api/uitschrijven", {"tekst": WMO})
    assert status == 200 and uit["status"] == "ok" and WMO in uit["tekst"]
    assert uit["nepmodel"] is True and uit["impact"]["energie_wh"] is not None


def test_route_foute_invoer_geeft_400_met_zin(adres):
    status, uit = _post(adres + "/api/uitschrijven", {"tekst": ""})
    assert status == 400 and "typ eerst" in uit["fout"].lower()


def test_uitschrijven_verandert_niets_aan_de_antwoorden(adres):
    """De route geeft alleen een tekst terug: geen antwoorden, geen scope, geen voorstellen. En de
    invoer die erin ging, is na afloop precies hetzelfde."""
    invoer = {"tekst": WMO, "antwoorden": {"B3": "4u"}, "scope": {"cloud": True}}
    voor = copy.deepcopy(invoer)
    status, uit = _post(adres + "/api/uitschrijven", invoer)
    assert status == 200 and invoer == voor
    assert not {"antwoorden", "scope", "voorstellen", "uitkomst"} & set(uit)


def test_scherm_zet_de_tekst_alleen_in_vraag_1():
    """'Gebruik deze tekst' schrijft alleen de omschrijving van vraag 1 (en geen antwoorden of scope)."""
    js = (SERVER_PY.parent / "static" / "variant-c.js").read_text(encoding="utf-8")
    begin = js.index("function gebruikUitgeschreven(")
    blok = js[begin:js.index("\n}\n", begin)]
    assert "bewaarOmschrijving()" in blok
    assert "antwoorden" not in blok and "scope" not in blok and "reken(" not in blok


def test_scherm_zegt_voor_de_klik_wat_er_naar_greenpt_gaat():
    """Het paneel toont vóór 'Schrijf uit' wat er verstuurd wordt, en die zin is waar: hij is het
    begin van wat de server zelf zegt (VERSTUURD_IN_EEN_ZIN), en er gaat alleen de tekst mee."""
    zin = "Naar GreenPT gaat alleen de tekst die u in dit veld typt."
    assert u.VERSTUURD_IN_EEN_ZIN.startswith(zin)
    assert u.berichten_voor(WMO, u.instellingen())[-1]["content"] == json.dumps({"tekst": WMO}, ensure_ascii=False)
    js = (SERVER_PY.parent / "static" / "variant-c.js").read_text(encoding="utf-8")
    assert f"const UITSCHRIJVEN_VERSTUURD = '{zin}';" in js
    begin = js.index("function bouwUitschrijfPaneel(")
    blok = js[begin:js.index("\n}\n", begin)]
    assert blok.index("UITSCHRIJVEN_VERSTUURD") < blok.index("paneel.append(start)")
    assert "Het nepmodel staat aan: nu gaat er niets naar GreenPT." in blok
