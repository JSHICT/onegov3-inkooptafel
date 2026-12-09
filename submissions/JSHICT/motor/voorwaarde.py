"""Een voorwaarde uitrekenen: blokken met EN ertussen en OF erbinnen.

Vorm in YAML:

    applies_when:
      - een_van: {cloud: ja}
      - een_van: {gevoelige_gegevens: ja, kritiek_proces: ja}

Lees: "cloud is ja, EN (gevoelige_gegevens is ja OF kritiek_proces is ja)".

Een antwoord is ja (True), nee (False) of weet ik niet (None). De uitkomst heeft dus ook
drie standen: klopt (True), klopt niet (False) of nog niet te zeggen (None).
"""

from __future__ import annotations

from typing import Any

WAARDEN = {"ja": True, "nee": False, "onbekend": None}


def als_tekst(waarde: Any) -> str:
    if waarde is True:
        return "ja"
    if waarde is False:
        return "nee"
    if waarde is None:
        return "onbekend"
    return str(waarde)


def _gewenst(waarde: Any) -> list:
    return waarde if isinstance(waarde, list) else [waarde]


def blok(een_van: dict, feiten: dict, onbekend_is_waarde: bool = False) -> tuple[bool | None, list[str]]:
    """Reken een blok uit. Geeft (uitkomst, open vlaggen).

    onbekend_is_waarde: True bij toon_als, waar 'onbekend' een gewone waarde is
    ("toon deze vraag ook als het vorige antwoord 'weet ik niet' was").
    """
    open_vlaggen = []
    for vlag, wens in een_van.items():
        feit = feiten.get(vlag)
        gewenst = [als_tekst(w) if isinstance(w, bool) else w for w in _gewenst(wens)]
        if feit is None and not onbekend_is_waarde:
            open_vlaggen.append(vlag)
            continue
        feit_tekst = feit if isinstance(feit, int) and not isinstance(feit, bool) else als_tekst(feit)
        if feit_tekst in gewenst:
            return True, []
    if open_vlaggen:
        return None, open_vlaggen
    return False, []


def voorwaarde(blokken: list[dict] | None, feiten: dict, onbekend_is_waarde: bool = False):
    """Reken een hele voorwaarde uit.

    Geeft (uitkomst, index van het eerste blok dat niet klopt of None, open vlaggen, spoor).
    """
    if not blokken:
        return True, None, [], []
    uitkomsten, open_vlaggen, spoor = [], [], []
    for i, b in enumerate(blokken):
        u, o = blok(b["een_van"], feiten, onbekend_is_waarde)
        uitkomsten.append(u)
        open_vlaggen += o
        delen = " of ".join(f"{v} = {'/'.join(map(str, _gewenst(w)))}" for v, w in b["een_van"].items())
        feit = ", ".join(f"{v} is {als_tekst(feiten.get(v))}" for v in b["een_van"])
        spoor.append(f"voorwaarde {delen}: {feit} -> {als_tekst(u).replace('onbekend', 'nog niet bekend')}")
    if False in uitkomsten:
        return False, uitkomsten.index(False), [], spoor
    if None in uitkomsten:
        return None, None, sorted(set(open_vlaggen)), spoor
    return True, None, [], spoor
