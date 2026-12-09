"""De controle op een voorstel van het model. Gewone code, geen AI.

Per voorstel:
  - de vraag bestaat (een id uit de lijst die het model kreeg);
  - de waarde mag bij die vraag ("ja" of "nee");
  - het citaat staat letterlijk in de omschrijving (witruimte telt niet mee);
  - de vraag is nog niet beantwoord, verschijnt bij deze antwoorden, en heeft nog geen voorstel.
Een voorstel dat ergens niet aan voldoet, wordt weggegooid, met de reden erbij.

Afgekeurd (het hele antwoord weg) als het antwoord geen JSON in de afgesproken vorm is.
"""

from __future__ import annotations

import json
import re


class Afgekeurd(Exception):
    pass


MAX_REDEN_WOORDEN = 40
MIN_CITAAT_TEKENS = 2   # "AI" is een geldig citaat; één teken niet


def normaliseer(tekst: str) -> str:
    """Alle witruimte (spaties, enters, tabs, harde spaties) wordt één spatie."""
    return re.sub(r"\s+", " ", tekst or "").strip()


OPEN_VRAAG = re.compile(r"\[[^\[\]]*\]")


def zonder_open_vragen(tekst: str) -> str:
    """De tekst zonder de open vragen tussen vierkante haken (zoals 'Uitschrijven' ze neerzet).

    '[welke gegevens van inwoners?]' is een vraag, geen feit: een voorstel mag daar niet op steunen.
    Op de plek van de vraag komt een teken dat in geen citaat past, zodat een citaat er ook niet
    overheen kan lopen."""
    return OPEN_VRAAG.sub(" ¦ ", tekst or "")


def lees(ruw: str) -> list:
    """De lijst 'voorstellen' uit het antwoord, of Afgekeurd."""
    tekst = (ruw or "").strip()
    if tekst.startswith("```"):
        tekst = re.sub(r"^```(?:json)?\s*|\s*```$", "", tekst)
    try:
        data = json.loads(tekst)
    except json.JSONDecodeError:
        raise Afgekeurd("het antwoord was geen JSON") from None
    if not isinstance(data, dict) or not isinstance(data.get("voorstellen"), list):
        raise Afgekeurd("het antwoord had geen lijst 'voorstellen'")
    return data["voorstellen"]


def keur(voorstel, omschrijving: str, vragen: dict, overslaan: dict[str, str],
         al_gezien: set[str]) -> tuple[dict | None, str | None]:
    """(nette voorstel, None) of (None, reden waarom het weg moet)."""
    if not isinstance(voorstel, dict):
        return None, "geen object"
    vraag = voorstel.get("vraag")
    waarde = voorstel.get("waarde")
    reden = voorstel.get("reden")
    citaat = voorstel.get("citaat")
    if not isinstance(vraag, str) or vraag not in vragen:
        return None, f"onbekende vraag {vraag!r}"
    if vraag in overslaan:
        return None, overslaan[vraag]
    if vraag in al_gezien:
        return None, "tweede voorstel voor dezelfde vraag"
    if not isinstance(waarde, str) or waarde.strip().lower() not in vragen[vraag]["waarden"]:
        return None, f"waarde {waarde!r} mag niet bij deze vraag"
    if not isinstance(citaat, str) or len(normaliseer(citaat)) < MIN_CITAAT_TEKENS:
        return None, "geen citaat"
    if normaliseer(citaat) not in normaliseer(omschrijving):
        return None, "het citaat staat niet letterlijk in de omschrijving"
    if normaliseer(citaat) not in normaliseer(zonder_open_vragen(omschrijving)):
        return None, "het citaat staat alleen in een open vraag tussen haken, en dat is geen feit"
    if not isinstance(reden, str) or not reden.strip():
        return None, "geen reden"
    if len(reden.split()) > MAX_REDEN_WOORDEN:
        return None, f"de reden is langer dan {MAX_REDEN_WOORDEN} woorden"
    return {"vraag": vraag, "waarde": waarde.strip().lower(), "reden": normaliseer(reden),
            "citaat": normaliseer(citaat)}, None


def controleer(ruw: str, omschrijving: str, vragen: list[dict],
               overslaan: dict[str, str] | None = None) -> tuple[list[dict], list[dict]]:
    """Geeft (goedgekeurde voorstellen, weggegooide met reden). Afgekeurd bij een kapot antwoord.

    overslaan: vraag-id -> reden (al beantwoord, of de vraag verschijnt niet).
    """
    lijst = lees(ruw)
    per_id = {v["id"]: v for v in vragen}
    overslaan = overslaan or {}
    goed, weg, gezien = [], [], set()
    for voorstel in lijst:
        net, reden = keur(voorstel, omschrijving, per_id, overslaan, gezien)
        if net is None:
            vraag = voorstel.get("vraag") if isinstance(voorstel, dict) else None
            weg.append({"vraag": vraag if isinstance(vraag, str) else None, "reden": reden})
        else:
            gezien.add(net["vraag"])
            goed.append(net)
    return goed, weg
