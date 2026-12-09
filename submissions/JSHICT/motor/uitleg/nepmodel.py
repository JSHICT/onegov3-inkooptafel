"""Een nepmodel voor tests en demo's zonder sleutel. Het gaat niet het netwerk op.

Aanzetten in de server: omgevingsvariabele INKOOPTAFEL_NEPMODEL=1. Het scherm zegt dan
duidelijk dat de uitleg van een nepmodel komt. De tekst wordt met vaste zinnen uit de schone
invoer opgebouwd, zodat je ziet hoe een echte uitleg eruitziet en dat de controle werkt.
"""

from __future__ import annotations

import json

NAAM = "nepmodel (geen taalmodel, vaste zinnen)"


def _ids(invoer: dict, lijst: str, n: int = 4) -> list[str]:
    return [e["id"] for e in invoer["eisen"] if e["lijst"] == lijst][:n]


def antwoord(berichten: list[dict]) -> str:
    invoer = json.loads(berichten[-1]["content"])
    t = invoer["tellers"]
    n = invoer["niveau"]
    seal = n.get("seal", "?")
    herkomst = "volgt het indicatieve niveau" if n.get("herkomst") == "indicatief" else "is zelf gekozen"
    alineas = []
    if _ids(invoer, "bestek"):
        alineas.append({
            "tekst": (f"[Nepmodel] Het niveau {seal} {herkomst}. Daarom gaan {t.get('bestek', 0)} eisen naar "
                      f"het bestek. Dit zijn de eisen die u aan de leverancier stelt."),
            "eis_ids": _ids(invoer, "bestek")})
    if _ids(invoer, "actielijst"):
        alineas.append({
            "tekst": (f"[Nepmodel] {t.get('actielijst', 0)} eisen regelt u zelf als opdrachtgever. "
                      "Ze staan op de actielijst en niet in het bestek."),
            "eis_ids": _ids(invoer, "actielijst")})
    if _ids(invoer, "controleren"):
        alineas.append({
            "tekst": (f"[Nepmodel] {t.get('controleren', 0)} eisen blijven staan omdat een antwoord nog "
                      "onbekend is. Zoek dat antwoord uit; daarna rekent de motor opnieuw."),
            "eis_ids": _ids(invoer, "controleren")})
    if _ids(invoer, "weggelaten"):
        alineas.append({
            "tekst": (f"[Nepmodel] {t.get('weggelaten', 0)} eisen zijn weggelaten, elk met een reden: "
                      "ze horen bij een hoger niveau of passen niet bij deze dienst."),
            "eis_ids": _ids(invoer, "weggelaten")})
    return json.dumps({
        "samenvatting": (f"[Nepmodel] Dit is geen echte uitleg van GreenPT, maar een voorbeeld met vaste "
                         f"zinnen. Niveau {seal}: {t.get('bestek', 0)} eisen in het bestek, "
                         f"{t.get('actielijst', 0)} op de actielijst, {t.get('controleren', 0)} te "
                         f"controleren en {t.get('weggelaten', 0)} weggelaten."),
        "alineas": alineas,
    }, ensure_ascii=False)
