"""Controle na de aanroep. Gewone code, geen AI. Faalt er iets, dan gaat het antwoord weg."""

from __future__ import annotations

import json
import re

# Alles wat op een eis-ID lijkt: SVB-A-DS-01, SVB-B-OS-21, JSHICT-AVG-28.
ID_PATROON = re.compile(r"\b(?:SVB-[A-Z]-[A-Z]{2}-\d{1,3}|JSHICT-[A-Z0-9]+-\d{1,3})\b")
CODEBLOK = re.compile(r"^```(?:json)?\s*\n(.*)\n```\s*$", re.S)

# Getallen die geen aantal zijn en dus niet getoetst worden: in eis-ID's en in SEAL-n / SOV-n.
GEEN_AANTAL = re.compile(ID_PATROON.pattern + r"|\b(?:SEAL|SOV)-\d\b")
WOORD = re.compile(r"[\w]+\.?")
# Uitgeschreven aantallen tellen alleen vlak voor "eis" of "eisen" ("vier eisen"); "de vier lijsten"
# is geen aantal eisen. "een" doet niet mee: dat is meestal het lidwoord.
TELWOORDEN = {w: n for n, w in enumerate(
    "nul een twee drie vier vijf zes zeven acht negen tien elf twaalf dertien veertien vijftien "
    "zestien zeventien achttien negentien twintig".split()) if w != "een"}
TELWOORD = re.compile(r"\b(" + "|".join(TELWOORDEN) + r")\s+(?:eis|eisen)\b", re.I)


# "Geen" of "niets" bij een lijst is ook een aantal: 0. Gezien in een echte aanroep (9 december,
# ronde 3): "Er is niets weggelaten: 41 eisen vielen af door het niveau ...", terwijl er 52 waren
# weggelaten. Deze patronen vangen de gewone zinsvormen; ze lezen geen vrije taal.
_LIJST = {
    "weggelaten": r"weggelaten",
    "controleren": r"(?:de\s+)?(?:lijst\s+)?['\"‘“]?controleren['\"’”]?(?:-lijst)?",
    "actielijst": r"(?:de\s+)?actielijst",
    "bestek": r"(?:het\s+)?bestek",
}
_NUL_BIJ_LIJST = {
    "weggelaten": [r"\bniets\s+(?:is\s+|zijn\s+)?weggelaten\b",
                   r"\bgeen\s+(?:enkele\s+)?eisen?\s+(?:is\s+|zijn\s+)?weggelaten\b",
                   r"\bweggelaten\s+(?:is|zijn|wordt|worden)\s+(?:niets|geen\s+eisen?)\b"],
}
for _naam in ("controleren", "actielijst", "bestek"):
    _l = _LIJST[_naam]
    _NUL_BIJ_LIJST[_naam] = [
        rf"\bgeen\s+(?:enkele\s+)?eisen?\s+(?:staan\s+|staat\s+)?(?:op|in|bij)\s+{_l}\b",
        rf"\b(?:op|in|bij)\s+{_l}\s+(?:staan|staat|komen|komt|zijn|is)\s+(?:dus\s+)?(?:geen|niets)\b",
        rf"\b{_l}\s+(?:bevat|telt|heeft)\s+(?:dus\s+)?(?:geen|niets)\b",
    ]
NUL_BIJ_LIJST = {k: [re.compile(p, re.I) for p in v] for k, v in _NUL_BIJ_LIJST.items()}

# "Geen eisen zijn weggelaten door de scope" gaat over een deelteller, niet over het totaal. Gezien
# in ronde 4 (bij de BAG op SEAL-2 klopte die zin: 0 door de scope, 85 door het niveau).
_DEEL = ((re.compile(r"(?:door|vanwege|op grond van)\s+(?:de\s+)?scope", re.I), "weggelaten_door_scope"),
         (re.compile(r"(?:door|vanwege|op grond van)\s+(?:het\s+)?niveau", re.I), "weggelaten_door_niveau"))


def _welke_teller(lijst: str, tekst: str, m: re.Match) -> str:
    """Bij 'weggelaten': kijk of de zin 'door de scope' of 'door het niveau' zegt."""
    if lijst != "weggelaten":
        return lijst
    zin_na = re.split(r"[.;:!?]", tekst[m.end():], maxsplit=1)[0]
    zin_voor = re.split(r"[.;:!?]", tekst[:m.start()])[-1]
    for patroon, deel in _DEEL:
        if patroon.search(zin_na) or patroon.search(zin_voor):
            return deel
    return lijst


def controleer_geen(tekst: str, invoer: dict) -> None:
    """'Geen' of 'niets' bij een lijst mag alleen als die teller 0 is. Bij 'weggelaten' telt de
    deelteller als de zin 'door de scope' of 'door het niveau' zegt."""
    tellers = invoer.get("tellers") or {}
    for lijst, patronen in NUL_BIJ_LIJST.items():
        for p in patronen:
            for m in p.finditer(tekst):
                teller = _welke_teller(lijst, tekst, m)
                waarde = tellers.get(teller)
                if isinstance(waarde, int) and waarde > 0:
                    naam = lijst if teller == lijst else teller.replace("_", " ")
                    raise Afgekeurd(f"de uitleg zegt '{m.group(0)}', maar er staan {waarde} eisen bij {naam}")


def _woord(w: str) -> str:
    w = w.lower().strip(".,;:()'\"")
    return "artikel" if w == "art" else w


def _getal_contexten(tekst: str) -> set[tuple]:
    """Elk getal in de invoertekst met zijn buurwoorden, zoals ('artikel', '28') of ('2', 'type')."""
    woorden = [_woord(w) for w in WOORD.findall(tekst)]
    uit = set()
    for i, w in enumerate(woorden):
        if w.isdigit():
            if i > 0:
                uit.add((woorden[i - 1], w))
            if i + 1 < len(woorden):
                uit.add((w, woorden[i + 1]))
    return uit


def _strings(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in _strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in _strings(v)]
    return []


def controleer_getallen(tekst: str, invoer: dict) -> None:
    """Elk aantal in de tekst moet een teller uit de invoer zijn. Gooit Afgekeurd bij het eerste
    getal dat er niet uit komt.

    Toegestaan: een waarde uit invoer["tellers"]; een getal in een eis-ID of in SEAL-n; en een getal
    dat met hetzelfde buurwoord ook in de invoer staat (zoals "artikel 28" of "SOC 2" uit een
    eistitel). Een som mag alleen als die zelf als teller in de invoer staat.
    """
    tellers = {v for v in (invoer.get("tellers") or {}).values() if isinstance(v, int)}
    bron = "\n".join(s for k in ("niveau", "eisen") for s in _strings(invoer.get(k)))
    context = _getal_contexten(GEEN_AANTAL.sub(" ", bron))
    schoon = GEEN_AANTAL.sub(" ", tekst)
    woorden = [_woord(w) for w in WOORD.findall(schoon)]
    for i, w in enumerate(woorden):
        if not w.isdigit() or int(w) in tellers:
            continue
        voor = woorden[i - 1] if i > 0 else None
        na = woorden[i + 1] if i + 1 < len(woorden) else None
        if (voor, w) in context or (w, na) in context:
            continue
        raise Afgekeurd(f"de uitleg noemt {w}, maar dat getal komt niet uit de regels")
    for m in TELWOORD.finditer(schoon):
        n = TELWOORDEN[m.group(1).lower()]
        if n not in tellers:
            raise Afgekeurd(f"de uitleg noemt {m.group(1).lower()} ({n}), maar dat getal komt niet uit de regels")


class Afgekeurd(Exception):
    """Het antwoord van het model kwam niet door de controle. De tekst zegt waarom."""


def _woorden(tekst: str) -> int:
    return len(tekst.split())


def controleer(ruw: str, toegestaan: set[str], max_woorden: int = 150, invoer: dict | None = None) -> dict:
    """Ontleed en controleer het antwoord. Geeft {samenvatting, alineas} of gooit Afgekeurd.

    Met invoer erbij worden ook de getallen getoetst (controleer_getallen)."""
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
    if invoer is not None:
        controleer_getallen(alle_tekst, invoer)
        controleer_geen(alle_tekst, invoer)

    return {"samenvatting": samenvatting.strip(), "alineas": schoon}
