# SOVRA · gemaakt door JSHICT · https://jshict.nl
"""De motor van team JSHICT: van antwoorden en scope naar een gerichte eisenset.

Vier stappen (zie docs in de README):
  1. classificeren  -> toets.py van de starter (tooling/inkooptafel), ongewijzigd
  2. niveau         -> regels/niveau.yaml
  3. selectie       -> regels/vlaggen.yaml, regels/voorwaarden.yaml, regels/extra-eisen.yaml
  4. uitkomst       -> een dict in de vorm van het contract tussen motor en scherm

Alle beslissingen staan in de YAML-bestanden onder regels/. Deze code leest ze alleen.
Er zit geen taalmodel in de beslissing.
"""

from __future__ import annotations

import sys
from pathlib import Path

TEAM_DIR = Path(__file__).resolve().parents[1]          # submissions/JSHICT
REPO_ROOT = TEAM_DIR.parents[1]                          # de clone
REGELS_DIR = TEAM_DIR / "regels"
CASES_DIR = TEAM_DIR / "cases"
BIBLIOTHEEK = REPO_ROOT / "data" / "svb-maatregelen.yaml"

# De starter-tooling importeren zonder hem aan te passen.
_TOOLING = str(REPO_ROOT / "tooling")
if _TOOLING not in sys.path:
    sys.path.insert(0, _TOOLING)

from .uitkomst import bereken  # noqa: E402

__all__ = ["bereken", "TEAM_DIR", "REPO_ROOT", "REGELS_DIR", "CASES_DIR", "BIBLIOTHEEK"]
