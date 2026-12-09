"""De server start, rekent een testaankoop uit en geeft een Nederlandse fout bij foute invoer."""

from __future__ import annotations

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

SERVER_PY = Path(__file__).resolve().parents[1] / "app" / "server.py"


@pytest.fixture(scope="module")
def adres():
    spec = importlib.util.spec_from_file_location("inkooptafel_server", SERVER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.Afhandelaar.log_message = lambda *a, **k: None
    # Nooit een echte sleutel lezen of iets versturen in de tests: altijd 'geen sleutel'.
    echte = mod.leg_uit
    mod.leg_uit = lambda uitkomst: echte(uitkomst, sleutel=lambda: None, nep=False)
    server = mod.maak_server(0)  # poort 0: het systeem kiest een vrije poort
    draad = threading.Thread(target=server.serve_forever, daemon=True)
    draad.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def _get(url: str):
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.status, r.headers.get("Content-Type"), r.read()


def _post(url: str, data) -> tuple[int, dict]:
    body = data if isinstance(data, bytes) else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as fout:
        return fout.code, json.loads(fout.read())


def test_luistert_alleen_op_localhost(adres):
    assert adres.startswith("http://127.0.0.1:")


def test_lijst_van_testaankopen(adres):
    status, soort, body = _get(adres + "/api/testaankopen")
    lijst = json.loads(body)
    assert status == 200 and "application/json" in soort
    assert len(lijst) == 8
    assert {"naam", "bestand"} <= set(lijst[0])
    assert "bag-purmerend" in {t["naam"] for t in lijst}


def test_case_posten_geeft_een_geldige_uitkomst(adres):
    _, _, body = _get(adres + "/api/testaankopen/bag-purmerend-seal3")
    invoer = json.loads(body)
    status, u = _post(adres + "/api/uitkomst", invoer)
    assert status == 200
    for veld in ("profiel", "niveau", "eisen", "weggelaten", "controleren", "actielijst",
                 "tellers", "voorstellen", "meta", "vragen"):
        assert veld in u
    assert u["niveau"]["seal"] == "SEAL-3"
    assert u["meta"]["voorbeeld"] is False
    t = u["tellers"]
    assert t["eisen"] + t["weggelaten"] + t["controleren"] + t["actielijst"] == t["bibliotheek"]
    for lijst in ("eisen", "weggelaten", "controleren", "actielijst"):
        assert all(item.get("dimensie") for item in u[lijst])


def test_afwijken_zonder_reden_geeft_400_met_nederlandse_zin(adres):
    status, u = _post(adres + "/api/uitkomst", {"scope": {}, "niveau_keuze": "SEAL-4"})
    assert status == 400
    assert "reden" in u["fout"].lower()
    assert "Traceback" not in u["fout"]


def test_kapotte_invoer_geeft_400_zonder_traceback(adres):
    status, u = _post(adres + "/api/uitkomst", b"{dit is geen json")
    assert status == 400 and u["fout"] == "De invoer is geen geldige JSON."
    status, u = _post(adres + "/api/uitkomst", {"antwoorden": {"gevolg_72u": "rampzalig"}})
    assert status == 400 and "Traceback" not in u["fout"] and "gevolg_72u" in u["fout"]


def test_onbekende_testaankoop_en_pad_buiten_de_map(adres):
    with pytest.raises(urllib.error.HTTPError) as fout:
        _get(adres + "/api/testaankopen/bestaat-niet")
    assert fout.value.code == 404
    with pytest.raises(urllib.error.HTTPError) as fout:
        _get(adres + "/static/../server.py")
    assert fout.value.code == 404


def test_uitleg_zonder_sleutel_geeft_nette_melding(adres):
    _, _, body = _get(adres + "/api/testaankopen/ggd-forensisch")
    _, u = _post(adres + "/api/uitkomst", json.loads(body))
    status, uitleg = _post(adres + "/api/uitleg", u)
    assert status == 200
    assert uitleg["status"] == "geen_sleutel"
    assert uitleg["melding"].startswith("Geen GreenPT-sleutel ingesteld")
    status, info = _get(adres + "/api/uitleg")[0], json.loads(_get(adres + "/api/uitleg")[2])
    assert status == 200 and "niet wat u aanschaft" in info["verstuurd"]


def test_uitleg_van_iets_anders_dan_een_uitkomst_geeft_400(adres):
    status, u = _post(adres + "/api/uitleg", {"eisen": []})
    assert status == 400 and "uitkomst" in u["fout"]


def test_scherm_wordt_geserveerd(adres):
    status, soort, body = _get(adres + "/static/")
    assert status == 200 and "text/html" in soort and b"keuze-case" in body
