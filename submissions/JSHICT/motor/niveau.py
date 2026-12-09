"""Stap 2: een indicatief SEAL-niveau uit regels/niveau.yaml, of een eigen keuze met reden.

De uitleg komt er twee keer uit, net als het spoor in selectie.py:
  redenering            een zin voor de inkoper, gemaakt met 'zin' uit niveau.yaml en
                        'kort' uit vlaggen.yaml. Geen veldnamen, geen pijlen, geen repo-paden.
  redenering_technisch  dezelfde stap kort en technisch, voor de jury en de tests.
"""

from __future__ import annotations

from . import regels
from .stap1 import InvoerFout
from .voorwaarde import voorwaarde

SEALS = ["SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]


def _zin(regel: dict) -> str:
    return " ".join((regel.get("zin") or regel["naam"]).split())


def _kort(vlaggen_namen: list[str]) -> str:
    """De open vragen als gewone woorden: 'het proces kritiek is en er AI in de dienst zit'.

    Ook B_score krijgt woorden (regels.in_woorden); een technische naam komt nooit in de zin.
    """
    kort = [regels.in_woorden(v) for v in vlaggen_namen]
    if len(kort) <= 1:
        return kort[0] if kort else "iets over de dienst"
    return ", ".join(kort[:-1]) + " en " + kort[-1]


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
        seal = doc["koppeling"][gekozen]
        redenering = (
            f"Uw aankoop komt uit op SVB-profiel {gekozen} en daarmee indicatief op {seal}. "
            f"Dat komt doordat nog niet bekend is of {_kort(open_vlaggen)}. Is het antwoord ja, "
            f"dan geldt profiel {gekozen}; zolang het open staat houdt de tool het zwaardere "
            "niveau aan. Zoekt u het uit en is het antwoord nee, dan kan het niveau lager "
            "uitkomen."
        )
        technisch = (f"profiel {gekozen} -> {seal}; onbekend: {', '.join(open_vlaggen)}; "
                     f"regel '{r['naam']}' kan kloppen; bij_onbekend uit niveau.yaml")
    else:
        seal = doc["koppeling"][gekozen]
        redenering = (f"Uw aankoop komt uit op SVB-profiel {gekozen} en daarmee indicatief op "
                      f"{seal}, omdat {_zin(regel)}.")
        technisch = f"profiel {gekozen} -> {seal}; regel '{regel['naam']}'"
    indicatief = doc["koppeling"][gekozen]
    uit = {
        "seal": indicatief,
        "herkomst": herkomst,
        "redenering": redenering,
        "redenering_technisch": technisch,
        "profiel_svb": gekozen,
        "indicatief": indicatief,
        "regel": regel["naam"],
        "citaat": " ".join(regel["citaat"].split()),
        "bron_koppeling": " ".join(doc["koppeling"]["bron"].split()),
        # Alleen bij een eigen niveau LAGER dan de toets: de tekst uit niveau.yaml
        # (afwijken.waarschuwing_lager). Anders null. Hoger kiezen mag zonder waarschuwing.
        "waarschuwing": None,
    }
    if keuze:
        if keuze not in doc["afwijken"]["toegestaan"]:
            raise InvoerFout(f"niveau_keuze moet een van {doc['afwijken']['toegestaan']} zijn")
        if not (reden or "").strip():
            raise InvoerFout(f"u kiest {keuze} in plaats van het indicatieve niveau {indicatief}, maar geeft geen reden "
                             "(niveau_reden). Afwijken mag alleen met een reden die later na te lezen "
                             "is, bijvoorbeeld een besluit van het bestuur")
        verschil = SEALS.index(keuze) - SEALS.index(indicatief)
        vergelijk = ("hetzelfde niveau als" if verschil == 0 else
                     ("hoger dan" if verschil > 0 else "lager dan"))
        uit.update(
            seal=keuze,
            herkomst="eigen keuze",
            redenering=(
                f"U kiest zelf {keuze}. Dat is {vergelijk} {indicatief}, waar de tool op "
                f"uitkomt: {redenering[0].lower() + redenering[1:]} "
                f"De reden die u opgaf: {reden.strip()}"
            ),
            redenering_technisch=f"eigen keuze {keuze} (indicatief {indicatief}); {technisch}",
        )
        if verschil < 0:
            uit["waarschuwing"] = " ".join(
                doc["afwijken"]["waarschuwing_lager"].format(gekozen=keuze, toets=indicatief).split())
    return uit
