"""Het naslagwerk bij een uitkomst: begrippen en bronnen in gewone taal.

Dit beslist niets. Het zet de uitleg uit regels/begrippen.yaml klaar in de vorm waarin het
scherm en de documenten hem opschrijven, zodat beide hetzelfde laten zien. De volledige naam
en de link van een bron komen uit data/sources.yaml, opgehaald via bron_id; ze staan dus maar
op één plek.

De uitkomst draagt dit mee onder de sleutel 'naslag' (zie uitkomst.py). Zo heeft export.js
hetzelfde in de browser als in Node, zonder YAML te hoeven lezen.
"""

from __future__ import annotations

from . import regels


def naslag() -> dict:
    doc = regels.begrippen()
    catalogus = regels.bronnen()

    bronnen = []
    for regel in doc["bronnen_legenda"]:
        bron = catalogus.get(regel.get("bron_id")) or {}
        bronnen.append({
            "label": regel["label"],
            "naam": bron.get("name") or "geen volledige naam vastgelegd",
            "url": bron.get("url"),
            "functie": " ".join(regel["functie"].split()),
            "let_op": " ".join((regel.get("let_op") or "").split()) or None,
        })

    def begrip(g: dict) -> dict:
        b = g["bron"]
        uit = {"term": g["term"], "uitleg": " ".join(g["uitleg"].split())}
        if b.get("naam"):
            # Een leesbare bronnaam; het pad in de starter blijft in een eigen veld.
            uit["bron"] = b["naam"]
            url = (catalogus.get(b.get("bron_id")) or {}).get("url")
            if url:
                uit["bron_url"] = url
            uit["bron_bestand"] = f"{b['bestand']} ({b['plek']})"
        else:
            uit["bron"] = f"{b['bestand']} ({b['plek']})"
        return uit

    begrippen = [begrip(g) for g in doc["begrippen"]]

    zinnen = [{"wanneer": z["wanneer"], "zin": " ".join(z["zin"].split())}
              for z in doc["actielijst_zinnen"]]

    return {"begrippen": begrippen, "bronnen": bronnen, "actielijst_zinnen": zinnen}
