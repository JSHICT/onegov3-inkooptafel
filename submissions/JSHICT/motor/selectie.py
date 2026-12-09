"""Stap 3: per eis beslissen. Vier uitkomsten, elke eis in precies een ervan:

  eisen        geselecteerd, voor het bestek (doelgroep leverancier)
  actielijst   geselecteerd, maar huiswerk voor de opdrachtgever zelf
  controleren  blijft staan, maar een antwoord is nog onbekend (keuze K1)
  weggelaten   valt weg, door het niveau of door de scope, altijd met een reden

Volgorde per eis:
  1. hoort de eis bij het niveau?            nee -> weggelaten (niveau)
  2. is hij wettelijk?                        ja  -> scopecontrole overslaan
  3. klopt de scopevoorwaarde?                nee -> weggelaten (scope); onbekend -> controleren
  4. wie moet het regelen?                    leverancier -> eisen; opdrachtgever -> actielijst
Elke stap schrijft een regel in het spoor.
"""

from __future__ import annotations

from . import regels
from .voorwaarde import blok, voorwaarde

SEALS = ["SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]
LB = "leverancier_beheert_dienst"


def _tekst(x: str | None) -> str:
    return " ".join((x or "").split())


def _basis(req: dict) -> dict:
    bron = regels.bronnen().get(req["source"], {})
    return {
        "id": req["id"],
        "titel": req.get("title", ""),
        "tekst": _tekst(req["text"]),
        "type": req["type"],
        "dimensie": req.get("dimension"),
        "profiel_svb": req.get("profile"),
        "status": req.get("normative_status"),
        "bron": {
            "id": req["source"],
            "naam": bron.get("name", ""),
            "label": req.get("source_label", ""),
            "url": bron.get("url", ""),
            "concept": req["source"].startswith("svb-"),
        },
    }


def _niveau_reden(req: dict, seal: str) -> str:
    laagste = min(req["levels"], key=SEALS.index)
    profiel = f" (profiel {req['profile']})" if req.get("profile") else ""
    if SEALS.index(seal) < SEALS.index(laagste):
        return f"Geldt pas vanaf {laagste}{profiel}; deze aankoop komt uit op {seal}."
    return f"Hoort niet bij {seal}{profiel}; deze eis geldt op {', '.join(req['levels'])}."


def beslis(req: dict, seal: str, feiten: dict) -> tuple[str, dict]:
    """Geeft (uitkomst, record) voor een eis."""
    vlag_kort = {n: v["kort"] for n, v in regels.vlaggen()["vlaggen"].items()}
    vw = regels.voorwaarden().get(req["id"])
    rec = _basis(req)
    spoor: list[str] = []
    rec["spoor"] = spoor

    # 1. niveau
    if seal not in req["levels"]:
        rec.update(soort="niveau", reden=_niveau_reden(req, seal))
        spoor.append(f"hoort niet bij {seal}")
        return "weggelaten", rec
    spoor.append(f"hoort bij {seal}" + (f" (profiel {req['profile']})" if req.get("profile") else ""))

    beoordeeld = bool(vw) and vw.get("beoordeeld") in ("ja", True)
    rec["scope_beoordeeld"] = beoordeeld
    if not beoordeeld:
        rec["opmerking"] = f"Nog niet op scope beoordeeld; staat erin op grond van {seal}."
        spoor.append(rec["opmerking"])

    # 2. en 3. scope, behalve bij wettelijke eisen
    wettelijk = req.get("normative_status") == "wettelijk"
    uit_de_wet = bool(vw) and vw.get("voorwaarde_uit_de_wet") in ("ja", True)
    uitkomst = True
    if wettelijk and not uit_de_wet:
        spoor.append("wettelijke eis: valt nooit weg door de scope")
        wet = ("de Cyberbeveiligingswet (Cbw/Cbb)" if req.get("source_label", "").startswith("Cbw")
               else "de wet")
        rec["wettelijk"] = (f"Deze eis komt uit {wet}. Valt uw organisatie onder die wet, dan is dit de "
                            "wettelijke ondergrens. Weet u dat niet zeker, laat hem dan staan.")
    elif vw and vw.get("applies_when"):
        if wettelijk:
            spoor.append("wettelijke eis; de voorwaarde is de reikwijdte van de wet zelf")
        uitkomst, fout_blok, open_vlaggen, vspoor = voorwaarde(vw["applies_when"], feiten)
        spoor += vspoor
        rec["grond"] = {"citaat": _tekst(vw["citaat"]), "uit": _tekst(vw["citaat_uit"]),
                        "sterkte": vw["sterkte"]}
        if uitkomst is False:
            fout = vw["applies_when"][fout_blok]
            rec.update(soort="scope", reden=_tekst(fout.get("reden") or vw.get("reden")))
            return "weggelaten", rec
        if uitkomst is None:
            onbekend = " en ".join(vlag_kort[v] for v in open_vlaggen)
            open_blok = next(b for b in vw["applies_when"] if blok(b["een_van"], feiten)[0] is None)
            als_nee = _tekst(open_blok.get("reden") or vw.get("reden"))
            rec["reden"] = (f"Blijft staan omdat nog niet bekend is of {onbekend}. "
                            f"Is het antwoord nee, dan valt hij weg: {als_nee}")
            rec["open_vragen"] = open_vlaggen
    elif vw and vw.get("toelichting"):
        spoor.append(f"geen scopevoorwaarde: {_tekst(vw['toelichting'])}")

    # 4. doelgroep
    doelgroep = vw["doelgroep"] if vw else "leverancier"
    if not vw:
        spoor.append("doelgroep nog niet bepaald; voorlopig de leverancier")
    if doelgroep == "beheerder":
        lb = feiten.get(LB)
        if lb is False:
            doelgroep = "opdrachtgever"
            spoor.append("beheerder: u beheert zelf, dus dit regelt u zelf")
        elif lb is True:
            doelgroep = "leverancier"
            spoor.append("beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem")
        else:
            doelgroep = "leverancier"
            spoor.append("beheerder: nog niet bekend wie beheert; voorlopig de leverancier")
    rec["doelgroep"] = doelgroep

    if uitkomst is None:
        return "controleren", rec
    if doelgroep == "opdrachtgever":
        rec["reden"] = "Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek."
        return "actielijst", rec
    return "eisen", rec


def selecteer(seal: str, feiten: dict) -> dict:
    uit = {"eisen": [], "weggelaten": [], "controleren": [], "actielijst": []}
    for req in regels.bibliotheek():
        soort, rec = beslis(req, seal, feiten)
        uit[soort].append(rec)
    return uit
