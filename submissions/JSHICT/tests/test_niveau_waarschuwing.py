"""Een eigen niveau lager dan de toets: mag, met reden, maar met een waarschuwing.

Besluit van Josh (9 december): lager kiezen mag alleen met een reden en een duidelijke
waarschuwing; hoger mag met een reden, zonder waarschuwing. De tekst staat in
regels/niveau.yaml (afwijken.waarschuwing_lager), het veld in de uitkomst is niveau.waarschuwing.

Er is geen testaankoop in cases/ met een lager niveau; daarom rekenen deze tests er zelf een.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from motor import CASES_DIR, bereken, regels
from motor.regels import laad_case
from motor.stap1 import InvoerFout

NU = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
EXPORT_JS = Path(__file__).resolve().parent.parent / "app" / "static" / "export.js"
REDEN = "Besluit van de directie van 8 december, zie de notitie in het dossier."


def ggd(keuze: str | None = None, reden: str | None = REDEN) -> dict:
    """De forensische applicatie: de toets geeft SEAL-3."""
    invoer = laad_case(CASES_DIR / "ggd-forensisch.yaml")
    if keuze:
        invoer["niveau_keuze"] = keuze
        invoer["niveau_reden"] = reden
    return bereken(invoer, nu=NU)


def test_lager_geeft_een_waarschuwing_met_de_juiste_niveaus():
    u = ggd("SEAL-2")
    n = u["niveau"]
    assert n["seal"] == "SEAL-2" and n["indicatief"] == "SEAL-3"
    w = n["waarschuwing"]
    assert w.startswith("U kiest een lager niveau dan de toets aangeeft (SEAL-2 in plaats van SEAL-3).")
    assert "Leg vast wie dit besloot en waarom" in w and "CISO" in w
    assert "{" not in w, "een plek voor een getal is niet ingevuld"


@pytest.mark.parametrize("keuze", [None, "SEAL-3", "SEAL-4"])
def test_gelijk_of_hoger_geeft_geen_waarschuwing(keuze):
    u = ggd(keuze)
    assert "waarschuwing" in u["niveau"] and u["niveau"]["waarschuwing"] is None


def test_alle_testaankopen_hebben_het_veld_en_geen_waarschuwing():
    # geen van de acht kiest lager: de bestaande uitkomsten blijven zonder waarschuwing
    for pad in sorted(CASES_DIR.glob("*.yaml")):
        assert bereken(laad_case(pad), nu=NU)["niveau"]["waarschuwing"] is None, pad.stem


@pytest.mark.parametrize("reden", [None, "", "   "])
def test_lager_zonder_reden_wordt_geweigerd(reden):
    with pytest.raises(InvoerFout, match="geen reden"):
        ggd("SEAL-2", reden)


def test_weggelaten_zegt_dat_een_eis_alleen_door_het_lagere_niveau_wegvalt():
    toets, lager = ggd(), ggd("SEAL-2")
    bij_toets = {r["id"] for k in ("eisen", "actielijst", "controleren") for r in toets[k]}
    bij_toets_weg_niveau = {r["id"] for r in toets["weggelaten"] if r["soort"] == "niveau"}
    door_lager = {r["id"]: r for r in lager["weggelaten"] if r.get("door_lager_niveau")}
    assert door_lager, "er moeten eisen door het lagere niveau wegvallen"
    for eid, r in door_lager.items():
        assert r["soort"] == "niveau"
        assert "Bij SEAL-3, het niveau dat de toets aangeeft, valt deze eis niet weg door het niveau" in r["reden"]
        assert "doordat u zelf SEAL-2 koos" in r["reden"]
        assert eid not in bij_toets_weg_niveau
    # wat bij de toets ook al door het niveau wegviel (alleen SEAL-4), krijgt die zin niet
    for r in lager["weggelaten"]:
        if r["id"] in bij_toets_weg_niveau:
            assert not r.get("door_lager_niveau"), r["id"]
    # en bij gelijk of hoger komt de zin nergens voor
    for u in (toets, ggd("SEAL-4")):
        assert not any(r.get("door_lager_niveau") for r in u["weggelaten"])
    # samen: precies de eisen die bij de toets niet door het niveau wegvielen en nu wel
    weg_niveau_lager = {r["id"] for r in lager["weggelaten"] if r["soort"] == "niveau"}
    assert set(door_lager) == weg_niveau_lager - bij_toets_weg_niveau


def test_de_tekst_staat_in_de_regels_niet_in_de_code():
    af = regels.niveau()["afwijken"]
    for veld in ("waarschuwing_lager", "weggelaten_door_lager"):
        assert "{gekozen}" in af[veld] and "{toets}" in af[veld]


def _markdown(u: dict, tmp_path: Path) -> str:
    pad = tmp_path / "uitkomst.json"
    pad.write_text(json.dumps(u, ensure_ascii=False), encoding="utf-8")
    code = ("const a=require(process.argv[1]);const d=require(process.argv[2]);"
            "process.stdout.write(a.maakMarkdown(d))")
    return subprocess.run(["node", "-e", code, str(EXPORT_JS), str(pad)], check=True,
                          capture_output=True, encoding="utf-8").stdout


@pytest.mark.skipif(not shutil.which("node"), reason="Node is nodig voor export.js")
@pytest.mark.xfail(strict=True, reason=(
    "export.js (app/static, worker 4) zet niveau.waarschuwing nog niet bovenaan. Is dat gebouwd, "
    "dan slaagt deze test en meldt pytest XPASS als fout: haal dan deze xfail-regel weg."))
def test_export_zet_de_waarschuwing_bovenaan(tmp_path):
    u = ggd("SEAL-2")
    md = _markdown(u, tmp_path)
    regel = "> **Let op:** " + u["niveau"]["waarschuwing"]
    assert regel in md
    # bovenaan: voor het eerste tussenkopje
    assert md.index(regel) < md.index("\n## ")


@pytest.mark.skipif(not shutil.which("node"), reason="Node is nodig voor export.js")
def test_export_zonder_waarschuwing_heeft_geen_let_op(tmp_path):
    md = _markdown(ggd("SEAL-4"), tmp_path)
    assert "> **Let op:**" not in md
