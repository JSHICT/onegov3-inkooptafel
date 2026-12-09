"""Het nepmodel (zonder sleutel, voor de jury): een ontkenning wordt nooit een 'ja'. Geen netwerk."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from motor.voorstel import nepmodel
from motor.voorstel.controle import controleer
from motor.voorstel.vragen import alle_vragen

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"


def _stel_voor(tekst: str) -> dict[str, tuple[str, str]]:
    return {v["vraag"]: (v["waarde"], v["citaat"]) for v in nepmodel.voorstellen(tekst, alle_vragen())}


def test_geen_ai_geeft_nooit_ai_ja():
    assert _stel_voor("Er zit geen AI in.")["ai"] == ("nee", "geen AI")


@pytest.mark.parametrize("tekst", ["Zonder AI.", "Het pakket werkt niet met AI.",
                                   "Er wordt geen kunstmatige intelligentie gebruikt."])
def test_andere_ontkenningen_van_ai_geven_nee(tekst):
    assert _stel_voor(tekst)["ai"][0] == "nee"


def test_chatbot_met_ai_geeft_ai_ja():
    assert _stel_voor("Wij willen een chatbot met AI op de gemeentesite.")["ai"] == ("ja", "AI")


def test_gekoppeld_aan_geeft_een_koppeling():
    assert _stel_voor("Het portaal is gekoppeld aan landelijke voorzieningen.")["ketenkoppeling"] == \
        ("ja", "gekoppeld")


def test_niet_gekoppeld_geeft_nee():
    assert _stel_voor("Het is niet gekoppeld aan systemen van ketenpartners.")["ketenkoppeling"] == \
        ("nee", "niet gekoppeld")


def test_geen_bijzondere_gegevens_geeft_nee():
    assert _stel_voor("Er staan geen medische of andere bijzondere persoonsgegevens in.")[
        "gevoelige_gegevens"][0] == "nee"
    assert _stel_voor("Medische of andere bijzondere gegevens staan er niet in.")["gevoelige_gegevens"][0] == "nee"


def _kwesties() -> dict[str, str]:
    k = json.loads((STATIC / "kwesties.json").read_text(encoding="utf-8"))
    uit = {q["naam"]: q["omschrijving"] for q in k["kwesties"] if "omschrijving" in q}
    uit["voorbeeld"] = json.loads((STATIC / "voorbeeld.json").read_text(encoding="utf-8"))["omschrijving"]
    return uit


# Wat de tekst van elke demo-kwestie zegt; het nepmodel mag daar nergens tegenin gaan.
VERWACHT = {
    "wmo-portaal": {"leverancier_beheert_dienst": "ja", "cloud": "ja", "persoonsgegevens": "ja",
                    "gevoelige_gegevens": "ja", "ai": "nee", "ketenkoppeling": "ja"},
    "chatbot-ai": {"leverancier_beheert_dienst": "ja", "cloud": "ja", "persoonsgegevens": "ja",
                   "gevoelige_gegevens": "nee", "ai": "ja", "ketenkoppeling": "nee"},
    "voorbeeld": {"leverancier_beheert_dienst": "ja", "cloud": "ja", "persoonsgegevens": "ja",
                  "gevoelige_gegevens": "nee", "ai": "nee", "ketenkoppeling": "nee"},
}


def test_de_drie_kwesties_zijn_er():
    assert set(_kwesties()) == set(VERWACHT)


@pytest.mark.parametrize("naam", sorted(VERWACHT))
def test_nepmodel_spreekt_de_kwestie_nergens_tegen(naam):
    gekregen = {v: w for v, (w, _) in _stel_voor(_kwesties()[naam]).items()}
    assert gekregen == VERWACHT[naam]


@pytest.mark.parametrize("naam", sorted(VERWACHT))
def test_elk_nepvoorstel_komt_door_de_controle(naam):
    tekst = _kwesties()[naam]
    ruw = nepmodel.antwoord([{"role": "user", "content": json.dumps({"omschrijving": tekst,
                                                                     "vragen": alle_vragen()})}])
    goed, weg = controleer(ruw, tekst, alle_vragen())
    assert weg == []
    assert len(goed) == len(VERWACHT[naam])
