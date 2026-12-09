"""Tests op regels/kruisverwijzing.yaml: aansluiting op GIBIT, de VNG-cloudhandreiking en het
EU Cloud Sovereignty Framework (S4). Draaien vanuit submissions/JSHICT:  python -m pytest
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from motor import CASES_DIR, bereken, regels
from motor.regels import RegelFout, laad_case

NU = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
KV = regels.kruisverwijzing()
BIB = {r["id"]: r for r in regels.bibliotheek()}
KOPPELINGEN = [(eid, k) for eid, e in KV["eisen"].items() for k in e.get("koppelingen", [])]


def test_elke_eis_in_de_kruisverwijzing_bestaat_en_is_uitgewerkt():
    vw = regels.voorwaarden()
    for eid in KV["eisen"]:
        assert eid in BIB, eid
        # Alleen eisen die we zelf op scope hebben nagelopen (of onze eigen AVG-eis).
        assert eid == "JSHICT-AVG-28" or regels._ja(vw[eid]["beoordeeld"]), eid


@pytest.mark.parametrize("eid,k", KOPPELINGEN, ids=[f"{e}-{k['bron']}-{k['plaats'][:12]}" for e, k in KOPPELINGEN])
def test_elke_koppeling_heeft_citaat_bron_en_plaats(eid, k):
    assert k["citaat"].strip(), eid
    assert k["plaats"].strip(), eid
    assert k["bron"] in KV["bronnen"], eid
    assert k["bron"] in regels.bronnen(), f"{k['bron']} staat niet in data/sources.yaml"
    assert KV["bronnen"][k["bron"]]["url"].startswith("https://"), eid
    # Hoogstens één zin: geen punt midden in het citaat, op 'art.' na.
    zonder_afkorting = " ".join(k["citaat"].split()).replace("art. ", "art ")
    assert zonder_afkorting.rstrip(".;").count(". ") == 0, f"{eid}: citaat is langer dan één zin"
    assert k["dekking"] in regels.DEKKING


def test_sov_doel_komt_overeen_met_het_source_label():
    met_sov = {eid: e["sov"] for eid, e in KV["eisen"].items() if e.get("sov")}
    assert met_sov, "verwacht minstens één eis met een SOV-doel"
    for eid, sov in met_sov.items():
        assert sov == regels.sov_uit_label(BIB[eid]["source_label"]), eid


def test_geen_sov_doel_bij_een_label_zonder_sov():
    for eid, e in KV["eisen"].items():
        if not regels.sov_uit_label(BIB[eid].get("source_label", "")):
            assert "sov" not in e, f"{eid}: SOV-doel zonder SOV in het label is gegokt"


def test_kruisverwijzing_verschijnt_bij_de_eis_in_de_uitkomst():
    u = bereken(laad_case(CASES_DIR / "bag-purmerend-seal3.yaml"), nu=NU)
    items = {r["id"]: r for lijst in ("eisen", "actielijst", "controleren", "weggelaten") for r in u[lijst]}
    kv = items["SVB-A-OS-06"]["kruisverwijzing"]
    assert kv["sov"] == ["SOV-1", "SOV-5"]
    assert {k["bron"] for k in kv["koppelingen"]} == {"gibit", "vng-bestek-cloud"}
    assert all(k["citaat"] and k["url"] and k["plaats"] for k in kv["koppelingen"])
    # Eisen zonder kruisverwijzing krijgen het veld niet.
    assert "kruisverwijzing" not in items["SVB-A-DS-01"]


def test_kruisverwijzing_verandert_de_selectie_niet(monkeypatch):
    case = laad_case(CASES_DIR / "ggd-forensisch.yaml")
    met = bereken(case, nu=NU)
    monkeypatch.setattr(regels, "kruisverwijzing_voor", lambda eid, label: None)
    zonder = bereken(case, nu=NU)
    for lijst in ("eisen", "actielijst", "controleren", "weggelaten"):
        assert [r["id"] for r in met[lijst]] == [r["id"] for r in zonder[lijst]], lijst


def _met(monkeypatch, doc):
    regels.kruisverwijzing.cache_clear()
    monkeypatch.setattr(regels.catalog, "load_yaml", lambda pad, _o=regels.catalog.load_yaml:
                        doc if pad.name == "kruisverwijzing.yaml" else _o(pad))


@pytest.mark.parametrize("fout,melding", [
    ({"SVB-X-99": {"sov": ["SOV-3"]}}, "bestaat niet"),
    ({"SVB-A-DS-03": {"sov": ["SOV-5"]}}, "source_label"),
    ({"SVB-A-OS-01": {"koppelingen": [{"bron": "gibit", "plaats": "artikel 28.1", "citaat": "", "dekking": "volledig"}]}}, "geen citaat"),
    ({"SVB-A-OS-01": {"koppelingen": [{"bron": "onbekend", "plaats": "x", "citaat": "x", "dekking": "volledig"}]}}, "onbekende bron"),
])
def test_een_fout_in_de_kruisverwijzing_geeft_een_duidelijke_melding(monkeypatch, fout, melding):
    doc = {"bronnen": KV["bronnen"], "eisen": fout}
    _met(monkeypatch, doc)
    try:
        with pytest.raises(RegelFout, match=melding):
            regels.kruisverwijzing()
    finally:
        monkeypatch.undo()
        regels.kruisverwijzing.cache_clear()
