"""Plek A, voorstellen: de controle, de impact, het endpoint met het nepmodel. Geen netwerk."""

from __future__ import annotations

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from motor import REGELS_DIR
from motor.uitleg.greenpt import Antwoord, NietBereikbaar
from motor.voorstel import OngeldigeInvoer, stel_voor
from motor.voorstel.controle import Afgekeurd, controleer
from motor.voorstel.impact import omrekenen
from motor.voorstel.vragen import alle_vragen

OMSCHRIJVING = "Multi-tenant SaaS-applicatie voor de BAG voor vier gemeenten,\nmet koppelingen en hosting"


def _antwoord(*voorstellen) -> str:
    return json.dumps({"voorstellen": list(voorstellen)}, ensure_ascii=False)


def _v(vraag="cloud", waarde="ja", citaat="SaaS-applicatie", reden="Een SaaS-dienst draait in de cloud."):
    return {"vraag": vraag, "waarde": waarde, "reden": reden, "citaat": citaat}


def _model(tekst, usage=None, impact=None, finish_reason="stop"):
    return lambda inst, sleutel, berichten: Antwoord(tekst=tekst, finish_reason=finish_reason,
                                                     usage=usage or {}, impact=impact or {})


def _vraag(**kw):
    return stel_voor({"omschrijving": OMSCHRIJVING, "al_beantwoord": kw.pop("al", {})},
                     sleutel=lambda: "test", nep=False, **kw)


# ---------- de vragen


def test_de_vragen_zijn_die_van_het_scherm_zonder_afgeleid():
    ids = [v["id"] for v in alle_vragen()]
    assert ids[:2] == ["V3", "V5"] and not {"V1", "V2", "V4", "V6", "V7", "V8"} & set(ids)
    assert "cloud" in ids and "leverancier_beheert_dienst" in ids and "kritiek_proces" not in ids
    assert not {"gevolg_72u", "noodoplossing", "oordeel"} & set(ids)
    assert all(v["waarden"] == ["ja", "nee"] for v in alle_vragen())


def test_toetsvragen_gelijk_aan_wat_het_scherm_toont():
    """VRAGEN_TOETS in gedeeld.js: de V-vragen daar zijn precies onze lijst, en 'ja' en 'nee' zijn
    daar keuzes. Zo raken scherm en achterkant niet opnieuw uit de pas."""
    import re
    from motor.voorstel.vragen import NIET_VOORGESTELD, TOETSVRAGEN_OP_HET_SCHERM
    js = (Path(__file__).resolve().parents[1] / "app" / "static" / "gedeeld.js").read_text(encoding="utf-8")
    blok = js.split("const VRAGEN_TOETS", 1)[1].split("];", 1)[0]
    delen = re.split(r"\bid: '", blok)[1:]
    per_id = {d.split("'", 1)[0]: re.findall(r"waarde: '([^']+)'", d) for d in delen}
    assert sorted(i for i in per_id if re.fullmatch(r"V\d", i)) == sorted(TOETSVRAGEN_OP_HET_SCHERM)
    assert set(per_id) - set(TOETSVRAGEN_OP_HET_SCHERM) == set(NIET_VOORGESTELD)
    for i in TOETSVRAGEN_OP_HET_SCHERM:
        assert {"ja", "nee"} <= set(per_id[i])


def test_voorstel_voor_een_vraag_die_het_scherm_niet_toont_gaat_weg():
    goed, weg = controleer(_antwoord(_v(vraag="V1"), _v(vraag="gevolg_72u", waarde="ja")),
                           OMSCHRIJVING, alle_vragen())
    assert goed == [] and [w["reden"] for w in weg] == ["onbekende vraag 'V1'", "onbekende vraag 'gevolg_72u'"]


def test_verstuurd_zin_klopt_met_wat_er_naar_het_model_gaat(tmp_path):
    from motor.voorstel import VERSTUURD_IN_EEN_ZIN as zin
    gezien = {}

    def roep(inst, sleutel, berichten):
        gezien["invoer"] = json.loads(berichten[-1]["content"])
        return Antwoord(tekst=_antwoord())

    _vraag(al={"cloud": True, "ai": "weet ik niet", "gevolg_72u": "ernstig"}, roep=roep, logmap=tmp_path)
    inv = gezien["invoer"]
    assert set(inv) == {"omschrijving", "vragen"}  # alleen de omschrijving en de vragen
    ids = [v["id"] for v in inv["vragen"]]
    assert "cloud" not in ids and "ai" in ids  # al beantwoord: niet mee; 'weet ik niet': wel
    assert all(v["waarden"] == ["ja", "nee"] for v in inv["vragen"])
    assert "ernstig" not in json.dumps(inv) and "gevolg_72u" not in json.dumps(inv)
    for stuk in ("omschrijving", "weet ik niet", "ja of nee", "al beantwoordde, gaan niet mee",
                 "gevolgen van uitval", "noodoplossing", "soort proces"):
        assert stuk in zin


# ---------- de controle


def test_goed_voorstel_komt_door_ook_als_de_witruimte_anders_is():
    goed, weg = controleer(_antwoord(_v(citaat="vier  gemeenten, met koppelingen", vraag="ketenkoppeling")),
                           OMSCHRIJVING, alle_vragen())
    assert [g["vraag"] for g in goed] == ["ketenkoppeling"] and weg == []
    assert goed[0]["citaat"] == "vier gemeenten, met koppelingen"


@pytest.mark.parametrize("voorstel, reden", [
    (_v(vraag="V9"), "onbekende vraag"),
    (_v(vraag="kritiek_proces"), "onbekende vraag"),
    (_v(waarde="misschien"), "mag niet bij deze vraag"),
    (_v(waarde="weet ik niet"), "mag niet bij deze vraag"),
    (_v(citaat="SaaS-dienst in Europa"), "niet letterlijk"),
    (_v(citaat="saas-applicatie"), "niet letterlijk"),
    (_v(citaat=""), "geen citaat"),
    (_v(reden=""), "geen reden"),
    (_v(reden=" ".join(["woord"] * 41)), "langer dan"),
    ("geen object", "geen object"),
])
def test_fout_voorstel_wordt_weggegooid_met_reden(voorstel, reden):
    goed, weg = controleer(_antwoord(voorstel), OMSCHRIJVING, alle_vragen())
    assert goed == [] and len(weg) == 1 and reden in weg[0]["reden"]


def test_tweede_voorstel_voor_dezelfde_vraag_gaat_weg():
    goed, weg = controleer(_antwoord(_v(), _v(waarde="nee")), OMSCHRIJVING, alle_vragen())
    assert len(goed) == 1 and goed[0]["waarde"] == "ja" and "tweede" in weg[0]["reden"]


@pytest.mark.parametrize("ruw", ["geen json", "[]", '{"iets": []}', '{"voorstellen": "cloud"}'])
def test_kapot_antwoord_wordt_afgekeurd(ruw):
    with pytest.raises(Afgekeurd):
        controleer(ruw, OMSCHRIJVING, alle_vragen())


def test_al_beantwoorde_vraag_krijgt_geen_voorstel(tmp_path):
    uit = _vraag(al={"cloud": True, "ai": None}, roep=_model(_antwoord(_v(), _v(vraag="ai", waarde="nee",
                                                                             citaat="hosting"))),
                 logmap=tmp_path)
    assert [v["vraag"] for v in uit["voorstellen"]] == ["ai"]  # 'weet ik niet' telt als open
    assert uit["weggegooid"] == [{"vraag": "cloud", "reden": "deze vraag is al beantwoord"}]


def test_al_beantwoorde_vraag_gaat_niet_naar_het_model(tmp_path):
    gezien = {}

    def roep(inst, sleutel, berichten):
        gezien["vragen"] = [v["id"] for v in json.loads(berichten[-1]["content"])["vragen"]]
        gezien["inhoud"] = berichten[-1]["content"]
        return Antwoord(tekst=_antwoord())

    _vraag(al={"V5": "ja", "leverancier_beheert_dienst": False, "gevolg_72u": "ernstig"}, roep=roep,
           logmap=tmp_path)
    assert "V5" not in gezien["vragen"] and "leverancier_beheert_dienst" not in gezien["vragen"]
    assert "cloud" not in gezien["vragen"]  # verschijnt niet als de leverancier niets beheert
    assert "ernstig" not in gezien["inhoud"]  # de antwoorden zelf gaan niet mee


def test_alles_fout_is_afgekeurd_en_niets_fout_is_ok(tmp_path):
    uit = _vraag(roep=_model(_antwoord(_v(vraag="V9"), _v(citaat="verzonnen"))), logmap=tmp_path)
    assert uit["status"] == "afgekeurd" and uit["voorstellen"] == [] and len(uit["weggegooid"]) == 2
    uit = _vraag(roep=_model(_antwoord(_v(vraag="V9"), _v())), logmap=tmp_path)
    assert uit["status"] == "ok" and len(uit["voorstellen"]) == 1 and len(uit["weggegooid"]) == 1
    uit = _vraag(roep=_model(_antwoord()), logmap=tmp_path)
    assert uit["status"] == "ok" and uit["voorstellen"] == [] and "niets" in uit["melding"]


def test_uitgelopen_model_is_afgekeurd(tmp_path):
    uit = _vraag(roep=_model('{"voorstellen": [', finish_reason="length"), logmap=tmp_path)
    assert uit["status"] == "afgekeurd" and "ruimte" in uit["melding"]


def test_geen_sleutel_en_niet_bereikbaar_geven_een_nette_melding(tmp_path):
    uit = stel_voor({"omschrijving": OMSCHRIJVING}, sleutel=lambda: None, nep=False, logmap=tmp_path)
    assert uit["status"] == "geen_sleutel" and uit["voorstellen"] == [] and not list(tmp_path.iterdir())

    def weg(*a):
        raise NietBereikbaar("geen verbinding (TimeoutError)")
    uit = _vraag(roep=weg, logmap=tmp_path)
    assert uit["status"] == "niet_bereikbaar" and "zelf beantwoorden" in uit["melding"]


@pytest.mark.parametrize("invoer, zin", [
    ({}, "omschrijving"), ({"omschrijving": "   "}, "omschrijving"), ({"omschrijving": 5}, "omschrijving"),
    ({"omschrijving": "x" * 2001}, "te lang"), ({"omschrijving": "x", "al_beantwoord": []}, "al_beantwoord"),
])
def test_foute_invoer_geeft_een_zin(invoer, zin, tmp_path):
    with pytest.raises(OngeldigeInvoer, match=zin):
        stel_voor(invoer, nep=True, logmap=tmp_path)


def test_logboek_heeft_de_omschrijving_en_de_impact(tmp_path):
    impact = {"version": "20250922", "energy": {"total": 3600, "unit": "Wms"},
              "emissions": {"total": 58, "unit": "ugCO2e"}}
    _vraag(roep=_model(_antwoord(_v()), usage={"prompt_tokens": 900, "completion_tokens": 60}, impact=impact),
           logmap=tmp_path)
    (bestand,) = tmp_path.glob("voorstel-*.jsonl")
    regel = json.loads(bestand.read_text(encoding="utf-8"))
    assert regel["omschrijving"] == OMSCHRIJVING.strip() and regel["impact_ruw"] == impact
    assert regel["impact"]["energie_wh"] == pytest.approx(0.001) and regel["controle"]["geslaagd"]
    assert "test" not in json.dumps({k: v for k, v in regel.items() if k != "omschrijving"})  # geen sleutel


# ---------- impact


def test_impact_van_de_control_tower_wordt_wh_en_gram():
    meting = {"version": "20250922", "inferenceTime": {"total": 173, "unit": "ms"},
              "energy": {"total": 2602, "unit": "Wms"}, "emissions": {"total": 58, "unit": "ugCO2e"}}
    i = omrekenen(meting, {"prompt_tokens": 1000, "completion_tokens": 80}, 4321)
    assert i["energie_wh"] == pytest.approx(2602 / 3600 / 1000)
    assert i["co2_gram"] == pytest.approx(58e-6)
    assert i == {**i, "duur_ms": 4321, "rekentijd_ms": 173, "tokens_in": 1000, "tokens_uit": 80,
                 "bron": "GreenPT impact, versie 20250922"}


@pytest.mark.parametrize("energie, wh", [({"total": 2, "unit": "Wh"}, 2.0), ({"total": 3600, "unit": "J"}, 1.0),
                                         ({"total": 1, "unit": "kWh"}, 1000.0), ({"total": 5, "unit": "pond"}, None),
                                         ({"total": "veel", "unit": "Wh"}, None), (None, None)])
def test_impact_kijkt_naar_de_eenheid(energie, wh):
    i = omrekenen({"energy": energie, "emissions": {"total": 1, "unit": "mgCO2e"}}, {}, 1)
    assert i["energie_wh"] == (pytest.approx(wh) if wh is not None else None)
    assert i["co2_gram"] == pytest.approx(0.001)


def test_zonder_impact_zijn_de_waarden_null():
    i = omrekenen(None, None, 12)
    assert i == {"duur_ms": 12, "rekentijd_ms": None, "tokens_in": None, "tokens_uit": None,
                 "energie_wh": None, "co2_gram": None, "bron": None}


def test_roep_aan_geeft_het_impactblok_terug_en_de_uitleg_werkt_nog(monkeypatch):
    from motor.uitleg import greenpt
    from motor.voorstel.voorstel import instellingen

    class Antw:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                               "usage": {"prompt_tokens": 10}, "impact": {"version": "1"}}).encode()

    monkeypatch.setattr(greenpt.urllib.request, "urlopen", lambda verzoek, timeout: Antw())
    a = greenpt.roep_aan(instellingen(), "test-sleutel", [{"role": "user", "content": "x"}])
    assert a.impact == {"version": "1"} and a.usage == {"prompt_tokens": 10}
    assert Antwoord(tekst="x").impact == {}


def test_instellingen_voorstel_in_ai_yaml():
    import yaml
    inst = yaml.safe_load((REGELS_DIR / "ai.yaml").read_text(encoding="utf-8"))["voorstel"]
    assert inst["model"] == "deepseek-v4.1-flash-1017" and inst["denken"] == "none"
    assert inst["antwoordvorm"] == "json_object" and inst["temperatuur"] == 0
    assert inst["wachttijd_seconden"] == 20 and (REGELS_DIR / inst["prompt"]).is_file()


# ---------- het endpoint, met het nepmodel

SERVER_PY = Path(__file__).resolve().parents[1] / "app" / "server.py"


@pytest.fixture(scope="module")
def adres(tmp_path_factory):
    spec = importlib.util.spec_from_file_location("inkooptafel_server_voorstel", SERVER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.Afhandelaar.log_message = lambda *a, **k: None
    logmap = tmp_path_factory.mktemp("logboek")
    echte = mod.stel_voor
    mod.stel_voor = lambda invoer: echte(invoer, nep=True, logmap=logmap)  # nooit het netwerk op
    server = mod.maak_server(0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def _post(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as fout:
        return fout.code, json.loads(fout.read())


def test_endpoint_met_nepmodel_volgt_het_contract(adres):
    status, uit = _post(adres + "/api/voorstel", {"omschrijving": OMSCHRIJVING, "al_beantwoord": {}})
    assert status == 200 and uit["status"] == "ok" and uit["nepmodel"] is True
    assert set(uit) >= {"status", "melding", "model", "aanbieder", "verstuurd", "voorstellen", "impact",
                        "aanroep_id"}
    assert isinstance(uit["aanroep_id"], int)  # uit de logboek-database (motor/database.py)
    assert {(v["vraag"], v["waarde"]) for v in uit["voorstellen"]} == {
        ("leverancier_beheert_dienst", "ja"), ("cloud", "ja"), ("ketenkoppeling", "ja")}
    for v in uit["voorstellen"]:
        assert set(v) == {"id", "vraag", "waarde", "reden", "citaat"} and v["citaat"] in OMSCHRIJVING
        assert isinstance(v["id"], int)
    assert set(uit["impact"]) >= {"duur_ms", "tokens_in", "tokens_uit", "energie_wh", "co2_gram", "bron"}
    assert isinstance(uit["impact"]["duur_ms"], int) and uit["impact"]["energie_wh"] > 0


def test_get_voorstel_zegt_wat_er_verstuurd_wordt(adres):
    with urllib.request.urlopen(adres + "/api/voorstel", timeout=10) as r:
        info = json.loads(r.read())
    assert "omschrijving" in info["verstuurd"] and "nepmodel" in info
    assert [v["id"] for v in info["vragen"]] == [v["id"] for v in alle_vragen()]
    assert all(set(v) == {"id", "soort", "vraag", "waarden"} for v in info["vragen"])


def test_endpoint_te_lange_omschrijving_geeft_400(adres):
    status, uit = _post(adres + "/api/voorstel", {"omschrijving": "x" * 2001})
    assert status == 400 and "te lang" in uit["fout"]


def test_een_voorstel_verandert_de_uitkomst_niet(adres):
    with urllib.request.urlopen(adres + "/api/testaankopen/bag-purmerend-seal3", timeout=10) as r:
        case = json.loads(r.read())
    _, voor = _post(adres + "/api/uitkomst", case)
    _, vs = _post(adres + "/api/voorstel", {"omschrijving": "Een clouddienst met AI en medische gegevens",
                                           "al_beantwoord": {}})
    assert any(v["vraag"] == "ai" and v["waarde"] == "ja" for v in vs["voorstellen"])
    _, na = _post(adres + "/api/uitkomst", case)
    voor.pop("meta", None), na.pop("meta", None)
    assert voor == na  # alleen wat de inkoper overneemt en zelf meestuurt, telt
