"""De bestanden in uitkomsten/ horen bij de huidige regels en de huidige motor.

De test draait uitkomsten/maak.py naar een tijdelijke map en legt het resultaat naast wat in
uitkomsten/ staat. Verandert er iets aan de regels, de motor of de export, dan loopt deze test
vast met de zin die zegt wat je moet doen: uitkomsten/maak.py opnieuw draaien en de nieuwe
bestanden meecommitten.
"""

from __future__ import annotations

import json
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


def test_scherm_en_documenten_hebben_dezelfde_naslag() -> None:
    """Wat het scherm toont en wat in de documenten staat, komt uit hetzelfde bestand.

    Het scherm krijgt zijn uitkomst van de server; die roept motor.bereken aan, net als
    uitkomsten/maak.py. Gaat iemand de naslag op twee plekken bouwen, dan loopt die uit de
    pas en valt deze test om.
    """
    from motor.naslag import naslag

    van_de_server = naslag()
    for pad in sorted(UITKOMSTEN.glob("*.json")):
        in_document = json.loads(pad.read_text(encoding="utf-8"))["naslag"]
        assert in_document == van_de_server, (
            f"de naslag in {pad.name} is anders dan die het scherm toont: {OPNIEUW}"
        )
    assert {b["term"] for b in van_de_server["begrippen"]}, "geen begrippen in de naslag"
    assert {b["label"] for b in van_de_server["bronnen"]}, "geen bronnen in de naslag"


def test_server_geeft_dezelfde_naslag() -> None:
    """Zowel GET /api/naslag als de uitkomst uit de server geven precies dezelfde uitleg."""
    import importlib.util
    import threading
    import urllib.request

    from motor.naslag import naslag

    server_py = TEAM_DIR / "app" / "server.py"
    spec = importlib.util.spec_from_file_location("inkooptafel_server_naslag", server_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.Afhandelaar.log_message = lambda *a, **k: None
    server = mod.maak_server(0)
    draad = threading.Thread(target=server.serve_forever, daemon=True)
    draad.start()
    adres = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with urllib.request.urlopen(f"{adres}/api/naslag", timeout=10) as r:
            los = json.loads(r.read())
        verzoek = urllib.request.Request(
            f"{adres}/api/uitkomst",
            data=json.dumps({"naam": "proef", "antwoorden": {}, "scope": {}}).encode("utf-8"),
            method="POST", headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(verzoek, timeout=30) as r:
            uit_de_uitkomst = json.loads(r.read())["naslag"]
    finally:
        server.shutdown()
        server.server_close()
    assert los == naslag()
    assert uit_de_uitkomst == naslag()


def test_twee_keer_draaien_geeft_hetzelfde(vers: Path, tmp_path: Path) -> None:
    tweede = tmp_path / "nog-een-keer"
    _verse_map(tweede)
    for p in sorted(vers.iterdir()):
        assert p.read_text(encoding="utf-8") == (tweede / p.name).read_text(encoding="utf-8"), (
            f"{p.name} verandert bij elke run; dan is er een datum of een volgorde die niet "
            "vastligt."
        )
