"""Leveranciers: vragenlijst, CSV heen en terug, inlezen met fouten, tellen, endpoints (opdracht 60).

Geen netwerk buiten 127.0.0.1; de database staat in tmp_path.
"""

from __future__ import annotations

import http.client
import importlib.util
import json
import sqlite3
import threading
from pathlib import Path

import pytest

from motor import database, leverancier
from motor.regels import laad_case

TEAM = Path(__file__).resolve().parents[1]
SERVER_PY = TEAM / "app" / "server.py"
BAG = laad_case(TEAM / "cases" / "bag-purmerend.yaml")
NOORD = TEAM / "cases" / "leveranciers" / "leverancier-noord-fictief.csv"
ZUID = TEAM / "cases" / "leveranciers" / "leverancier-zuid-fictief.csv"


@pytest.fixture(scope="module")
def lijst():
    return leverancier.vragenlijst(BAG)


@pytest.fixture(scope="module")
def ids(lijst):
    return [r["eis"] for r in lijst["rijen"]]


def _ingevuld(lijst, antwoorden: dict, teken=";") -> str:
    """Een ingevulde CSV: antwoorden = {eis: (voldoet, toelichting, bewijs)}; ontbrekende eisen weg."""
    regels = [teken.join(["eis", "titel", "eistekst", "wettelijk", "voldoet", "toelichting", "bewijs"])]
    for r in lijst["rijen"]:
        if r["eis"] in antwoorden:
            v, t, b = antwoorden[r["eis"]]
            regels.append(teken.join([r["eis"], f'"{r["titel"]}"', '"tekst, met; tekens"', "nee", v, t, b]))
    return "\r\n".join(regels) + "\r\n"


# ------------------------------------------------------------------ de vragenlijst

def test_vragenlijst_bevat_alleen_bestekeisen():
    uit = __import__("motor").bereken(BAG)
    vl = leverancier.uit_uitkomst(uit, {"naam": "x", "organisatie": "", "omschrijving": ""})
    assert [r["eis"] for r in vl["rijen"]] == [e["id"] for e in uit["eisen"]]
    elders = {e["id"] for k in ("actielijst", "controleren", "weggelaten") for e in uit[k]}
    assert not elders & {r["eis"] for r in vl["rijen"]}
    assert vl["niet_in_lijst"] == {"zelf_regelen": len(uit["actielijst"]), "controleren": len(uit["controleren"]),
                                   "weggelaten": len(uit["weggelaten"])}


def test_vragenlijst_vorm(lijst):
    assert set(lijst) == {"aankoop", "niveau", "datum", "inleiding", "rijen", "niet_in_lijst", "invulwaarden"}
    assert lijst["niveau"] == "SEAL-2" and lijst["invulwaarden"] == ["ja", "deels", "nee"]
    assert set(lijst["aankoop"]) == {"naam", "organisatie", "omschrijving"}
    assert all(set(r) == {"eis", "titel", "eistekst", "betekent", "wettelijk", "bron"} for r in lijst["rijen"])
    wettelijk = {r["eis"] for r in lijst["rijen"] if r["wettelijk"]}
    assert wettelijk == {"SVB-A-OS-09", "SVB-A-TS-09", "JSHICT-AVG-28"}
    assert "SEAL-2" in lijst["inleiding"] and "17 eisen" in lijst["inleiding"] and "{" not in lijst["inleiding"]


def test_csv_vorm(lijst):
    tekst = leverancier.maak_csv(lijst)
    assert tekst.startswith("﻿eis;titel;eistekst;wettelijk;voldoet;toelichting;bewijs\r\n")
    assert tekst.count("\r\n") == len(lijst["rijen"]) + 1


# ------------------------------------------------------------------ CSV heen en terug

@pytest.mark.parametrize("variant", ["gewoon", "zonder BOM", "met komma"])
def test_csv_heen_en_terug(lijst, ids, variant):
    tekst = leverancier.maak_csv(lijst)
    if variant == "zonder BOM":
        tekst = tekst.lstrip("﻿")
    rijen = list(__import__("csv").reader(tekst.lstrip("﻿").splitlines(), delimiter=";"))
    for rij in rijen[1:]:
        rij[4:] = ["Ja ", "Zo doen wij het; echt", "Rapport 1, blz. 2"]
    teken = "," if variant == "met komma" else ";"
    import csv as _csv
    import io
    uit = io.StringIO()
    _csv.writer(uit, delimiter=teken, lineterminator="\r\n").writerows(rijen)
    antwoorden, fouten, gelezen = leverancier.lees_csv(("﻿" if variant != "zonder BOM" else "") + uit.getvalue(), ids)
    assert fouten == [] and gelezen == len(ids)
    assert antwoorden[ids[0]] == {"voldoet": "ja", "toelichting": "Zo doen wij het; echt", "bewijs": "Rapport 1, blz. 2"}


def test_regels_voor_de_kopregel_worden_overgeslagen(ids):
    tekst = NOORD.read_text(encoding="utf-8")
    assert tekst.startswith("﻿FICTIEF voorbeeld")
    _, fouten, gelezen = leverancier.lees_csv(tekst, ids)
    assert fouten == [] and gelezen == 17


# ------------------------------------------------------------------ fouten

def test_onbekende_eis_en_foute_waarde_geven_een_fout(lijst, ids):
    tekst = _ingevuld(lijst, {ids[0]: ("ja", "", "b"), ids[1]: ("misschien", "", ""), ids[2]: ("nee", "", "")})
    tekst += "SVB-X-99;t;e;nee;ja;;\r\n"
    antwoorden, fouten, gelezen = leverancier.lees_csv(tekst, ids)
    assert gelezen == 2 and set(antwoorden) == {ids[0], ids[2]}
    assert [f["regel"] for f in fouten] == [3, 5]
    assert "misschien" in fouten[0]["reden"] and "'ja', 'deels' of 'nee'" in fouten[0]["reden"]
    assert "SVB-X-99" in fouten[1]["reden"] and "overgeslagen" in fouten[1]["reden"]


def test_dubbele_eis_telt_een_keer(lijst, ids):
    tekst = _ingevuld(lijst, {ids[0]: ("ja", "", "b")}) + f"{ids[0]};t;e;nee;nee;;\r\n"
    antwoorden, fouten, _ = leverancier.lees_csv(tekst, ids)
    assert antwoorden[ids[0]]["voldoet"] == "ja" and "twee keer" in fouten[0]["reden"]


def test_geen_kopregel_en_te_groot(ids):
    with pytest.raises(leverancier.OngeldigBestand, match="kopregel"):
        leverancier.lees_csv("a;b;c\r\n1;2;3\r\n", ids)
    with pytest.raises(leverancier.OngeldigBestand, match="te groot"):
        leverancier.lees_csv("eis;voldoet\r\n" + "x" * 1_000_001, ids)


# ------------------------------------------------------------------ tellen

def test_ontbrekende_eis_wordt_niet_beantwoord(lijst, ids):
    antwoorden, _, _ = leverancier.lees_csv(_ingevuld(lijst, {ids[0]: ("ja", "", "rapport")}), ids)
    telling, _, per_eis = leverancier.tel(lijst["rijen"], antwoorden)
    assert per_eis[ids[0]] == "aangetoond" and per_eis[ids[1]] == "niet_beantwoord"
    assert telling["niet_beantwoord"] == len(ids) - 1


def test_telling_per_status(lijst, ids):
    antw = {ids[0]: ("ja", "", "rapport"), ids[1]: ("ja", "uitleg", ""), ids[2]: ("deels", "", "x"),
            ids[3]: ("nee", "", ""), ids[4]: ("", "nog niet", "")}
    antwoorden, _, _ = leverancier.lees_csv(_ingevuld(lijst, antw), ids)
    telling, _, _ = leverancier.tel(lijst["rijen"], antwoorden)
    assert telling == {"aangetoond": 1, "ja_zonder_bewijs": 1, "deels": 1, "nee": 1,
                       "niet_beantwoord": len(ids) - 4, "totaal": len(ids)}


def test_wettelijk_niet_aangetoond_wordt_gemeld(lijst, ids):
    wettelijk = [r["eis"] for r in lijst["rijen"] if r["wettelijk"]]
    alles_ja = {i: ("ja", "", "bewijs") for i in ids}
    alles_ja[wettelijk[0]] = ("ja", "", "")            # ja zonder bewijs: niet aangetoond
    antwoorden, _, _ = leverancier.lees_csv(_ingevuld(lijst, alles_ja), ids)
    _, wettelijk_niet, _ = leverancier.tel(lijst["rijen"], antwoorden)
    assert wettelijk_niet == [wettelijk[0]]


def test_telregels_staan_in_het_regelbestand():
    doc = leverancier.regels()
    assert [s["status"] for s in doc["statussen"]] == list(leverancier.STATUSSEN)
    assert "geen cijfer" in doc["regels_tekst"]


def test_demodata_noord_sterk_zuid_met_gaten(tmp_path):
    nr = leverancier.bewaar_aanvraag({"naam": "demo", "organisatie": "", "invoer": BAG}, tmp_path)["id"]
    for naam, pad in (("Leverancier Noord (fictief)", NOORD), ("Leverancier Zuid (fictief)", ZUID)):
        leverancier.bewaar_leverancier(nr, {"naam": naam, "csv": pad.read_text(encoding="utf-8")}, tmp_path)
    noord, zuid = leverancier.vergelijking(nr, tmp_path)["leveranciers"]
    assert noord["telling"]["aangetoond"] >= 15 and noord["wettelijk_niet_aangetoond"] == []
    t = zuid["telling"]
    assert t["deels"] and t["nee"] and t["ja_zonder_bewijs"] and zuid["wettelijk_niet_aangetoond"]


# ------------------------------------------------------------------ database

def test_database_van_versie_1_wordt_bijgewerkt(tmp_path):
    pad = database.pad_in(tmp_path)
    oud = sqlite3.connect(pad)
    oud.executescript("CREATE TABLE schema (versie INTEGER NOT NULL); INSERT INTO schema VALUES (1);"
                      "CREATE TABLE keuze (id INTEGER PRIMARY KEY, voorstel_id INTEGER, tijd TEXT, actie TEXT, eind_waarde TEXT);"
                      "INSERT INTO keuze VALUES (1, 1, 't', 'genegeerd', NULL);")
    oud.commit()
    oud.close()
    db = database.verbind(pad)
    assert db.execute("SELECT versie FROM schema").fetchone()[0] == database.SCHEMA_VERSIE == 2
    assert db.execute("SELECT COUNT(*) FROM keuze").fetchone()[0] == 1          # oude gegevens blijven
    assert db.execute("SELECT COUNT(*) FROM aanvraag").fetchone()[0] == 0
    db.close()


def test_nieuwere_database_wordt_geweigerd(tmp_path):
    database.verbind(database.pad_in(tmp_path)).close()
    db = sqlite3.connect(database.pad_in(tmp_path))
    db.execute("UPDATE schema SET versie = 99")
    db.commit()
    db.close()
    with pytest.raises(RuntimeError, match="schemaversie 99"):
        database.verbind(database.pad_in(tmp_path))


# ------------------------------------------------------------------ endpoints

@pytest.fixture
def server(tmp_path):
    spec = importlib.util.spec_from_file_location("inkooptafel_server_leverancier", SERVER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.LOGMAP = tmp_path
    srv = mod.maak_server(0)
    draad = threading.Thread(target=srv.serve_forever, daemon=True)
    draad.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _vraag(poort, methode, pad, body=None):
    c = http.client.HTTPConnection("127.0.0.1", poort, timeout=30)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    c.request(methode, pad, body=data, headers={"Content-Type": "application/json"} if data else {})
    r = c.getresponse()
    tekst = r.read().decode("utf-8")
    c.close()
    return r.status, r.getheader("Content-Type"), tekst


def test_endpoints_van_begin_tot_eind(server):
    st, _, b = _vraag(server, "GET", "/api/vragenlijst?testaankoop=bag-purmerend")
    assert st == 200 and len(json.loads(b)["rijen"]) == 17
    st, _, b = _vraag(server, "POST", "/api/vragenlijst", BAG)
    assert st == 200 and json.loads(b)["niveau"] == "SEAL-2"
    st, soort, csvtekst = _vraag(server, "POST", "/api/vragenlijst.csv", BAG)
    assert st == 200 and soort.startswith("text/csv") and csvtekst.startswith("﻿eis;titel")

    st, _, b = _vraag(server, "POST", "/api/aanvraag", {"naam": "BAG", "organisatie": "Gemeente X", "invoer": BAG})
    assert st == 200
    nr = json.loads(b)["id"]
    st, _, b = _vraag(server, "POST", f"/api/aanvraag/{nr}/leverancier",
                      {"naam": "Leverancier Zuid (fictief)", "csv": ZUID.read_text(encoding="utf-8")})
    uit = json.loads(b)
    assert st == 200 and uit["gelezen"] == 17 and uit["fouten"] == [] and isinstance(uit["id"], int)

    lijst = json.loads(_vraag(server, "GET", "/api/aanvragen")[2])
    assert lijst == [{"id": nr, "naam": "BAG", "organisatie": "Gemeente X", "niveau": "SEAL-2",
                      "tijd": lijst[0]["tijd"], "aantal_leveranciers": 1}]
    a = json.loads(_vraag(server, "GET", f"/api/aanvraag/{nr}")[2])
    assert set(a) == {"id", "naam", "organisatie", "invoer", "uitkomst_kort", "leveranciers"}
    assert a["uitkomst_kort"]["niveau"] == "SEAL-2" and a["leveranciers"][0]["naam"] == "Leverancier Zuid (fictief)"

    v = json.loads(_vraag(server, "GET", f"/api/aanvraag/{nr}/vergelijking")[2])
    assert set(v) == {"leveranciers", "eisen", "regels"}
    lev = v["leveranciers"][0]
    assert set(lev["telling"]) == {"aangetoond", "ja_zonder_bewijs", "deels", "nee", "niet_beantwoord", "totaal"}
    assert lev["wettelijk_niet_aangetoond"]
    eis = v["eisen"][0]
    assert set(eis) == {"eis", "titel", "wettelijk", "per_leverancier"}
    assert set(eis["per_leverancier"][str(lev["id"])]) == {"status", "toelichting", "bewijs"}


def test_endpoints_fouten(server):
    assert _vraag(server, "GET", "/api/aanvraag/999")[0] == 404
    assert _vraag(server, "GET", "/api/aanvraag/999/vergelijking")[0] == 404
    assert _vraag(server, "POST", "/api/aanvraag/999/leverancier", {"naam": "x", "csv": "eis;voldoet\r\n"})[0] == 404
    st, _, b = _vraag(server, "POST", "/api/aanvraag", {"organisatie": "x", "invoer": BAG})
    assert st == 400 and "naam" in json.loads(b)["fout"]
    st, _, b = _vraag(server, "POST", "/api/aanvraag", {"naam": "x", "invoer": {"onzin": 1}})
    assert st == 400
    assert _vraag(server, "GET", "/api/vragenlijst")[0] == 400
    nr = json.loads(_vraag(server, "POST", "/api/aanvraag", {"naam": "x", "invoer": BAG})[2])["id"]
    st, _, b = _vraag(server, "POST", f"/api/aanvraag/{nr}/leverancier", {"naam": "x", "csv": "zomaar tekst"})
    assert st == 400 and "kopregel" in json.loads(b)["fout"]
    st, _, b = _vraag(server, "POST", f"/api/aanvraag/{nr}/leverancier",
                      {"naam": "x", "csv": "eis;voldoet\r\nSVB-X-1;ja\r\n"})
    assert st == 400 and "niets opgeslagen" in json.loads(b)["fout"]


def test_te_grote_upload_wordt_geweigerd(server):
    nr = json.loads(_vraag(server, "POST", "/api/aanvraag", {"naam": "x", "invoer": BAG})[2])["id"]
    st, _, b = _vraag(server, "POST", f"/api/aanvraag/{nr}/leverancier",
                      {"naam": "x", "csv": "eis;voldoet\r\n" + "a" * 1_100_000})
    assert st == 400 and "te groot" in json.loads(b)["fout"]
    assert json.loads(_vraag(server, "GET", f"/api/aanvraag/{nr}")[2])["leveranciers"] == []
