"""Stap 1: de classificatietoets. Gebruikt toets.py van de starter zoals hij is.

De antwoorden komen plat binnen, zoals in het contract met het scherm:
    {"gevolg_72u": "ernstig", "noodoplossing": "nee", "B1": "week", "I1": 4, "V5": "ja"}
Hier worden ze in de vorm van data/schemas/assessment.schema.json gezet.
"""

from __future__ import annotations

import re

from inkooptafel import catalog, toets

KRITIEK_SLEUTELS = {"formeel_kritiek", "gevolg_72u", "noodoplossing", "oordeel"}
GROEPEN = (("B", "beschikbaarheid"), ("I", "integriteit"), ("V", "vertrouwelijkheid"))


class InvoerFout(ValueError):
    """De invoer van een aankoop klopt niet."""


def naar_assessment(antwoorden: dict, object_naam: str) -> dict:
    a: dict = {"object": object_naam, "level": "proces"}
    for sleutel, waarde in (antwoorden or {}).items():
        if sleutel in KRITIEK_SLEUTELS:
            a.setdefault("proceskritikaliteit", {})[sleutel] = waarde
            continue
        if sleutel == "leveranciersafhankelijk":
            a[sleutel] = waarde
            continue
        for letter, groep in GROEPEN:
            if re.fullmatch(fr"{letter}[0-9]+", sleutel):
                a.setdefault(groep, {})[sleutel] = waarde
                break
        else:
            raise InvoerFout(f"onbekend antwoord '{sleutel}' (geen vraag uit de classificatietoets)")
    doc = {"assessment": a}
    fouten = catalog.validate("assessment", doc)
    if fouten:
        raise InvoerFout("antwoorden passen niet bij de toets:\n  " + "\n  ".join(fouten))
    return doc


def profiel(antwoorden: dict, object_naam: str = "aankoop") -> dict:
    p = toets.profile(naar_assessment(antwoorden, object_naam))
    redenen = [f"proceskritikaliteit {p['proceskritikaliteit']}: {p['proceskritikaliteit_reden']}"]
    if p["B"] is not None:
        redenen.append(f"B {p['B']}: bepaald door {', '.join(p['B_bepaald_door'])}")
    if p["I"] is not None:
        redenen.append(f"I {p['I']}: bepaald door {', '.join(p['I_bepaald_door'])}")
    redenen.append(f"V {p['V']}: bepaald door {', '.join(p['V_bepaald_door'])}")
    return {
        "proceskritikaliteit": p["proceskritikaliteit"],
        "B": p["B"],
        "I": p["I"],
        "V": p["V"],
        "redenen": redenen,
        "leveranciersafhankelijk": p["leveranciersafhankelijk"],
    }


def kritiek_proces(proceskritikaliteit: str) -> bool | None:
    """Van de toetsuitkomst naar de vlag kritiek_proces."""
    if proceskritikaliteit == "kritiek":
        return True
    if proceskritikaliteit in {"kern", "ondersteunend"}:
        return False
    return None  # onbekend of beoordeling-nodig: weet ik niet
