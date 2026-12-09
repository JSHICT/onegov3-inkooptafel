"""Wat er precies naar het taalmodel gaat. Deze ene functie bepaalt het, en de tests gebruiken
dezelfde functie.

Wel:   het niveau met zijn herkomst (zonder de vrije redenering, want daarin kan de eigen reden
       van de gebruiker staan), de tellers, en per eis: ID, titel, lijst en reden of spoor.
Niet:  de aanschafomschrijving, de organisatie, de naam van de aankoop of case, de antwoorden
       op de toets, de vrije niveaureden en de volledige eisteksten.
"""

from __future__ import annotations

LIJSTEN = (("eisen", "bestek"), ("actielijst", "actielijst"),
           ("controleren", "controleren"), ("weggelaten", "weggelaten"))

NIVEAU_VELDEN = ("seal", "herkomst", "indicatief", "profiel_svb", "regel")
TELLER_VELDEN = ("eisen", "actielijst", "controleren", "weggelaten",
                 "weggelaten_niveau", "weggelaten_scope", "bibliotheek")

# "Europese servers": bron https://greenpt.com/api, waar GreenPT zegt dat aanvragen in de EU
# worden verwerkt. (Wie in de VS wil laten rekenen, moet een ander adres kiezen, api.us.greenpt.ai;
# dat doen wij niet, zie regels/ai.yaml.)
VERSTUURD_IN_EEN_ZIN = (
    "Naar GreenPT (Europese servers) gaan alleen het niveau, de tellers en per eis het ID, de "
    "titel, de lijst en de reden; niet wat u aanschaft, niet uw organisatie en niet de eisteksten."
)


def _reden(item: dict) -> str:
    spoor = [s for s in (item.get("spoor") or []) if isinstance(s, str)]
    reden = item.get("reden")
    if isinstance(reden, str) and reden.strip():
        if item.get("_lijst") == "actielijst" and spoor:
            return f"{reden.strip()} ({spoor[-1]})"
        return reden.strip()
    return "; ".join(spoor)


def schone_invoer(uitkomst: dict) -> dict:
    """Bouw de invoer voor het model uit een uitkomst van de motor. Verandert de uitkomst niet."""
    niveau = uitkomst.get("niveau") or {}
    tellers = uitkomst.get("tellers") or {}
    eisen = []
    for veld, lijst in LIJSTEN:
        for item in uitkomst.get(veld) or []:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                continue
            eisen.append({
                "id": item["id"],
                "titel": str(item.get("titel") or ""),
                "lijst": lijst,
                "reden": _reden({**item, "_lijst": lijst}),
            })
    return {
        "niveau": {k: niveau[k] for k in NIVEAU_VELDEN if k in niveau},
        "tellers": {k: tellers[k] for k in TELLER_VELDEN if k in tellers},
        "eisen": eisen,
    }


def toegestane_ids(invoer: dict) -> set[str]:
    return {e["id"] for e in invoer["eisen"]}
