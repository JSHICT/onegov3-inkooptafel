"""Een nepmodel voor voorstellen: vaste zoekwoorden, geen taalmodel, geen netwerk.

Aan met INKOOPTAFEL_NEPMODEL=1 (dezelfde schakelaar als bij de uitleg). Het geeft bij dezelfde tekst
altijd dezelfde voorstellen, met een echt citaat uit de omschrijving, zodat het scherm zonder kosten
gebouwd en getest kan worden. Elke reden begint met "[Nepmodel]".
"""

from __future__ import annotations

import json
import re

from .controle import zonder_open_vragen

NAAM = "nepmodel (geen taalmodel, vaste zoekwoorden)"

# Het voorbeeld uit de meting van 9 december (zie impact.py). Alleen zodat het scherm het blok kan tonen.
VOORBEELD_IMPACT = {"version": "nepmodel", "inferenceTime": {"total": 173, "unit": "ms"},
                    "energy": {"total": 2602, "unit": "Wms"}, "emissions": {"total": 58, "unit": "ugCO2e"}}
VOORBEELD_USAGE = {"prompt_tokens": 1500, "completion_tokens": 150}  # verzonnen, in de orde van een echte aanroep

# (vraag, waarde, patroon, reden). De eerste treffer per vraag telt.
REGELS = [
    ("leverancier_beheert_dienst", "nee", r"eigen beheer|zelf (?:installeren|beheren)",
     "U beheert de software zelf."),
    ("leverancier_beheert_dienst", "ja", r"\bSaaS\b|clouddienst|online dienst|\bhosting\b|cloudgebaseerde?",
     "De leverancier draait de dienst voor u."),
    ("cloud", "ja", r"\bSaaS\b|clouddienst|cloudgebaseerde?|\bcloud\b",
     "De dienst draait in de cloud."),
    ("persoonsgegevens", "nee", r"(?:zonder|geen) persoonsgegevens",
     "Volgens de omschrijving zitten er geen persoonsgegevens in."),
    ("persoonsgegevens", "ja", r"persoonsgegevens|patiënt\w*|cliënt\w*|inwoners?",
     "De omschrijving noemt gegevens over personen."),
    # Ontkenningen staan vóór de ja-regel van dezelfde vraag: 'geen AI' mag nooit 'AI: ja' worden.
    ("gevoelige_gegevens", "nee",
     r"(?:geen|zonder) (?:medische|bijzondere|gevoelige)[\w ]{0,40}?gegevens"
     r"|(?:medische|bijzondere|gevoelige)[\w ]{0,40}?gegevens (?:staan|zitten) er niet in",
     "Volgens de omschrijving zitten er geen medische of andere bijzondere gegevens in."),
    ("gevoelige_gegevens", "ja", r"medisch\w*|lijkschouw|letsel\w*|strafrecht\w*|gezondheid\w*",
     "Het gaat om medische of strafrechtelijke gegevens."),
    ("ai", "nee",
     r"(?:geen|zonder)\s+(?:\w+\s+){0,2}?(?:\bAI\b|kunstmatige intelligentie|taalmodel)"
     r"|\bniet\b[^.;!?]{0,30}?(?:\bAI\b|kunstmatige intelligentie|taalmodel)",
     "Volgens de omschrijving zit er geen AI in."),
    ("ai", "ja", r"\bAI\b|AI-\w+|kunstmatige intelligentie|taalmodel",
     "De omschrijving noemt AI."),
    ("ketenkoppeling", "nee", r"(?:niet|geen|zonder)\s+(?:\w+\s+)?(?:gekoppeld|koppel\w*)",
     "Volgens de omschrijving is de dienst niet gekoppeld aan andere systemen."),
    ("ketenkoppeling", "ja", r"koppel\w*|gekoppeld|basisregistrati\w*|ketenpartners?",
     "De omschrijving noemt koppelingen met andere systemen."),
]


def voorstellen(omschrijving: str, vragen: list[dict]) -> list[dict]:
    # Open vragen tussen haken ('[welke gegevens van inwoners?]') zijn geen feiten: niet doorzoeken.
    omschrijving = zonder_open_vragen(omschrijving)
    bekend = {v["id"] for v in vragen}
    uit, gedaan = [], set()
    for vraag, waarde, patroon, reden in REGELS:
        if vraag in gedaan or vraag not in bekend:
            continue
        m = re.search(patroon, omschrijving, re.I)
        if m:
            gedaan.add(vraag)
            uit.append({"vraag": vraag, "waarde": waarde, "reden": f"[Nepmodel] {reden}",
                        "citaat": m.group(0)})
    return uit


def antwoord(berichten: list[dict]) -> str:
    invoer = json.loads(berichten[-1]["content"])
    return json.dumps({"voorstellen": voorstellen(invoer["omschrijving"], invoer["vragen"])},
                      ensure_ascii=False)
