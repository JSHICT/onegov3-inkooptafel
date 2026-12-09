"""Geen technische namen in zinnen voor de inkoper (opdracht 54).

Een zin voor de lezer is elke tekst met een spatie in de uitkomst, behalve de velden die bewust
technisch zijn: '*_technisch', 'meta', 'naslag' (eigen bronnen en bestandsnamen) en
'kruisverwijzing' (herkomst uit het SVB-label; de export vertaalt die zelf, zie app/static/export.js).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from motor import regels
from motor.uitkomst import bereken

CASES = sorted((Path(__file__).resolve().parents[1] / "cases").glob("*.yaml"))
TECHNISCH = {"meta", "naslag", "kruisverwijzing"}
WOORD_MET_UNDERSCORE = re.compile(r"\b\w*_\w*\b")

# Zoals het scherm nu een aankoop stuurt: de vijf toetsvragen van VRAGEN_TOETS, geen B-vragen.
ZOALS_HET_SCHERM = {
    "antwoorden": {"gevolg_72u": "merkbaar", "noodoplossing": "ja", "oordeel": "kern", "V5": "ja", "V3": "nee"},
    "scope": {"leverancier_beheert_dienst": True, "cloud": True, "persoonsgegevens": True,
              "gevoelige_gegevens": False, "ai": False, "ketenkoppeling": False, "extra_eisen_bestuur": False},
}


def zinnen(x, pad=""):
    """(pad, tekst) voor elke zin voor de lezer."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k in TECHNISCH or "technisch" in str(k):
                continue
            yield from zinnen(v, f"{pad}.{k}")
    elif isinstance(x, list):
        for v in x:
            yield from zinnen(v, pad)
    elif isinstance(x, str) and " " in x:
        yield pad, x


INVOEREN = [pytest.param(yaml.safe_load(p.read_text(encoding="utf-8")), id=p.stem) for p in CASES] + [
    pytest.param({}, id="lege-aankoop"),
    pytest.param(ZOALS_HET_SCHERM, id="zoals-het-scherm"),
]


@pytest.mark.parametrize("invoer", INVOEREN)
def test_geen_woord_met_underscore_in_zinnen_voor_de_lezer(invoer):
    fout = [(pad, w, tekst[:90]) for pad, tekst in zinnen(bereken(invoer))
            for w in WOORD_MET_UNDERSCORE.findall(tekst)]
    assert not fout, fout


def test_acht_testaankopen_gevonden():
    assert len(CASES) == 8


def test_beschikbaarheid_onbekend_in_gewone_woorden():
    """De melding van worker 3: '... nog niet bekend is of B_score.'"""
    niv = bereken(ZOALS_HET_SCHERM)["niveau"]
    assert niv["seal"] == "SEAL-3" and niv["herkomst"] == "indicatief, voorzichtig"
    assert "B_score" not in niv["redenering"]
    assert "nog niet bekend is of de dienst na uitval snel weer moet werken (beschikbaarheid" in niv["redenering"]
    assert "B_score" in niv["redenering_technisch"]          # voor de jury blijft de naam staan


def test_met_een_b_vraag_werkt_het_niveau_en_dacc():
    """Het gat uit docs/VRAGEN-GAT.md: één B-vraag maakt SEAL-2 en de DACC-indicatie mogelijk."""
    invoer = {**ZOALS_HET_SCHERM, "antwoorden": {**ZOALS_HET_SCHERM["antwoorden"], "B3": "16-werkuren"}}
    uit = bereken(invoer)
    assert uit["niveau"]["seal"] == "SEAL-2"
    assert (uit["dacc"]["k"], uit["dacc"]["d"], uit["dacc"]["seal"]) == ("K2", "D2", "SEAL-2")


def test_in_woorden_vlag_en_tabel():
    assert regels.in_woorden("ai") == "er AI in de dienst zit"
    assert regels.in_woorden("B_score").startswith("de dienst na uitval snel weer moet werken")


def test_in_woorden_weigert_een_onbekende_naam():
    with pytest.raises(regels.RegelFout, match="namen_in_zinnen"):
        regels.in_woorden("I_score")


def test_elke_naam_in_de_niveauregels_heeft_woorden():
    for r in regels.niveau()["profielregels"]:
        for blok in r["als"]:
            for naam in blok.get("een_van", {}):
                assert "_" not in regels.in_woorden(naam), naam
