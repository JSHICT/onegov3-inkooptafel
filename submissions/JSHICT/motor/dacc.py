"""Een DACC-indicatie naast het niveau: kritikaliteit K x dataclassificatie D -> SEAL.

EIGEN VOORSTEL van team JSHICT, niet afgestemd met het DACC (zie regels/dacc.yaml). Informatief:
deze functie verandert niets aan het niveau of de selectie. Ze leest alleen het profiel van stap 1
en de vlag gevoelige_gegevens, en vergelijkt haar uitkomst met het niveau uit de SVB-profielen.
"""

from __future__ import annotations

import yaml

from . import REGELS_DIR

SEAL_VOLGORDE = ["SEAL-0", "SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4", "SEAL-5"]
JA_NEE = {"ja": True, "nee": False}


def regels() -> dict:
    """Elke keer vers gelezen (klein bestand), zodat een aanpassing meteen telt."""
    with open(REGELS_DIR / "dacc.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _zin(tekst: str) -> str:
    return " ".join(str(tekst).split())


def bepaal_k(proceskritikaliteit: str | None, b: int | None) -> tuple[str | None, str]:
    """(klasse of None, uitleg in gewone taal)."""
    nodig_b = False
    for r in regels()["k"]["regels"]:
        if proceskritikaliteit not in r["proceskritikaliteit"]:
            continue
        if "b_min" in r or "b_max" in r:
            if b is None:
                nodig_b = True
                continue
            if b < r.get("b_min", 1) or b > r.get("b_max", 5):
                continue
        b_tekst = f", beschikbaarheid {b}" if ("b_min" in r or "b_max" in r) else ""
        return r["klasse"], f"{r['klasse']}: {_zin(r['omschrijving'])} (toets: {proceskritikaliteit}{b_tekst})"
    if nodig_b:
        soort = {"kern": "kernproces", "ondersteunend": "ondersteunend proces"}.get(proceskritikaliteit, "proces")
        return None, (f"Niet te bepalen: voor een {soort} is ook de beschikbaarheid nodig (de B-vragen "
                      "van de toets), en die is niet ingevuld.")
    return None, (f"Niet te bepalen: de toets komt voor de proceskritikaliteit uit op "
                  f"'{proceskritikaliteit or 'onbekend'}'.")


def bepaal_d(v: str | None, gevoelig) -> tuple[str | None, str]:
    nodig_gevoelig = False
    for r in regels()["d"]["regels"]:
        if v not in r["v"]:
            continue
        if "gevoelige_gegevens" in r:
            if gevoelig is None:
                nodig_gevoelig = True
                continue
            if gevoelig is not JA_NEE[r["gevoelige_gegevens"]]:
                continue
        return r["klasse"], f"{r['klasse']}: {_zin(r['omschrijving'])} (toets: {v})"
    if nodig_gevoelig:
        return None, ("Niet te bepalen: de informatie is vertrouwelijk, maar het is nog niet bekend of "
                      "er bijzondere persoonsgegevens in zitten.")
    return None, f"Niet te bepalen: de toets komt voor de vertrouwelijkheid uit op '{v or 'onbekend'}'."


def indicatie(profiel: dict, feiten: dict, seal_regels: str) -> dict:
    """Het veld 'dacc' van de uitkomst. seal_regels: het niveau uit de SVB-profielen."""
    doc = regels()
    k, uitleg_k = bepaal_k(profiel.get("proceskritikaliteit"), profiel.get("B"))
    d, uitleg_d = bepaal_d(profiel.get("V"), feiten.get("gevoelige_gegevens"))
    seal = doc["matrix"][d][k] if k and d else None
    verschil = None
    if seal and seal != seal_regels:
        soort = "hoger" if SEAL_VOLGORDE.index(seal) > SEAL_VOLGORDE.index(seal_regels) else "lager"
        verschil = _zin(doc["zinnen"][soort].format(dacc=seal, regels=seal_regels))
    return {
        "k": k,
        "d": d,
        "seal": seal,
        "eigen_voorstel": True,
        "verschil": verschil,
        "uitleg_k": uitleg_k,
        "uitleg_d": uitleg_d,
        "status": _zin(doc["status"]),
    }
