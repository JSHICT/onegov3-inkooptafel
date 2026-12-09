"""Stap 1: de classificatietoets. Gebruikt toets.py van de starter zoals hij is.

De antwoorden komen plat binnen, zoals in het contract met het scherm:
    {"gevolg_72u": "ernstig", "noodoplossing": "nee", "B1": "week", "I1": 4, "V5": "ja"}
Hier worden ze in de vorm van data/schemas/assessment.schema.json gezet.
"""

from __future__ import annotations

import re

from inkooptafel import catalog, toets

from . import regels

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
        velden = sorted({f.split(":")[0].rsplit("/", 1)[-1] for f in fouten})
        raise InvoerFout("deze antwoorden op de classificatietoets hebben een waarde die niet is "
                         f"toegestaan: {', '.join(velden)}")
    return doc


def profiel(antwoorden: dict, object_naam: str = "aankoop") -> dict:
    try:
        p = toets.profile(naar_assessment(antwoorden, object_naam))
    except InvoerFout:
        raise
    except ValueError as fout:  # toets.py meldt in het Engels welke keuze niet bestaat
        vraag = str(fout).split(":")[0]
        raise InvoerFout(f"het antwoord op toetsvraag {vraag} is geen toegestane keuze") from fout
    technisch = [f"proceskritikaliteit {p['proceskritikaliteit']}: {p['proceskritikaliteit_reden']}"]
    if p["B"] is not None:
        technisch.append(f"B {p['B']}: bepaald door {', '.join(p['B_bepaald_door'])}")
    if p["I"] is not None:
        technisch.append(f"I {p['I']}: bepaald door {', '.join(p['I_bepaald_door'])}")
    technisch.append(f"V {p['V']}: bepaald door {', '.join(p['V_bepaald_door'])}")
    return {
        "proceskritikaliteit": p["proceskritikaliteit"],
        "B": p["B"],
        "I": p["I"],
        "V": p["V"],
        "redenen": leesbare_redenen(p, antwoorden or {}),
        "redenen_technisch": technisch,
        "leveranciersafhankelijk": p["leveranciersafhankelijk"],
    }


def _vragen(codes: list[str]) -> str:
    """['V5'] -> 'vraag V5'; ['B1', 'B3', 'B4'] -> 'de vragen B1, B3 en B4'."""
    if len(codes) == 1:
        return f"vraag {codes[0]}"
    return "de vragen " + ", ".join(codes[:-1]) + f" en {codes[-1]}"


def _kritikaliteit_geval(waarde: str, reden: str) -> str:
    """Welke zin uit begrippen.yaml past bij de reden die toets.py van de starter geeft."""
    if reden == "oordeel proceseigenaar":
        return f"oordeel_{waarde}"
    if reden.startswith("formeel"):
        return "formeel"
    if reden.startswith("gevolg bij 72 uur"):
        return "gevolg"
    if reden.startswith("gevolg of noodoplossing onbekend"):
        return "onbekend"
    if reden.startswith("kern of ondersteunend"):
        return "beoordeling_nodig"
    return ""


def leesbare_redenen(p: dict, antwoorden: dict) -> list[str]:
    """De toetsuitkomst in zinnen voor een inkoper. De zinnen staan in regels/begrippen.yaml."""
    z = regels.begrippen()["toetsredenen"]
    schoon = lambda s: " ".join(s.split())  # noqa: E731
    uit = []
    geval = _kritikaliteit_geval(p["proceskritikaliteit"], p["proceskritikaliteit_reden"])
    zin = z["proceskritikaliteit"].get(geval)
    if not zin:
        raise regels.RegelFout(f"begrippen.yaml: geen toetsreden voor proceskritikaliteit '{geval or p['proceskritikaliteit_reden']}'")
    gevolg = str(antwoorden.get("gevolg_72u", "")).replace("-", " ")
    uit.append(schoon(zin.format(gevolg=gevolg)))
    if p["B"] is not None:
        uit.append(schoon(z["beschikbaarheid"].format(score=p["B"], vragen=_vragen(p["B_bepaald_door"]))))
    if p["I"] is not None:
        uit.append(schoon(z["integriteit"].format(score=p["I"], vragen=_vragen(p["I_bepaald_door"]))))
    codes = [c for c in p["V_bepaald_door"] if re.fullmatch(r"V[0-9]+", c)]
    geval_v = p["V"] if codes else "onvolledig"
    uit.append(schoon(z["vertrouwelijkheid"][geval_v].format(vragen=_vragen(codes) if codes else "")))
    return uit


def kritiek_proces(proceskritikaliteit: str) -> bool | None:
    """Van de toetsuitkomst naar de vlag kritiek_proces."""
    if proceskritikaliteit == "kritiek":
        return True
    if proceskritikaliteit in {"kern", "ondersteunend"}:
        return False
    return None  # onbekend of beoordeling-nodig: weet ik niet
