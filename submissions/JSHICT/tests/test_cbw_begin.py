"""Een eis uit de Cyberbeveiligingswet zegt eerlijk dat hij alleen geldt voor wie eronder valt (opdracht 66).

Welke eisen dat zijn, volgt uit het label in data/svb-maatregelen.yaml (begint met Cbw of Cbb), niet
uit een lijst in deze test.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from motor import bereken
from motor.regels import laad_case

TEAM = Path(__file__).resolve().parents[1]
BIB = yaml.safe_load((TEAM.parents[1] / "data" / "svb-maatregelen.yaml").read_text(encoding="utf-8"))["requirements"]
ZINNEN = yaml.safe_load((TEAM / "regels" / "eisen-in-gewone-taal.yaml").read_text(encoding="utf-8"))["eisen"]
BEGIN = "Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: "
CBW = sorted(r["id"] for r in BIB if str(r.get("source_label") or "").startswith(("Cbw", "Cbb")))


def test_er_zijn_cbw_eisen_in_alle_drie_de_profielen():
    assert len(CBW) == 16
    assert {i.split("-")[1] for i in CBW} == {"A", "B", "C"}


@pytest.mark.parametrize("eis", CBW)
def test_elke_cbw_eis_begint_met_de_wettelijke_ondergrens(eis):
    zin = ZINNEN[eis]
    assert zin.startswith(BEGIN), zin
    assert len(zin.split()) <= 30
    assert zin[len(BEGIN):][:1].islower(), "na de dubbele punt loopt de zin gewoon door"


def test_geen_andere_eis_begint_zo():
    anders = [k for k, z in ZINNEN.items() if k not in CBW and "Cyberbeveiligingswet" in z]
    assert anders == []
    assert not any(z.startswith("Verplicht volgens") for z in ZINNEN.values())


def test_de_avg_eis_noemt_de_avg_en_niet_de_cbw():
    zin = ZINNEN["JSHICT-AVG-28"]
    assert "AVG" in zin and "Cyberbeveiligingswet" not in zin


def test_het_begin_staat_ook_in_de_uitkomst():
    uit = bereken(laad_case(TEAM / "cases" / "bag-purmerend.yaml"))
    alle = {e["id"]: e for k in ("eisen", "actielijst", "controleren") for e in uit[k]}
    cbw_hier = [i for i in CBW if i in alle]
    assert cbw_hier, "BAG heeft wettelijke eisen van profiel A"
    for i in cbw_hier:
        assert alle[i]["betekent_voor_u"].startswith(BEGIN)
    assert "Cyberbeveiligingswet" not in alle["JSHICT-AVG-28"]["betekent_voor_u"]
