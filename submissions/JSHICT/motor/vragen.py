"""De vragenboom: welke vragen verschijnen, en welke waarde elke vlag krijgt.

- basis: iedereen krijgt de vraag;
- vervolg: de vraag verschijnt alleen als toon_als klopt; anders geldt als_verborgen;
- afgeleid: geen vraag; de waarde komt uit stap 1.

Een vlag die niet beantwoord is, is "weet ik niet" (None).
"""

from __future__ import annotations

from . import regels
from .stap1 import InvoerFout
from .voorwaarde import WAARDEN, als_tekst, voorwaarde


def _waarde(x):
    if x in (True, False, None):
        return x
    if isinstance(x, str) and x in WAARDEN:
        return WAARDEN[x]
    if x == "weet ik niet":
        return None
    raise InvoerFout(f"antwoord moet ja, nee of weet ik niet zijn, niet {x!r}")


def effectieve_scope(scope: dict, profiel: dict | None = None) -> tuple[dict, dict, list[dict]]:
    """Geeft (waarden per vlag, herkomst per vlag, getoonde vragen).

    profiel: de uitkomst van stap 1 (voor de afgeleide vlaggen). Zonder profiel is
    kritiek_proces onbekend.
    """
    from .stap1 import kritiek_proces

    vl = regels.vlaggen()["vlaggen"]
    scope = dict(scope or {})
    onbekend = set(scope) - set(vl)
    if onbekend:
        raise InvoerFout(f"onbekende vlag(gen) in de scope: {sorted(onbekend)}")
    for naam, v in vl.items():
        if v["soort"] == "afgeleid" and naam in scope:
            raise InvoerFout(f"'{naam}' wordt afgeleid uit de classificatietoets; haal hem uit de scope")

    waarden: dict = {}
    herkomst: dict = {}
    getoond: list[dict] = []
    for naam, v in vl.items():
        if v["soort"] == "afgeleid":
            pk = profiel["proceskritikaliteit"] if profiel else "onbekend"
            waarden[naam] = kritiek_proces(pk)
            # In gewone taal; de zinnen staan in regels/begrippen.yaml (toetsredenen).
            z = regels.begrippen()["toetsredenen"]
            if profiel and profiel.get("redenen"):
                herkomst[naam] = z["afgeleid"].format(zin=profiel["redenen"][0])
            else:
                herkomst[naam] = " ".join(z["afgeleid_zonder_toets"].split())
            continue
        zichtbaar = True
        if v["soort"] == "vervolg":
            zichtbaar, *_ = voorwaarde(v["toon_als"], waarden, onbekend_is_waarde=True)
        if zichtbaar:
            waarden[naam] = _waarde(scope.get(naam))
            herkomst[naam] = "antwoord" if naam in scope else "niet beantwoord: weet ik niet"
            getoond.append({"vlag": naam, "soort": v["soort"], "vraag": v["vraag"], "uitleg": v["uitleg"],
                            "antwoord": als_tekst(waarden[naam]).replace("onbekend", "weet ik niet")})
        else:
            verborgen = v["als_verborgen"]
            waarden[naam] = WAARDEN[verborgen["waarde"]]
            herkomst[naam] = f"niet gevraagd: {verborgen['reden']}"
            if naam in scope:
                herkomst[naam] += f" (opgegeven antwoord {als_tekst(_waarde(scope[naam]))} genegeerd)"
        if v.get("ook_ja_als_toets_v") and profiel and profiel.get("V") == v["ook_ja_als_toets_v"]:
            if waarden[naam] is not True:
                waarden[naam] = True
                herkomst[naam] = f"ja, omdat de toets uitkomt op V = {profiel['V']}"
    return waarden, herkomst, getoond


def zichtbare_vragen(scope: dict) -> list[str]:
    """Alleen de namen van de vragen die bij deze antwoorden verschijnen."""
    return [g["vlag"] for g in effectieve_scope(scope)[2]]
