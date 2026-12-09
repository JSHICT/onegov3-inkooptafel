"""De IBD-lijst met kritieke processen van gemeenten (regels/ibd-kritieke-processen.yaml).

Alleen ter informatie: een gekozen proces verandert het niveau NIET. Wat het niveau wel kan
veranderen, is het antwoord van de inkoper zelf op 'formeel_kritiek' (de classificatietoets).
"""

from __future__ import annotations

from functools import lru_cache

from inkooptafel import catalog

from . import REGELS_DIR
from .regels import RegelFout
from .stap1 import InvoerFout

BESTAND = REGELS_DIR / "ibd-kritieke-processen.yaml"
SCORES = ("B", "I", "V", "RPO", "RTO")
MAX_WOORDEN = 12
GEEN = "geen"  # 'Staat er niet bij'


@lru_cache(maxsize=1)
def lijst() -> dict:
    doc = catalog.load_yaml(BESTAND)
    for veld in ("naam", "versie", "naamsvermelding", "licentie", "licentie_url", "uitleg"):
        if not doc["bron"].get(veld):
            raise RegelFout(f"{BESTAND.name}: bron.{veld} ontbreekt")
    nummers = [p["nr"] for p in doc["processen"]]
    if nummers != list(range(1, len(nummers) + 1)):
        raise RegelFout(f"{BESTAND.name}: de nummers lopen niet 1, 2, 3, ...")
    for p in doc["processen"]:
        for s in SCORES:
            v = p[s]
            # Een komma in een tekst zonder aanhalingstekens maakt er in YAML twee sleutels van.
            if set(v) != {"score", "tekst"}:
                raise RegelFout(f"{BESTAND.name}: proces {p['nr']} {s}: alleen 'score' en 'tekst' "
                                "(zet een tekst met een komma tussen aanhalingstekens)")
            if not (isinstance(v["score"], int) and 1 <= v["score"] <= 5):
                raise RegelFout(f"{BESTAND.name}: proces {p['nr']} {s}: score moet 1 tot en met 5 zijn")
            if len(str(v["tekst"]).split()) > MAX_WOORDEN:
                raise RegelFout(f"{BESTAND.name}: proces {p['nr']} {s}: tekst langer dan {MAX_WOORDEN} woorden")
    return doc


def voor_scherm() -> dict:
    """Wat het scherm nodig heeft: de processen, de melding en de bron."""
    doc = lijst()
    return {"processen": doc["processen"], "melding": " ".join(doc["melding"].split()),
            "bron": doc["bron"]}


def gekozen(waarde) -> dict:
    """Het blok 'ibd' in de uitkomst. waarde: een procesnummer, of 'geen' (staat er niet bij)."""
    doc = lijst()
    bron = {k: " ".join(str(v).split()) for k, v in doc["bron"].items()}
    if waarde == GEEN:
        return {"proces": None, "bron": bron}
    proces = next((p for p in doc["processen"] if p["nr"] == waarde and not isinstance(waarde, bool)), None)
    if proces is None:
        raise InvoerFout(f"ibd_proces '{waarde}' bestaat niet: kies 1 tot en met {len(doc['processen'])} "
                         f"of '{GEEN}'")
    return {"proces": proces, "melding": " ".join(doc["melding"].split()), "bron": bron}
