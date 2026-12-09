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
Elke stap schrijft een regel in het spoor, twee keer:
  spoor            een korte Nederlandse zin voor de inkoper, gemaakt met 'kort' uit vlaggen.yaml
  spoor_technisch  dezelfde stap in technische vorm, voor de jury en de tests
"""

from __future__ import annotations

from . import regels
from .voorwaarde import als_tekst, blok, voorwaarde

ANTWOORD = {"ja": "ja", "nee": "nee", "onbekend": "'weet ik niet'"}
GEVOLG = {True: "dus hij geldt hier", False: "dus hij valt weg",
          None: "dus hij blijft staan tot dat bekend is"}


def _alleen_ja(een_van: dict) -> bool:
    return all((w if isinstance(w, list) else [w]) in (["ja"], [True]) for w in een_van.values())


def leesbaar_blok(een_van: dict, feiten: dict) -> str:
    """Eén blok van een voorwaarde als zin voor een inkoper.

    Voorbeeld: "Deze eis geldt als de dienst in de cloud draait. Het antwoord is nee, dus hij valt weg."
    """
    vlaggen = regels.vlaggen()["vlaggen"]
    uitkomst, _ = blok(een_van, feiten)
    namen = list(een_van)
    kort = [vlaggen[v]["kort"] for v in namen]
    antwoorden = [ANTWOORD[als_tekst(feiten.get(v))] for v in namen]
    if not _alleen_ja(een_van):  # komt nu niet voor; dan de technische vorm in gewone woorden
        wens = ", ".join(f"{vlaggen[v]['kort']} ({w})" for v, w in een_van.items())
        return f"Deze eis hangt af van: {wens}. Antwoorden: {', '.join(antwoorden)}, {GEVOLG[uitkomst]}."
    voorwaarde_tekst = ", of als ".join(kort)
    afgeleid = all(vlaggen[v].get("soort") == "afgeleid" for v in namen)
    if len(namen) == 1:
        # "Het antwoord is", niet "U antwoordde": sommige vlaggen vult de vragenboom zelf in.
        wie = "Uit de classificatietoets volgt" if afgeleid else "Het antwoord is"
        return f"Deze eis geldt als {voorwaarde_tekst}. {wie} {antwoorden[0]}, {GEVOLG[uitkomst]}."
    return (f"Deze eis geldt als {voorwaarde_tekst}. De antwoorden zijn {', '.join(antwoorden[:-1])} "
            f"en {antwoorden[-1]}, {GEVOLG[uitkomst]}.")

SEALS = ["SEAL-1", "SEAL-2", "SEAL-3", "SEAL-4"]
LB = "leverancier_beheert_dienst"


def _tekst(x: str | None) -> str:
    return " ".join((x or "").split())


def _basis(req: dict) -> dict:
    bron = regels.bronnen().get(req["source"], {})
    item = {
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
    # Alleen als er iets is: aansluiting op GIBIT, VNG-cloudhandreiking en SOV-doel (S4).
    kv = regels.kruisverwijzing_voor(req["id"], req.get("source_label", ""))
    if kv:
        item["kruisverwijzing"] = kv
    return item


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
    technisch: list[str] = []
    rec["spoor"] = spoor
    rec["spoor_technisch"] = technisch

    def stap(zin: str, tech: str) -> None:
        spoor.append(zin)
        technisch.append(tech)

    # 1. niveau
    profiel = f" (profiel {req['profile']})" if req.get("profile") else ""
    if seal not in req["levels"]:
        rec.update(soort="niveau", reden=_niveau_reden(req, seal))
        stap(f"Hoort niet bij niveau {seal}.", f"hoort niet bij {seal}")
        return "weggelaten", rec
    stap(f"Hoort bij niveau {seal}" + (f" (SVB-profiel {req['profile']})." if req.get("profile") else "."),
         f"hoort bij {seal}{profiel}")

    beoordeeld = bool(vw) and vw.get("beoordeeld") in ("ja", True)
    rec["scope_beoordeeld"] = beoordeeld
    if not beoordeeld:
        rec["opmerking"] = f"Nog niet op scope beoordeeld; staat erin op grond van {seal}."
        stap(f"Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin "
             f"omdat hij bij {seal} hoort.", rec["opmerking"])

    # 2. en 3. scope, behalve bij wettelijke eisen
    wettelijk = req.get("normative_status") == "wettelijk"
    uit_de_wet = bool(vw) and vw.get("voorwaarde_uit_de_wet") in ("ja", True)
    uitkomst = True
    if wettelijk and not uit_de_wet:
        stap("Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst.",
             "wettelijke eis: valt nooit weg door de scope")
        wet = ("de Cyberbeveiligingswet (Cbw/Cbb)" if req.get("source_label", "").startswith("Cbw")
               else "de wet")
        rec["wettelijk"] = (f"Deze eis komt uit {wet}. Valt uw organisatie onder die wet, dan is dit de "
                            "wettelijke ondergrens. Weet u dat niet zeker, laat hem dan staan.")
    elif vw and vw.get("applies_when"):
        if wettelijk:
            stap("Wettelijke eis. Of hij geldt, volgt uit de wet zelf:",
                 "wettelijke eis; de voorwaarde is de reikwijdte van de wet zelf")
        uitkomst, fout_blok, open_vlaggen, vspoor = voorwaarde(vw["applies_when"], feiten)
        for b, tech in zip(vw["applies_when"], vspoor):
            stap(leesbaar_blok(b["een_van"], feiten), tech)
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
        stap("Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst.",
             f"geen scopevoorwaarde: {_tekst(vw['toelichting'])}")

    # 4. doelgroep
    doelgroep = vw["doelgroep"] if vw else "leverancier"
    if not vw:
        stap("Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.",
             "doelgroep nog niet bepaald; voorlopig de leverancier")
    geval = "opdrachtgever"
    if doelgroep == "beheerder":
        lb = feiten.get(LB)
        if lb is False:
            doelgroep = "opdrachtgever"
            geval = "beheert_zelf"
            stap("U beheert de dienst zelf, dus dit regelt u zelf.",
                 "beheerder: u beheert zelf, dus dit regelt u zelf")
        elif lb is True:
            doelgroep = "leverancier"
            stap("De leverancier beheert de dienst, dus dit vraagt u van de leverancier.",
                 "beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem")
        else:
            doelgroep = "leverancier"
            stap("Nog niet bekend wie de dienst beheert; voorlopig vraagt u dit van de leverancier.",
                 "beheerder: nog niet bekend wie beheert; voorlopig de leverancier")
    rec["doelgroep"] = doelgroep

    if uitkomst is None:
        return "controleren", rec
    if doelgroep == "opdrachtgever":
        # De zinnen staan in regels/begrippen.yaml, niet hier: het is tekst voor de lezer.
        rec["reden"] = regels.actielijst_reden("wettelijk" if wettelijk else geval)
        return "actielijst", rec
    return "eisen", rec


def selecteer(seal: str, feiten: dict) -> dict:
    uit = {"eisen": [], "weggelaten": [], "controleren": [], "actielijst": []}
    for req in regels.bibliotheek():
        soort, rec = beslis(req, seal, feiten)
        uit[soort].append(rec)
    return uit
