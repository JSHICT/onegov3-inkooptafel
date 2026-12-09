"""Opdrachtregel.

    python -m motor cases/bag-purmerend.yaml --json     de volledige uitkomst als JSON
    python -m motor cases/bag-purmerend.yaml            een korte samenvatting
    python -m motor --alle                              alle testaankopen in cases/, met tellers

Draaien vanuit submissions/JSHICT.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import CASES_DIR, bereken
from .regels import laad_case
from .stap1 import InvoerFout


def samenvatting(u: dict) -> str:
    t = u["tellers"]
    regels = [
        f"# {u.get('naam') or 'aankoop'}",
        f"Niveau: {u['niveau']['seal']} ({u['niveau']['herkomst']}) - {u['niveau']['redenering']}",
        f"Bestek {t['eisen']} · actielijst {t['actielijst']} · controleren {t['controleren']} · "
        f"weggelaten {t['weggelaten']} (niveau {t['weggelaten_niveau']}, scope {t['weggelaten_scope']}) "
        f"· bibliotheek {t['bibliotheek']}",
    ]
    for r in u["weggelaten"]:
        if r["soort"] == "scope":
            regels.append(f"  weg  {r['id']}: {r['reden']}")
    for r in u["controleren"]:
        regels.append(f"  ?    {r['id']}: {r['reden']}")
    return "\n".join(regels)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="python -m motor", description="Van scope naar een gerichte eisenset.")
    ap.add_argument("scope", nargs="?", type=Path, help="YAML-bestand met een aankoop (zie cases/)")
    ap.add_argument("--json", action="store_true", help="volledige uitkomst als JSON")
    ap.add_argument("--alle", action="store_true", help="reken alle testaankopen in cases/ door")
    args = ap.parse_args(argv)
    try:
        if args.alle:
            print(f"{'aankoop':46}{'niveau':8} {'bestek':>6} {'actie':>6} {'contr.':>6} "
                  f"{'weg-niv':>7} {'weg-scope':>9}")
            for pad in sorted(CASES_DIR.glob("*.yaml")):
                t = (u := bereken(laad_case(pad)))["tellers"]
                print(f"{pad.stem:46} {u['niveau']['seal']:8} {t['eisen']:>6} {t['actielijst']:>6} "
                      f"{t['controleren']:>6} {t['weggelaten_niveau']:>7} {t['weggelaten_scope']:>9}")
            return 0
        if not args.scope:
            ap.error("geef een scopebestand, of --alle")
        u = bereken(laad_case(args.scope))
    except InvoerFout as e:
        print(f"Fout in de invoer: {e}", file=sys.stderr)
        return 2
    print(json.dumps(u, ensure_ascii=False, indent=2) if args.json else samenvatting(u))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
