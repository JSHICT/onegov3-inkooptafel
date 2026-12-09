"""Stap 2: een indicatief SEAL-niveau uit regels/niveau.yaml, of een eigen keuze met reden."""

from __future__ import annotations

from . import regels
from .stap1 import InvoerFout
from .voorwaarde import voorwaarde

SEALS = ["SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]


def bepaal(feiten: dict, b_score: int | None, keuze: str | None = None, reden: str | None = None) -> dict:
    doc = regels.niveau()
    feiten = dict(feiten, B_score=b_score)
    gekozen, regel, twijfel = None, None, []
    for r in doc["profielregels"]:
        uitkomst, _, open_vlaggen, _ = voorwaarde(r["als"], feiten)
        if uitkomst is True:
            gekozen, regel = r["profiel"], r
            break
        if uitkomst is None:
            twijfel.append((r, open_vlaggen))
    herkomst = "indicatief"
    if twijfel and (gekozen is None or gekozen == "A"):
        r, open_vlaggen = twijfel[0]
        gekozen, regel = doc["bij_onbekend"], r
        herkomst = "indicatief, voorzichtig"
        redenering = (f"Profiel {gekozen} -> {doc['koppeling'][gekozen]}. Nog niet bekend: "
                      f"{', '.join(open_vlaggen)}. Regel '{r['naam']}' kan dan kloppen, dus de motor kiest "
                      f"voorzichtig profiel {gekozen}. Zoek het uit; daarna kan het niveau lager uitkomen.")
    else:
        redenering = f"Profiel {gekozen} -> {doc['koppeling'][gekozen]}, op grond van: {regel['naam']}."
    indicatief = doc["koppeling"][gekozen]
    uit = {
        "seal": indicatief,
        "herkomst": herkomst,
        "redenering": redenering,
        "profiel_svb": gekozen,
        "indicatief": indicatief,
        "regel": regel["naam"],
        "citaat": " ".join(regel["citaat"].split()),
        "bron_koppeling": " ".join(doc["koppeling"]["bron"].split()),
    }
    if keuze:
        if keuze not in doc["afwijken"]["toegestaan"]:
            raise InvoerFout(f"niveau_keuze moet een van {doc['afwijken']['toegestaan']} zijn")
        if not (reden or "").strip():
            raise InvoerFout(f"u kiest {keuze} in plaats van het indicatieve niveau {indicatief}, maar geeft geen reden "
                             "(niveau_reden). Afwijken mag alleen met een reden die later na te lezen "
                             "is, bijvoorbeeld een besluit van het bestuur")
        uit.update(seal=keuze, herkomst="eigen keuze",
                   redenering=f"Eigen keuze {keuze} (indicatief was {indicatief}). Reden: {reden.strip()}")
    return uit
