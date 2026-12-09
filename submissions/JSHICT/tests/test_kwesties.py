"""De drie inkoopkwesties voor de demo (app/static/kwesties.json, opdracht 75).

Elke kwestie is een lege aankoop met alleen een omschrijving: het model stelt voor, de inkoper
beantwoordt de rest. Geen echte organisaties.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from motor import bereken
from motor.regels import laad_case

TEAM = Path(__file__).resolve().parents[1]
STATIC = TEAM / "app" / "static"
KWESTIES = json.loads((STATIC / "kwesties.json").read_text(encoding="utf-8"))["kwesties"]


def _volledig(k: dict) -> dict:
    return json.loads((STATIC / k["bestand"]).read_text(encoding="utf-8")) if k.get("bestand") else k


def _invoer(k: dict) -> dict:
    vb = _volledig(k)
    # Zoals laadInvoer() in variant-c.js: alleen een omschrijving, geen antwoorden en geen scope.
    return {"naam": vb["naam"], "aanschaf": {"kort": vb["kort"], "organisatie": vb["organisatie"],
                                               "omschrijving": vb["omschrijving"]},
            "antwoorden": {}, "scope": {}}


def test_drie_kwesties_a_b_c_en_c_is_het_bestaande_voorbeeld():
    assert [k["letter"] for k in KWESTIES] == ["A", "B", "C"]
    assert [k["kort"] for k in KWESTIES] == ["Wmo-portaal (SaaS)", "Chatbot met AI", "Roosterpakket"]
    assert KWESTIES[2]["naam"] == "voorbeeld" and KWESTIES[2]["bestand"] == "voorbeeld.json"


@pytest.mark.parametrize("k", KWESTIES, ids=lambda k: k["naam"])
def test_een_kwestie_heeft_alleen_een_omschrijving(k):
    vb = _volledig(k)
    assert vb["organisatie"] == "Voorbeeldgemeente"
    assert not {"antwoorden", "scope", "niveau_keuze", "ibd_proces"} & set(vb)
    zinnen = [z for z in re.split(r"(?<=[.!?])\s+", vb["omschrijving"].strip()) if z]
    assert 3 <= len(zinnen) <= 6 and len(vb["omschrijving"]) <= 520


@pytest.mark.parametrize("k", KWESTIES, ids=lambda k: k["naam"])
def test_een_kwestie_laadt_zonder_antwoorden(k):
    uit = bereken(_invoer(k))
    assert uit["antwoorden"] == {}
    # Zonder antwoorden houdt de tool voorzichtig het zwaardere niveau aan.
    assert "voorzichtig" in uit["niveau"]["herkomst"]


@pytest.mark.parametrize("k", KWESTIES, ids=lambda k: k["naam"])
def test_geen_echte_organisatienamen(k):
    tekst = json.dumps(_volledig(k), ensure_ascii=False)
    echt = ["Purmerend", "Amsterdam", "Utrecht", "Rotterdam", "GGD", "Hollands Noorden", "Logius", "DigiD",
            "Microsoft", "Google", "Amazon", "AWS", "Azure", "OpenAI", "Kadaster", "VNG", "IBD", "Centric",
            "PinkRoccade", "Topicus", "Suite4", "GreenPT", "DeepSeek"]
    assert [n for n in echt if n in tekst] == []
    # 'gemeente X' alleen als Voorbeeldgemeente
    assert not re.search(r"\b[Gg]emeente [A-Z]", tekst)


@pytest.mark.parametrize("k", KWESTIES[:2], ids=lambda k: k["naam"])
def test_omschrijving_zegt_niets_over_wat_de_organisatie_zelf_beslist(k):
    """Formeel kritiek, het IBD-proces, 72 uur, de noodoplossing, het oordeel en de uitval
    beantwoorden de owners zelf; de omschrijving mag ze niet voorzeggen."""
    t = k["omschrijving"].lower()
    for woord in ("kritiek", "formeel", "72 uur", "noodoplossing", "kernproces", "ondersteunend", "uitval", "werkuren"):
        assert woord not in t, woord


def test_case_parameter_en_namen():
    testaankopen = {p.stem for p in (TEAM / "cases").glob("*.yaml")}
    namen = [k["naam"] for k in KWESTIES]
    assert len(set(namen)) == 3 and not set(namen) & testaankopen
    assert all(re.fullmatch(r"[a-z0-9-]+", n) for n in namen)   # bruikbaar als ?case=<naam>
    js = (STATIC / "variant-c.js").read_text(encoding="utf-8")
    # ?case= neemt elke kwestie (en nieuw/voorbeeld) via isLeeg(); ?case=voorbeeld blijft het Roosterpakket.
    assert "(casus && isLeeg(casus))" in js
    assert "naam === NIEUW || naam === VOORBEELD || kwesties.some((k) => k.naam === naam)" in js
    assert laad_case  # de testaankopen zelf blijven werken via /api/testaankopen/<naam>
