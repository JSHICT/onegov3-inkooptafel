"""Welke vragen het model een antwoord mag voorstellen, met welke waarden.

Alleen vragen die het scherm toont en waar het een voorstel kan neerzetten:
- van de toets: TOETSVRAGEN_OP_HET_SCHERM (V3 en V5), met de tekst uit data/toets.yaml van de starter.
  Het scherm toont geen andere V-vragen (VRAGEN_TOETS in app/static/gedeeld.js); een voorstel voor
  V1 zou daar stil verdwijnen. Een test houdt deze lijst en gedeeld.js gelijk;
- de vragen uit de vragenboom (regels/vlaggen.yaml), behalve 'afgeleid': die worden niet gesteld.

Niet: de vragen over proceskritikaliteit (gevolg_72u, noodoplossing, oordeel) en B/I. Die vragen een
oordeel van de proceseigenaar, en dat staat niet in een omschrijving van wat u koopt. Ook niet: bij
welk IBD-proces de aankoop hoort (ibd_proces) en of de gemeente het proces formeel als kritiek heeft
aangewezen (formeel_kritiek). Dat weet alleen de gemeente zelf, en het tweede kan het niveau verhogen.

Het scherm kan deze lijst opvragen met GET /api/voorstel (veld 'vragen').

Waarden: alleen "ja" en "nee". "Weet ik niet" is geen voorstel: dan doet het model geen voorstel.
"""

from __future__ import annotations

from inkooptafel import catalog

from .. import regels

WAARDEN = ["ja", "nee"]
TOETSVRAGEN_OP_HET_SCHERM = ("V3", "V5")
# Staan op het scherm, de mens beslist.
NIET_VOORGESTELD = ("ibd_proces", "formeel_kritiek", "gevolg_72u", "noodoplossing", "oordeel", "B3", "B7")


def toetsvragen() -> list[dict]:
    v = catalog.load("toets")["biv"]["vertrouwelijkheid"]
    return [{"id": q["id"], "vraag": q["text"], "soort": "toets", "waarden": list(WAARDEN)}
            for q in v["questions"] if q["id"] in TOETSVRAGEN_OP_HET_SCHERM]


def vlagvragen() -> list[dict]:
    uit = []
    for naam, v in regels.vlaggen()["vlaggen"].items():
        if v["soort"] == "afgeleid":
            continue
        uit.append({"id": naam, "vraag": v["vraag"], "uitleg": " ".join(str(v.get("uitleg") or "").split()),
                    "soort": "vlag", "waarden": list(WAARDEN)})
    return uit


def alle_vragen() -> list[dict]:
    return toetsvragen() + vlagvragen()


ONBEKEND = (None, "", "weet ik niet", "weet-ik-niet", "onbekend")


def is_beantwoord(waarde) -> bool:
    """Een vraag met 'weet ik niet' (of leeg) telt als niet beantwoord: daar mag een voorstel komen."""
    return not (waarde is None or (isinstance(waarde, str) and waarde.strip().lower() in ONBEKEND))


def als_tekst(waarde) -> str | None:
    """true/false (de scope) of "ja"/"nee" -> "ja"/"nee"; iets anders -> None."""
    if waarde is True:
        return "ja"
    if waarde is False:
        return "nee"
    if isinstance(waarde, str) and waarde.strip().lower() in WAARDEN:
        return waarde.strip().lower()
    return None


def verborgen_vlaggen(antwoorden: dict) -> set[str]:
    """Vragen uit de vragenboom die bij deze antwoorden niet verschijnen (bijvoorbeeld 'cloud' als
    de leverancier niets beheert). Daar heeft een voorstel geen zin."""
    from ..voorwaarde import WAARDEN as V

    vl = regels.vlaggen()["vlaggen"]
    scope = {}
    for naam in vl:
        t = als_tekst(antwoorden.get(naam))
        if t is not None:
            scope[naam] = V[t]
    from ..vragen import zichtbare_vragen

    zichtbaar = set(zichtbare_vragen(scope))
    return {n for n, v in vl.items() if v["soort"] != "afgeleid" and n not in zichtbaar}
