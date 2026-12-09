"""De DACC-indicatie (K x D -> SEAL): EIGEN VOORSTEL, informatief. Zie regels/dacc.yaml."""

from __future__ import annotations

import copy

import pytest

from motor import CASES_DIR, REGELS_DIR, bereken, dacc
from motor.regels import laad_case

K = ["K1", "K2", "K3", "K4"]
D = ["D1", "D2", "D3", "D4"]

# De matrix zoals besloten (control tower, 9 december). Staat hier nog een keer, zodat een
# wijziging in dacc.yaml niet ongemerkt blijft.
MATRIX = {
    "D1": ["SEAL-1", "SEAL-2", "SEAL-2", "SEAL-3"],
    "D2": ["SEAL-2", "SEAL-2", "SEAL-3", "SEAL-3"],
    "D3": ["SEAL-2", "SEAL-3", "SEAL-3", "SEAL-4"],
    "D4": ["SEAL-3", "SEAL-3", "SEAL-4", "SEAL-4"],
}


def test_het_bestand_zegt_bovenaan_dat_het_een_eigen_voorstel_is():
    kop = (REGELS_DIR / "dacc.yaml").read_text(encoding="utf-8").splitlines()[0]
    assert kop == "# EIGEN VOORSTEL van team JSHICT, niet afgestemd met het DACC."
    tekst = (REGELS_DIR / "dacc.yaml").read_text(encoding="utf-8")
    assert "They do not map one to one" in tekst and "You do not have to invent this step" in tekst


@pytest.mark.parametrize("pk, b, klasse", [
    ("kritiek", None, "K4"), ("kritiek", 1, "K4"), ("kritiek", 5, "K4"),
    ("kern", 5, "K3"), ("kern", 4, "K3"), ("kern", 3, "K2"), ("kern", 1, "K2"),
    ("ondersteunend", 5, "K2"), ("ondersteunend", 4, "K2"), ("ondersteunend", 3, "K1"),
    ("ondersteunend", 1, "K1"),
])
def test_k_regels(pk, b, klasse):
    k, uitleg = dacc.bepaal_k(pk, b)
    assert k == klasse and uitleg.startswith(klasse + ": ")


@pytest.mark.parametrize("pk, b, woord", [
    ("kern", None, "beschikbaarheid"), ("ondersteunend", None, "ondersteunend proces"),
    ("onbekend", 4, "'onbekend'"), ("beoordeling-nodig", 4, "'beoordeling-nodig'"), (None, None, "'onbekend'"),
])
def test_k_niet_te_bepalen_met_reden(pk, b, woord):
    k, uitleg = dacc.bepaal_k(pk, b)
    assert k is None and uitleg.startswith("Niet te bepalen: ") and woord in uitleg


@pytest.mark.parametrize("v, gevoelig, klasse", [
    ("openbaar", None, "D1"), ("openbaar", True, "D1"),
    ("vertrouwelijk", False, "D2"), ("vertrouwelijk", True, "D3"),
    ("geheim", None, "D4"), ("geheim", False, "D4"),
])
def test_d_regels(v, gevoelig, klasse):
    d, uitleg = dacc.bepaal_d(v, gevoelig)
    assert d == klasse and uitleg.startswith(klasse + ": ")


@pytest.mark.parametrize("v, gevoelig, woord", [
    ("vertrouwelijk", None, "bijzondere persoonsgegevens"), ("onbekend", True, "'onbekend'"), (None, None, "'onbekend'"),
])
def test_d_niet_te_bepalen_met_reden(v, gevoelig, woord):
    d, uitleg = dacc.bepaal_d(v, gevoelig)
    assert d is None and uitleg.startswith("Niet te bepalen: ") and woord in uitleg


@pytest.mark.parametrize("d", D)
@pytest.mark.parametrize("k", K)
def test_de_hele_matrix(k, d):
    assert dacc.regels()["matrix"][d][k] == MATRIX[d][K.index(k)]


def test_een_zwaardere_klasse_geeft_nooit_een_lager_niveau():
    m = dacc.regels()["matrix"]
    n = dacc.SEAL_VOLGORDE.index
    for d in D:
        assert [n(m[d][k]) for k in K] == sorted(n(m[d][k]) for k in K)
    for k in K:
        assert [n(m[d][k]) for d in D] == sorted(n(m[d][k]) for d in D)


def _profiel(pk="kern", b=3, v="vertrouwelijk"):
    return {"proceskritikaliteit": pk, "B": b, "V": v}


def test_verschil_bericht_hoger_lager_en_gelijk():
    hoger = dacc.indicatie(_profiel("kritiek", None, "geheim"), {}, "SEAL-3")
    assert hoger["seal"] == "SEAL-4" and hoger["verschil"] == (
        "De DACC-indicatie (eigen voorstel) komt uit op SEAL-4; de regels uit de SVB-profielen op "
        "SEAL-3. U kunt zelf een hoger niveau kiezen, met een reden.")
    lager = dacc.indicatie(_profiel("ondersteunend", 2, "openbaar"), {}, "SEAL-2")
    assert lager["seal"] == "SEAL-1" and "houdt SEAL-2 aan" in lager["verschil"] and "waarschuwt" in lager["verschil"]
    gelijk = dacc.indicatie(_profiel(), {"gevoelige_gegevens": False}, "SEAL-2")
    assert gelijk["seal"] == "SEAL-2" and gelijk["verschil"] is None


def test_vorm_van_het_veld_en_niet_te_bepalen():
    uit = dacc.indicatie(_profiel("onbekend", None, "onbekend"), {}, "SEAL-3")
    assert set(uit) == {"k", "d", "seal", "eigen_voorstel", "verschil", "uitleg_k", "uitleg_d", "status"}
    assert uit["eigen_voorstel"] is True and uit["seal"] is None and uit["verschil"] is None
    half = dacc.indicatie(_profiel("kritiek", None, "onbekend"), {}, "SEAL-3")
    assert half["k"] == "K4" and half["d"] is None and half["seal"] is None


VERWACHT = {  # case: (K, D, DACC-SEAL, ons SEAL uit de regels)
    "bag-purmerend-seal3": ("K2", "D2", "SEAL-2", "SEAL-2"),
    "bag-purmerend": ("K2", "D2", "SEAL-2", "SEAL-2"),
    "ggd-forensisch": (None, None, None, "SEAL-3"),
    "menging-ggd-ai-bestuur-seal4": ("K4", "D4", "SEAL-4", "SEAL-3"),
    "menging-hosting-zonder-cloud": ("K4", "D3", "SEAL-4", "SEAL-3"),
    "menging-kantoorsuite-cloud": (None, None, None, "SEAL-3"),
    "menging-zelf-beheerd-zonder-persoonsgegevens": ("K1", "D1", "SEAL-1", "SEAL-2"),
    "reseller-ggd-hn": (None, None, None, "SEAL-3"),
}


@pytest.mark.parametrize("naam", sorted(VERWACHT))
def test_de_acht_testaankopen(naam):
    u = bereken(laad_case(CASES_DIR / f"{naam}.yaml"))
    k, d, seal, ons = VERWACHT[naam]
    assert (u["dacc"]["k"], u["dacc"]["d"], u["dacc"]["seal"], u["niveau"]["indicatief"]) == (k, d, seal, ons)
    assert (u["dacc"]["verschil"] is not None) == (seal is not None and seal != ons)


@pytest.mark.parametrize("naam", sorted(VERWACHT))
def test_geen_invloed_op_niveau_en_selectie(naam, monkeypatch):
    """Zet de hele matrix op SEAL-4 (of SEAL-1): niveau, lijsten en tellers blijven gelijk."""
    invoer = laad_case(CASES_DIR / f"{naam}.yaml")
    voor = bereken(copy.deepcopy(invoer))
    echte = dacc.regels()
    for seal in ("SEAL-1", "SEAL-4"):
        anders = copy.deepcopy(echte)
        anders["matrix"] = {d: {k: seal for k in K} for d in D}
        monkeypatch.setattr(dacc, "regels", lambda a=anders: a)
        na = bereken(copy.deepcopy(invoer))
        for veld in ("niveau", "eisen", "weggelaten", "controleren", "actielijst", "tellers", "scope"):
            assert na[veld] == voor[veld], veld
