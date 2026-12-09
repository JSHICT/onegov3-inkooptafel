"""Welke vragen het model een antwoord mag voorstellen, met welke waarden.

- de toetsvragen V1 tot en met V8 (vertrouwelijkheid) uit data/toets.yaml van de starter;
- de vragen uit de vragenboom (regels/vlaggen.yaml), behalve 'afgeleid': die worden niet gesteld.

Niet: de vragen over proceskritikaliteit (gevolg_72u, noodoplossing, oordeel) en B/I. Die vragen een
oordeel van de proceseigenaar, en dat staat niet in een omschrijving van wat u koopt.

Waarden: alleen "ja" en "nee". "Weet ik niet" is geen voorstel: dan doet het model geen voorstel.
"""

from __future__ import annotations

from inkooptafel import catalog

from .. import regels

WAARDEN = ["ja", "nee"]


def toetsvragen() -> list[dict]:
    v = catalog.load("toets")["biv"]["vertrouwelijkheid"]
    return [{"id": q["id"], "vraag": q["text"], "soort": "toets", "waarden": list(WAARDEN)}
            for q in v["questions"]]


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
