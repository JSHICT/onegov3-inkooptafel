"""De logboek-database: schrijven, de keuze van de inkoper, fail-soft, importeren en de analyse.

Geen netwerk: het voorstel komt van het nepmodel, de uitleg ook. Alles in een tijdelijke map.
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pytest

from motor import CASES_DIR, analyse, bereken, database
from motor.regels import laad_case
from motor.uitleg import leg_uit
from motor.voorstel import stel_voor

NU = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
OMSCHRIJVING = ("Wij nemen een SaaS-dienst af die de leverancier in de cloud beheert, met een koppeling "
                "naar de BRP. Er zit geen AI in.")
WAARDEN = {"ai": ["ja", "nee"], "cloud": ["ja", "nee"], "ketenkoppeling": ["ja", "nee"],
           "leverancier_beheert_dienst": ["ja", "nee"]}


def _db(tmp_path) -> sqlite3.Connection:
    return database.verbind(database.pad_in(tmp_path))


def _voorstel(tmp_path):
    return stel_voor({"omschrijving": OMSCHRIJVING, "al_beantwoord": {}}, nep=True, logmap=tmp_path, nu=NU)


# ------------------------------------------------------------------ schrijven

def test_een_voorstel_komt_in_de_database_met_ids_in_het_antwoord(tmp_path):
    uit = _voorstel(tmp_path)
    assert uit["status"] == "ok" and uit["voorstellen"]
    db = _db(tmp_path)
    a = db.execute("SELECT * FROM aanroep WHERE id = ?", (uit["aanroep_id"],)).fetchone()
    assert a["soort"] == "voorstel" and a["status"] == "ok" and a["nepmodel"] == 1
    assert a["omschrijving"] == OMSCHRIJVING and a["aantal_voorstellen"] == len(uit["voorstellen"])
    assert a["energie_wh"] == uit["impact"]["energie_wh"] and a["duur_ms"] == uit["impact"]["duur_ms"]
    rijen = {r["id"]: r for r in db.execute("SELECT * FROM voorstel WHERE aanroep_id = ?", (a["id"],))}
    for v in uit["voorstellen"]:
        assert rijen[v["id"]]["vraag"] == v["vraag"] and rijen[v["id"]]["waarde"] == v["waarde"]
    assert db.execute("SELECT versie FROM schema").fetchone()[0] == database.SCHEMA_VERSIE
    # het JSONL-logboek blijft er ook
    assert (tmp_path / f"voorstel-{NU:%Y%m%d}.jsonl").is_file()


def test_een_uitleg_komt_in_de_database(tmp_path):
    uitkomst = bereken(laad_case(CASES_DIR / "bag-purmerend.yaml"), nu=NU)
    u = leg_uit(uitkomst, nep=True, logmap=tmp_path, nu=NU)
    a = _db(tmp_path).execute("SELECT * FROM aanroep").fetchone()
    assert a["soort"] == "uitleg" and a["status"] == u["status"] and a["omschrijving"] is None
    assert a["case_naam"] == uitkomst["naam"] and isinstance(a["duur_ms"], int)
    assert (tmp_path / f"greenpt-{NU:%Y%m%d}.jsonl").is_file()


def test_weggegooide_voorstellen_komen_in_hun_eigen_tabel(tmp_path):
    antwoord = json.dumps({"voorstellen": [
        {"vraag": "cloud", "waarde": "ja", "reden": "staat erin", "citaat": "in de cloud beheert"},
        {"vraag": "V9", "waarde": "ja", "reden": "bestaat niet", "citaat": "cloud"}]})
    uit = stel_voor({"omschrijving": OMSCHRIJVING}, roep=lambda i, s, b: antwoord, sleutel=lambda: "x",
                    nep=False, logmap=tmp_path, nu=NU)
    db = _db(tmp_path)
    weg = db.execute("SELECT vraag, reden FROM weggegooid WHERE aanroep_id = ?", (uit["aanroep_id"],)).fetchall()
    assert [(w["vraag"], w["reden"]) for w in weg] == [("V9", "onbekende vraag 'V9'")]
    a = db.execute("SELECT aantal_voorstellen, aantal_weggegooid FROM aanroep").fetchone()
    assert tuple(a) == (1, 1)


# ------------------------------------------------------------------ fail-soft

def test_een_databasefout_breekt_de_aanroep_niet(tmp_path, monkeypatch, capsys):
    def kapot(_pad):
        raise sqlite3.OperationalError("database is locked")
    monkeypatch.setattr(database, "verbind", kapot)
    uit = _voorstel(tmp_path)
    assert uit["status"] == "ok" and uit["voorstellen"]
    assert uit["aanroep_id"] is None and all(v["id"] is None for v in uit["voorstellen"])
    assert (tmp_path / f"voorstel-{NU:%Y%m%d}.jsonl").is_file()          # JSONL wel geschreven
    assert "niet in de logboek-database" in capsys.readouterr().err     # fail-soft, niet fail-stil
    uitkomst = bereken(laad_case(CASES_DIR / "bag-purmerend.yaml"), nu=NU)
    assert leg_uit(uitkomst, nep=True, logmap=tmp_path, nu=NU)["status"] in ("ok", "afgekeurd")


# ------------------------------------------------------------------ de keuze

def test_keuze_overgenomen_aangepast_genegeerd(tmp_path):
    uit = _voorstel(tmp_path)
    v1, v2, v3 = uit["voorstellen"][:3]
    k = database.schrijf_keuze({"voorstel_id": v1["id"], "actie": "overgenomen"}, tmp_path,
                               NU, WAARDEN)
    assert k["eind_waarde"] == v1["waarde"]
    ander = "nee" if v2["waarde"] == "ja" else "ja"
    database.schrijf_keuze({"voorstel_id": v2["id"], "actie": "aangepast", "eind_waarde": ander},
                           tmp_path, NU, WAARDEN)
    database.schrijf_keuze({"voorstel_id": v3["id"], "actie": "genegeerd", "eind_waarde": None},
                           tmp_path, NU, WAARDEN)
    rijen = _db(tmp_path).execute("SELECT voorstel_id, actie, eind_waarde FROM keuze ORDER BY id").fetchall()
    assert [tuple(r) for r in rijen] == [(v1["id"], "overgenomen", v1["waarde"]),
                                         (v2["id"], "aangepast", ander), (v3["id"], "genegeerd", None)]


@pytest.mark.parametrize("invoer, fout", [
    ({"voorstel_id": "1", "actie": "overgenomen"}, "heel getal"),
    ({"voorstel_id": 1, "actie": "goedgevonden"}, "actie moet"),
    ({"voorstel_id": 999, "actie": "genegeerd"}, "bestaat niet"),
    ({"voorstel_id": 1, "actie": "aangepast"}, "hoort een eind_waarde"),
    ({"voorstel_id": 1, "actie": "aangepast", "eind_waarde": "misschien"}, "mag niet bij de vraag"),
    ({"voorstel_id": 1, "actie": "overgenomen", "extra": 1}, "onbekend veld"),
])
def test_keuze_met_foute_invoer_wordt_geweigerd(tmp_path, invoer, fout):
    _voorstel(tmp_path)
    with pytest.raises(database.OngeldigeKeuze, match=fout):
        database.schrijf_keuze(invoer, tmp_path, NU, WAARDEN)
    assert _db(tmp_path).execute("SELECT COUNT(*) FROM keuze").fetchone()[0] == 0


def test_aangepast_naar_dezelfde_waarde_moet_overgenomen_heten(tmp_path):
    v = _voorstel(tmp_path)["voorstellen"][0]
    with pytest.raises(database.OngeldigeKeuze, match="overgenomen"):
        database.schrijf_keuze({"voorstel_id": v["id"], "actie": "aangepast", "eind_waarde": v["waarde"]},
                               tmp_path, NU, WAARDEN)


# ------------------------------------------------------------------ het endpoint

SERVER_PY = Path(__file__).resolve().parents[1] / "app" / "server.py"


@pytest.fixture
def server(tmp_path):
    spec = importlib.util.spec_from_file_location("inkooptafel_server_database", SERVER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.Afhandelaar.log_message = lambda *a, **k: None
    mod.LOGMAP = tmp_path
    echte = mod.stel_voor
    mod.stel_voor = lambda invoer: echte(invoer, nep=True, logmap=tmp_path)  # nooit het netwerk op
    srv = mod.maak_server(0)
    draad = threading.Thread(target=srv.serve_forever, daemon=True)
    draad.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def _post(adres, data):
    req = urllib.request.Request(adres, data=json.dumps(data).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as fout:
        return fout.code, json.loads(fout.read())


def test_endpoint_keuze_goed_en_fout(server):
    status, uit = _post(server + "/api/voorstel", {"omschrijving": OMSCHRIJVING, "al_beantwoord": {}})
    assert status == 200 and isinstance(uit["aanroep_id"], int)
    v = uit["voorstellen"][0]
    status, k = _post(server + "/api/voorstel/keuze",
                      {"voorstel_id": v["id"], "actie": "overgenomen", "eind_waarde": v["waarde"]})
    assert status == 200 and k["actie"] == "overgenomen" and isinstance(k["keuze_id"], int)
    status, f = _post(server + "/api/voorstel/keuze", {"voorstel_id": v["id"], "actie": "weet niet"})
    assert status == 400 and f["fout"].startswith("Actie moet")
    status, f = _post(server + "/api/voorstel/keuze", {"voorstel_id": 123456, "actie": "genegeerd"})
    assert status == 400 and "bestaat niet" in f["fout"]


# ------------------------------------------------------------------ importeren

def test_importeren_slaat_dubbele_regels_over(tmp_path):
    _voorstel(tmp_path)                        # live: staat al in de database
    uitkomst = bereken(laad_case(CASES_DIR / "bag-purmerend.yaml"), nu=NU)
    leg_uit(uitkomst, nep=True, logmap=tmp_path, nu=NU)
    (tmp_path / database.BESTANDSNAAM).unlink()
    eerste = database.importeer(tmp_path)
    assert eerste == {"gelezen": 2, "nieuw": 2, "al_aanwezig": 0, "onleesbaar": 0, "kosten_aangevuld": 0}
    tweede = database.importeer(tmp_path)
    assert tweede["nieuw"] == 0 and tweede["al_aanwezig"] == 2
    # en een live aanroep die er al stond, wordt bij import ook niet dubbel geschreven
    _voorstel(tmp_path)
    assert database.importeer(tmp_path)["nieuw"] == 0


# ------------------------------------------------------------------ analyse

def test_analyse_op_testdata(tmp_path):
    for _ in range(2):
        uit = _voorstel(tmp_path)
    vs = uit["voorstellen"]
    database.schrijf_keuze({"voorstel_id": vs[0]["id"], "actie": "overgenomen"}, tmp_path, NU, WAARDEN)
    ander = "nee" if vs[1]["waarde"] == "ja" else "ja"
    database.schrijf_keuze({"voorstel_id": vs[1]["id"], "actie": "aangepast", "eind_waarde": ander},
                           tmp_path, NU, WAARDEN)
    # van gedachten veranderd: de laatste keuze telt
    database.schrijf_keuze({"voorstel_id": vs[0]["id"], "actie": "genegeerd"}, tmp_path, NU, WAARDEN)
    md = analyse.maak(tmp_path, NU)
    assert "# Analyse van het AI-logboek" in md
    assert "| voorstel | nepmodel | 2 | 2 | 0 | 0 |" in md
    assert f"| {vs[1]['vraag']} | 1 |" in md                           # vaakst aangepast
    assert f"{vs[1]['waarde']} -> {ander}" in md
    regel = next(r for r in md.splitlines() if r.startswith(f"| {vs[0]['vraag']} | 2 | 1 |"))
    assert regel.endswith("| 0% | 0% | 100% |")
    assert OMSCHRIJVING not in md and "BRP" not in md                  # nooit de omschrijving


def test_analyse_zonder_database(tmp_path):
    assert "nog geen database" in analyse.maak(tmp_path, NU)


# ------------------------------------------------------------------ kosten

def test_kosten_uit_tokens_en_prijs():
    tabel = {"m": {"in": 0.36, "uit": 1.45}}
    assert database.kosten("m", False, 1_000_000, 0, tabel) == pytest.approx(0.36)
    assert database.kosten("m", False, 1569, 418, tabel) == pytest.approx((1569 * 0.36 + 418 * 1.45) / 1e6)


def test_prijzen_staan_in_de_regels():
    p = database.prijzen()
    assert p["deepseek-v4.1-flash-1017"] == {"in": 0.36, "uit": 1.45}
    assert p["glm-5.3"] == {"in": 1.10, "uit": 4.40}


def test_geen_prijs_of_geen_tokens_is_leeg():
    assert database.kosten("onbekend-model", False, 100, 100, {"m": {"in": 1, "uit": 1}}) is None
    assert database.kosten("m", False, None, 100, {"m": {"in": 1, "uit": 1}}) is None


def test_nepmodel_kost_altijd_niets(tmp_path):
    assert database.kosten("wat dan ook", True, 10**6, 10**6, {}) == 0.0
    uit = _voorstel(tmp_path)                                    # nepmodel, met voorbeeldtokens
    a = _db(tmp_path).execute("SELECT kosten_eur FROM aanroep WHERE id = ?", (uit["aanroep_id"],)).fetchone()
    assert a["kosten_eur"] == 0.0


def _echt(tmp_path, model):
    regel = {"tijd": "2026-12-09T10:00:00+01:00", "model": model, "nepmodel": False,
             "impact": {"tokens_in": 2000, "tokens_uit": 500, "duur_ms": 900},
             "controle": {"geslaagd": True, "goedgekeurd": [], "weggegooid": []}}
    db = _db(tmp_path)
    aid, _ = database.schrijf_aanroep(db, "voorstel", regel)
    return db, aid


def test_kosten_bij_schrijven_en_in_de_analyse(tmp_path):
    db, aid = _echt(tmp_path, "deepseek-v4.1-flash-1017")
    verwacht = (2000 * 0.36 + 500 * 1.45) / 1e6
    assert db.execute("SELECT kosten_eur FROM aanroep WHERE id = ?", (aid,)).fetchone()[0] == pytest.approx(verwacht)
    db.close()
    md = analyse.maak(tmp_path, NU)
    assert "€ 0,0014 (0,1445 cent)" in md and "**Totale kosten: € 0,0014 (0,1445 cent)**" in md


def test_model_zonder_prijs_in_de_analyse(tmp_path):
    db, aid = _echt(tmp_path, "een-ander-model")
    assert db.execute("SELECT kosten_eur FROM aanroep WHERE id = ?", (aid,)).fetchone()[0] is None
    db.close()
    md = analyse.maak(tmp_path, NU)
    assert "geen prijs bekend voor een-ander-model" in md and "1 zonder bedrag" in md


def test_import_vult_kosten_aan_bij_oude_regels(tmp_path):
    db, aid = _echt(tmp_path, "deepseek-v4.1-flash-1017")
    db.execute("UPDATE aanroep SET kosten_eur = NULL")        # zoals een regel van vóór de prijzen
    db.commit()
    db.close()
    assert database.importeer(tmp_path, bestanden=[])["kosten_aangevuld"] == 1
    assert _db(tmp_path).execute("SELECT kosten_eur FROM aanroep").fetchone()[0] > 0

