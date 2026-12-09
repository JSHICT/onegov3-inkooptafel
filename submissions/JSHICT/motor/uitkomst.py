"""Alles aan elkaar: invoer -> uitkomst (de vorm staat in app/LEESMIJ.md, bij POST /api/uitkomst).

Invoer (een dict, of een YAML-bestand in cases/):
    naam, aanschaf            (vrij, voor de weergave)
    antwoorden                antwoorden op de classificatietoets, plat
    scope                     vlag -> true / false / null (null = weet ik niet)
    niveau_keuze, niveau_reden  eigen SEAL-keuze; de reden is dan verplicht
    ibd_proces                nummer uit regels/ibd-kritieke-processen.yaml, of 'geen'. Alleen
                              ter informatie: het niveau verandert er NIET door (motor/ibd.py)
"""

from __future__ import annotations

from datetime import datetime

from . import ibd, regels
from .dacc import indicatie as dacc_indicatie
from .naslag import naslag
from .niveau import bepaal
from .selectie import selecteer
from .stap1 import InvoerFout, profiel
from .vragen import effectieve_scope

TOEGESTAAN = {"naam", "aanschaf", "antwoorden", "scope", "niveau_keuze", "niveau_reden", "toelichting",
              "ibd_proces"}


def bereken(invoer: dict, nu: datetime | None = None) -> dict:
    vreemd = set(invoer) - TOEGESTAAN
    if vreemd:
        raise InvoerFout(f"onbekende velden in de invoer: {sorted(vreemd)}")
    uit = _bereken(invoer, nu)
    # Het IBD-proces komt er pas NA de berekening bij: het kan dus niets aan het niveau of de
    # selectie veranderen. Zonder keuze komt er geen blok bij (de uitkomsten in uitkomsten/ blijven gelijk).
    if invoer.get("ibd_proces") is not None:
        uit["ibd"] = ibd.gekozen(invoer["ibd_proces"])
    return uit


def _bereken(invoer: dict, nu: datetime | None) -> dict:
    # stap 1
    prof = profiel(invoer.get("antwoorden") or {}, invoer.get("naam") or "aankoop")
    feiten, herkomst, getoond = effectieve_scope(invoer.get("scope") or {}, prof)

    # stap 2
    niv = bepaal(feiten, prof["B"], invoer.get("niveau_keuze"), invoer.get("niveau_reden"))

    # stap 3
    sel = selecteer(niv["seal"], feiten, niv["indicatief"])

    bib = regels.bibliotheek()
    tellers = {k: len(v) for k, v in sel.items()}
    tellers.update(
        bibliotheek=len(bib),
        bibliotheek_svb=sum(1 for r in bib if r["source"] == "svb-maatregelenbibliotheek"),
        extra_eisen=sum(1 for r in bib if r["source"] != "svb-maatregelenbibliotheek"),
        weggelaten_niveau=sum(1 for r in sel["weggelaten"] if r["soort"] == "niveau"),
        weggelaten_scope=sum(1 for r in sel["weggelaten"] if r["soort"] == "scope"),
    )
    assert sum(tellers[k] for k in ("eisen", "weggelaten", "controleren", "actielijst")) == len(bib)

    return {
        "naam": invoer.get("naam"),
        "aanschaf": invoer.get("aanschaf"),
        "profiel": {k: prof[k] for k in ("proceskritikaliteit", "B", "I", "V", "redenen", "redenen_technisch")},
        "niveau": niv,
        # EIGEN VOORSTEL, informatief: K x D -> SEAL naast het niveau uit de SVB-profielen.
        # Wordt pas na de selectie berekend en verandert niets (regels/dacc.yaml, motor/dacc.py).
        "dacc": dacc_indicatie(prof, feiten, niv["indicatief"]),
        "scope": feiten,
        "scope_herkomst": herkomst,
        "vragen": getoond,
        "antwoorden": invoer.get("antwoorden") or {},
        "eisen": sel["eisen"],
        "weggelaten": sel["weggelaten"],
        "controleren": sel["controleren"],
        "actielijst": sel["actielijst"],
        "tellers": tellers,
        # De uitleg voor de lezer reist mee, zodat het scherm en de documenten in uitkomsten/
        # dezelfde begrippen en bronnen tonen. Zie motor/naslag.py.
        "naslag": naslag(),
        "meta": {
            "voorbeeld": False,
            "bibliotheek": "data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml",
            "regels": "submissions/JSHICT/regels/",
            "gegenereerd_op": (nu or datetime.now().astimezone()).isoformat(timespec="seconds"),
            "let_op": "Advies, geen juridische conclusie. De SVB-maatregelen zijn concept.",
        },
    }
