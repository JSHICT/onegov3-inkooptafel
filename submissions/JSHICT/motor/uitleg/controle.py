"""Controle na de aanroep. Gewone code, geen AI. Faalt er iets, dan gaat het antwoord weg."""

from __future__ import annotations

import json
import re

# Alles wat op een eis-ID lijkt: SVB-A-DS-01, SVB-B-OS-21, JSHICT-AVG-28.
ID_PATROON = re.compile(r"\b(?:SVB-[A-Z]-[A-Z]{2}-\d{1,3}|JSHICT-[A-Z0-9]+-\d{1,3})\b")
CODEBLOK = re.compile(r"^```(?:json)?\s*\n(.*)\n```\s*$", re.S)


class Afgekeurd(Exception):
    """Het antwoord van het model kwam niet door de controle. De tekst zegt waarom."""


def _woorden(tekst: str) -> int:
    return len(tekst.split())


def controleer(ruw: str, toegestaan: set[str], max_woorden: int = 150) -> dict:
    """Ontleed en controleer het antwoord. Geeft {samenvatting, alineas} of gooit Afgekeurd."""
    if not isinstance(ruw, str) or not ruw.strip():
        raise Afgekeurd("het model gaf een leeg antwoord")
    tekst = ruw.strip()
    blok = CODEBLOK.match(tekst)          # alleen een codeblok om het héle antwoord heen mag weg
    if blok:
        tekst = blok.group(1).strip()
    try:
        data = json.loads(tekst)
    except json.JSONDecodeError:
        raise Afgekeurd("het antwoord is geen geldige JSON") from None

    if not isinstance(data, dict):
        raise Afgekeurd("het antwoord is geen JSON-object")
    extra = set(data) - {"samenvatting", "alineas"}
    if extra:
        raise Afgekeurd(f"het antwoord heeft velden die niet zijn gevraagd: {', '.join(sorted(extra))}")
    samenvatting = data.get("samenvatting")
    alineas = data.get("alineas")
    if not isinstance(samenvatting, str) or not samenvatting.strip():
        raise Afgekeurd("de samenvatting ontbreekt")
    if _woorden(samenvatting) > max_woorden:
        raise Afgekeurd(f"de samenvatting is te lang ({_woorden(samenvatting)} woorden, ten hoogste {max_woorden})")
    if not isinstance(alineas, list) or not alineas:
        raise Afgekeurd("er zijn geen alineas")

    schoon = []
    for n, alinea in enumerate(alineas, 1):
        if not isinstance(alinea, dict) or set(alinea) != {"tekst", "eis_ids"}:
            raise Afgekeurd(f"alinea {n} heeft niet precies de velden tekst en eis_ids")
        t, ids = alinea["tekst"], alinea["eis_ids"]
        if not isinstance(t, str) or not t.strip():
            raise Afgekeurd(f"alinea {n} heeft geen tekst")
        if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
            raise Afgekeurd(f"alinea {n} noemt geen eis-ID")
        onbekend = [i for i in ids if i not in toegestaan]
        if onbekend:
            raise Afgekeurd(f"alinea {n} noemt eis-ID's die niet in de uitkomst staan: {', '.join(onbekend)}")
        schoon.append({"tekst": t.strip(), "eis_ids": list(dict.fromkeys(ids))})

    alle_tekst = samenvatting + "\n" + "\n".join(a["tekst"] for a in schoon)
    verzonnen = sorted(set(ID_PATROON.findall(alle_tekst)) - toegestaan)
    if verzonnen:
        raise Afgekeurd(f"de tekst noemt eis-ID's die niet in de uitkomst staan: {', '.join(verzonnen)}")

    return {"samenvatting": samenvatting.strip(), "alineas": schoon}
