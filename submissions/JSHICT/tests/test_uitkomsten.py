"""De bestanden in uitkomsten/ horen bij de huidige regels en de huidige motor.

De test draait uitkomsten/maak.py naar een tijdelijke map en legt het resultaat naast wat in
uitkomsten/ staat. Verandert er iets aan de regels, de motor of de export, dan loopt deze test
vast met de zin die zegt wat je moet doen: uitkomsten/maak.py opnieuw draaien en de nieuwe
bestanden meecommitten.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TEAM_DIR = Path(__file__).resolve().parents[1]
MAAK = TEAM_DIR / "uitkomsten" / "maak.py"
UITKOMSTEN = TEAM_DIR / "uitkomsten"

OPNIEUW = "draai uitkomsten/maak.py opnieuw"


def _verse_map(doel: Path) -> None:
    klaar = subprocess.run(
        [sys.executable, str(MAAK), "--uit", str(doel)],
        capture_output=True,
        text=True,
    )
    assert klaar.returncode == 0, f"maak.py liep vast:\n{klaar.stdout}\n{klaar.stderr}"


@pytest.fixture(scope="module")
def vers(tmp_path_factory) -> Path:
    if not shutil.which("node"):
        pytest.skip("Node is er niet; de Markdown wordt door app/static/export.js geschreven "
                    "en die heeft Node nodig.")
    doel = tmp_path_factory.mktemp("uitkomsten")
    _verse_map(doel)
    return doel


def test_dezelfde_bestanden(vers: Path) -> None:
    hier = sorted(p.name for p in UITKOMSTEN.iterdir() if p.suffix in (".md", ".json"))
    nieuw = sorted(p.name for p in vers.iterdir() if p.suffix in (".md", ".json"))
    assert hier == nieuw, f"andere bestanden dan maak.py nu maakt: {OPNIEUW}"
    assert len([n for n in hier if n.endswith(".md")]) == 9    # 8 aankopen + LEESMIJ.md
    assert len([n for n in hier if n.endswith(".json")]) == 8


@pytest.mark.parametrize("naam", sorted(p.name for p in UITKOMSTEN.iterdir()
                                        if p.suffix in (".md", ".json")))
def test_inhoud_is_bij(vers: Path, naam: str) -> None:
    oud = (UITKOMSTEN / naam).read_text(encoding="utf-8")
    nieuw = (vers / naam).read_text(encoding="utf-8")
    assert oud == nieuw, f"{naam} hoort niet meer bij de regels en de motor: {OPNIEUW}"


def test_twee_keer_draaien_geeft_hetzelfde(vers: Path, tmp_path: Path) -> None:
    tweede = tmp_path / "nog-een-keer"
    _verse_map(tweede)
    for p in sorted(vers.iterdir()):
        assert p.read_text(encoding="utf-8") == (tweede / p.name).read_text(encoding="utf-8"), (
            f"{p.name} verandert bij elke run; dan is er een datum of een volgorde die niet "
            "vastligt."
        )
