"""Maak de twee voorbeelduitkomsten voor het scherm.

Dit is GEEN motor. Het is een hulpje dat twee vaste voorbeeldbestanden maakt in de vorm van
een uitkomst van de motor, met echte eis-ID's, titels, teksten en bronlabels uit
data/svb-maatregelen.yaml. Het scherm toont ze als de server niet draait (alleen lezen, met de
strook 'Voorbeelddata'); app/LEESMIJ.md gebruikt er een om de export buiten de browser te testen.

Twee dingen zijn hier met opzet voorlopig, en staan daarom ook in meta:
  - de scopevoorwaarden hieronder (welke vlag welke eis raakt) zijn plaatshouders;
    de echte voorwaarden staan in regels/voorwaarden.yaml, met tests;
  - de doelgroep per eis staat niet in de bibliotheek; hier staat een korte lijst eisen
    die de opdrachtgever zelf regelt, de rest geldt als leverancierseis.

Draaien (vanuit deze map, met PyYAML beschikbaar):
    python maak-voorbeelden.py
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

HIER = Path(__file__).resolve().parent
CLONE = HIER.parents[3]
BIBLIOTHEEK = CLONE / "data" / "svb-maatregelen.yaml"

NIVEAU_VOLGORDE = ["SEAL-0", "SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]

# Plaatshouder-scopevoorwaarden: eis-id -> (vlag, verwachte waarde, reden als de vlag niet klopt).
# Alleen een handvol eisen waar de koppeling voor de hand ligt. De motor gebruikt dit niet: die
# leest de echte regels uit regels/voorwaarden.yaml.
SCOPEVOORWAARDEN = {
    "SVB-B-DS-07": ("ai", True, "Er zit geen AI-dienst in deze aanschaf."),
    "SVB-C-DS-06": ("ai", True, "Er zit geen AI-dienst in deze aanschaf."),
    "SVB-B-DS-09": ("hooggerubriceerd", True,
                    "Er gaan geen bijzondere of hooggerubriceerde gegevens in deze dienst."),
    "SVB-B-OS-16": ("hooggerubriceerd", True,
                    "Er gaan geen bijzondere of hooggerubriceerde gegevens in deze dienst."),
    "SVB-B-TS-03": ("cloud", True, "Deze dienst draait niet in de cloud."),
    "SVB-C-OS-01": ("cloud", True, "Deze dienst draait niet in de cloud."),
    "SVB-B-DS-05": ("leverancier_beheert_dienst", True,
                    "De leverancier beheert de dienst niet; beheer- en supporttoegang speelt hier niet."),
    "SVB-B-OS-07": ("leverancier_beheert_dienst", True,
                    "De leverancier beheert de dienst niet; beheer- en supporttoegang speelt hier niet."),
    "SVB-C-OS-02": ("leverancier_beheert_dienst", True,
                    "De leverancier beheert de dienst niet; beheer- en supporttoegang speelt hier niet."),
    "SVB-A-DS-04": ("persoonsgegevens", True, "Er worden geen persoonsgegevens verwerkt."),
    "SVB-A-DS-07": ("persoonsgegevens", True, "Er worden geen persoonsgegevens verwerkt."),
}

# Eisen die de opdrachtgever zelf regelt: die gaan naar de actielijst in plaats van de eisenset.
HUISWERK = {
    "SVB-A-OS-03": "Rollen, verantwoordelijkheden en escalatiepaden legt de opdrachtgever zelf vast.",
    "SVB-A-OS-05": "De jurisdictionele context beoordeelt de opdrachtgever zelf, voor de aanbesteding.",
    "SVB-A-DS-07": "BIA en PIA horen bij de eigen risicoanalyse van de opdrachtgever.",
    "SVB-B-OS-13": "De soevereiniteitseisen in de inkoopcriteria zet de opdrachtgever zelf in het bestek.",
}

VLAGLABEL = {
    "persoonsgegevens": "persoonsgegevens",
    "hooggerubriceerd": "bijzondere of hooggerubriceerde gegevens",
    "leverancier_beheert_dienst": "leverancier beheert de dienst",
    "cloud": "cloud",
    "ai": "AI in de dienst",
}


def laad_bibliotheek() -> list[dict]:
    with BIBLIOTHEEK.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)["requirements"]


def bron(req: dict) -> dict:
    return {
        "id": req["source"],
        "label": req["source_label"],
        "url": "resources/svb/README.md",
    }


def maak_uitkomst(case: dict, requirements: list[dict]) -> dict:
    niveau = case["niveau"]
    scope = case["scope"]

    eisen: list[dict] = []
    weggelaten: list[dict] = []
    controleren: list[dict] = []
    actielijst: list[dict] = []

    for req in requirements:
        basis = {
            "id": req["id"],
            "titel": req["title"],
            "tekst": req["text"],
            "dimensie": req["dimension"],
            "status": req["normative_status"],
            "doelgroep": "opdrachtgever" if req["id"] in HUISWERK else "leverancier",
            "bron": bron(req),
        }

        if niveau not in req["levels"]:
            eerste = next(n for n in NIVEAU_VOLGORDE if n in req["levels"])
            weggelaten.append({
                "id": req["id"],
                "titel": req["title"],
                "dimensie": req["dimension"],
                "soort": "niveau",
                "reden": f"Geldt pas vanaf {eerste}; dit profiel komt uit op {niveau}.",
            })
            continue

        voorwaarde = SCOPEVOORWAARDEN.get(req["id"])
        wettelijk = req["normative_status"] == "wettelijk"

        if voorwaarde and not wettelijk:
            vlag, verwacht, reden = voorwaarde
            waarde = scope.get(vlag)
            if waarde is None:
                controleren.append({
                    "id": req["id"],
                    "titel": req["title"],
                    "dimensie": req["dimension"],
                    "tekst": req["text"],
                    "bron": bron(req),
                    "reden": f"Blijft staan omdat niet bekend is of dit speelt: {VLAGLABEL[vlag]}.",
                })
                continue
            if waarde != verwacht:
                weggelaten.append({
                    "id": req["id"],
                    "titel": req["title"],
                    "soort": "scope",
                    "reden": reden,
                })
                continue

        if req["id"] in HUISWERK:
            actielijst.append({
                "id": req["id"],
                "titel": req["title"],
                "dimensie": req["dimension"],
                "tekst": req["text"],
                "bron": bron(req),
                "reden": HUISWERK[req["id"]],
            })
            continue

        spoor = [f"hoort bij {niveau}"]
        if voorwaarde:
            vlag = voorwaarde[0]
            spoor.append(f"{VLAGLABEL[vlag]} = ja")
        if wettelijk:
            spoor.append("wettelijke eis: valt niet weg door scope")
        basis["spoor"] = spoor
        eisen.append(basis)

    return {
        "profiel": case["profiel"],
        "niveau": {
            "seal": niveau,
            "herkomst": "indicatief",
            "redenering": case["niveau_redenering"],
        },
        "aanschaf": case["aanschaf"],
        "scope": scope,
        "antwoorden": case["antwoorden"],
        "eisen": eisen,
        "weggelaten": weggelaten,
        "controleren": controleren,
        "actielijst": actielijst,
        "tellers": {
            "eisen": len(eisen),
            "weggelaten": len(weggelaten),
            "controleren": len(controleren),
            "actielijst": len(actielijst),
            "bibliotheek": len(requirements),
        },
        "voorstellen": case["voorstellen"],
        "meta": {
            "voorbeeld": True,
            "bibliotheek": "svb-maatregelen.yaml",
            "gegenereerd_op": "2026-12-09T12:00:00+01:00",
            "waarschuwing": (
                "Voorbeelddata, nog niet berekend door de motor. Eis-ID's, titels, teksten en "
                "bronlabels komen echt uit data/svb-maatregelen.yaml. De scopevoorwaarden en de "
                "doelgroep per eis zijn plaatshouders in voorbeeld/maak-voorbeelden.py; de echte "
                "regels komen later, met tests."
            ),
        },
    }


CASES = {
    "uitkomst-klein.json": {
        "aanschaf": {
            "omschrijving": "Een roosterpakket voor 200 medewerkers",
            "organisatie": "Gemeente Purmerend",
            "kort": "Roosterpakket",
        },
        "niveau": "SEAL-3",
        "niveau_redenering": (
            "Indicatief op basis van de classificatietoets: persoonsgegevens, geen bijzondere "
            "gegevens, geen kritiek proces."
        ),
        "antwoorden": {
            "gevolg_72u": "merkbaar",
            "noodoplossing": "deels",
            "gemma": "ondersteunend",
            "V5": "ja",
            "V3": "nee",
        },
        "profiel": {
            "proceskritikaliteit": "beoordeling-nodig",
            "B": 3,
            "I": 3,
            "V": "vertrouwelijk",
            "redenen": [
                "kern of ondersteunend: oordeel van de proceseigenaar nodig",
                "persoonsgegevens worden in beginsel minimaal als vertrouwelijk behandeld",
            ],
        },
        "scope": {
            "persoonsgegevens": True,
            "hooggerubriceerd": False,
            "leverancier_beheert_dienst": True,
            "cloud": True,
            "ai": False,
        },
        "voorstellen": [
            {
                "soort": "profielvoorstel",
                "tekst": (
                    "Op basis van je omschrijving lijkt dit een standaard SaaS-pakket zonder "
                    "koppeling aan de basisregistraties. Klopt dat?"
                ),
                "status": "voorbeeld",
            }
        ],
    },
    "uitkomst-gevoelig.json": {
        "aanschaf": {
            "omschrijving": "Vervanging van de forensische applicatie",
            "organisatie": "GGD",
            "kort": "Forensische applicatie",
        },
        "niveau": "SEAL-4",
        "niveau_redenering": (
            "Indicatief op basis van de classificatietoets: bijzondere persoonsgegevens en een "
            "kritiek proces zonder noodoplossing."
        ),
        "antwoorden": {
            "gevolg_72u": "ernstig",
            "noodoplossing": "nee",
            "gemma": "uitvoerend-primair",
            "V5": "ja",
            "V3": "ja",
        },
        "profiel": {
            "proceskritikaliteit": "kritiek",
            "B": 4,
            "I": 4,
            "V": "geheim",
            "redenen": [
                "gevolg bij 72 uur uitval ernstig en geen noodoplossing",
                "openbaarmaking kan onomkeerbare schade veroorzaken",
            ],
        },
        "scope": {
            "persoonsgegevens": True,
            "hooggerubriceerd": True,
            "leverancier_beheert_dienst": False,
            "cloud": False,
            "ai": None,
        },
        "voorstellen": [
            {
                "soort": "profielvoorstel",
                "tekst": (
                    "Op basis van je omschrijving lijkt dit een dienst met bijzondere "
                    "persoonsgegevens in een forensisch proces. Klopt dat?"
                ),
                "status": "voorbeeld",
            }
        ],
    },
}


def main() -> None:
    requirements = laad_bibliotheek()
    for bestandsnaam, case in CASES.items():
        uitkomst = maak_uitkomst(case, requirements)
        pad = HIER / bestandsnaam
        pad.write_text(
            json.dumps(uitkomst, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(bestandsnaam, uitkomst["tellers"])


if __name__ == "__main__":
    main()
