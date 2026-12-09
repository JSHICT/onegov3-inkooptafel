"""Zet de demo voor 'leveranciers vergelijken' klaar, met één commando.

Vanuit submissions/JSHICT:

    python tools/demo_vergelijken.py             # klaarzetten (of laten zien wat er al staat)
    python tools/demo_vergelijken.py --opnieuw   # altijd een nieuwe aanvraag maken

Wat het doet:
1. slaat de BAG-testaankoop (cases/bag-purmerend.yaml, SEAL-2) op als aanvraag in
   logboek/inkooptafel.sqlite;
2. uploadt de twee ingevulde bestanden uit cases/leveranciers/: Leverancier Noord (fictief) en
   Leverancier Zuid (fictief). Beide zijn VERZONNEN, alleen voor de demo;
3. laat per leverancier de telling zien: alleen tellen volgens regels/vergelijken.yaml, geen AI en
   geen score.

Staat de demo-aanvraag er al, dan maakt het script geen tweede aan, maar laat het de telling zien.
Geen netwerk nodig; de server hoeft niet te draaien. Start daarna de server en open het scherm.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TEAM_DIR = Path(__file__).resolve().parents[1]
if str(TEAM_DIR) not in sys.path:
    sys.path.insert(0, str(TEAM_DIR))

from motor import leverancier  # noqa: E402
from motor.regels import laad_case  # noqa: E402

DEMO_NAAM = "BAG-applicatie Purmerend (demo)"
CASE = TEAM_DIR / "cases" / "bag-purmerend.yaml"
LEVERANCIERS = [
    ("Leverancier Noord (fictief)", TEAM_DIR / "cases" / "leveranciers" / "leverancier-noord-fictief.csv"),
    ("Leverancier Zuid (fictief)", TEAM_DIR / "cases" / "leveranciers" / "leverancier-zuid-fictief.csv"),
]
KOPPEN = [("aangetoond", "aangetoond"), ("ja_zonder_bewijs", "ja zonder bewijs"), ("deels", "deels"),
          ("nee", "nee"), ("niet_beantwoord", "niet beantwoord"), ("totaal", "totaal")]


def klaarzetten(logmap=None, opnieuw: bool = False) -> int:
    bestaand = [a for a in leverancier.aanvragen(logmap) if a["naam"] == DEMO_NAAM]
    if bestaand and not opnieuw:
        nr = bestaand[0]["id"]
        print(f"De demo-aanvraag staat er al (id {nr}). Nieuwe maken: --opnieuw")
        return nr
    invoer = laad_case(CASE)
    nr = leverancier.bewaar_aanvraag({"naam": DEMO_NAAM, "organisatie": "Gemeente Purmerend", "invoer": invoer},
                                     logmap)["id"]
    print(f"Aanvraag opgeslagen: id {nr}, {DEMO_NAAM}")
    for naam, pad in LEVERANCIERS:
        uit = leverancier.bewaar_leverancier(nr, {"naam": naam, "csv": pad.read_text(encoding="utf-8-sig")}, logmap)
        print(f"  {naam}: {uit['gelezen']} regels gelezen, {len(uit['fouten'])} fouten")
        for f in uit["fouten"]:
            print(f"    regel {f['regel']}: {f['reden']}")
    return nr


def toon(nr: int, logmap=None) -> None:
    v = leverancier.vergelijking(nr, logmap)
    breedte = max(len(l["naam"]) for l in v["leveranciers"]) if v["leveranciers"] else 10
    print()
    print("leverancier".ljust(breedte), *[k for _, k in KOPPEN], sep=" | ")
    for l in v["leveranciers"]:
        cellen = [str(l["telling"][s]).rjust(len(k)) for s, k in KOPPEN]
        print(l["naam"].ljust(breedte), *cellen, sep=" | ")
    print()
    for l in v["leveranciers"]:
        if l["wettelijk_niet_aangetoond"]:
            print(f"LET OP, {l['naam']}: wettelijke eis niet aangetoond: {', '.join(l['wettelijk_niet_aangetoond'])}")
    print()
    print(v["regels"])


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Zet de demo 'leveranciers vergelijken' klaar.")
    ap.add_argument("--opnieuw", action="store_true", help="altijd een nieuwe demo-aanvraag maken")
    ap.add_argument("--logmap", type=Path, default=None, help="andere map voor de database (standaard logboek/)")
    args = ap.parse_args(argv)
    nr = klaarzetten(args.logmap, args.opnieuw)
    toon(nr, args.logmap)
    print(f"\nIn het scherm: start 'python app/server.py' en kies aanvraag {nr}. "
          f"Of bekijk GET /api/aanvraag/{nr}/vergelijking.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
