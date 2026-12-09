"""Welke vraag opengaat na 'Volgende vraag', 'Vraag overslaan' of een overgenomen voorstel.

De fout (9 december): beantwoordde je de vragen door elkaar en sloot je de laatste open vraag,
dan ging de tool toch naar de volgende vraag, ook als die al beantwoord was. Bij elke klik weer
een vraag verder. Gewenst: alleen naar een vraag die nog open staat (eerst na deze, anders
ervoor). Is er geen meer, dan sluit de vraag (volgendeVraag geeft null).

De keuze staat in de functie volgendeVraag in app/static/variant-c.js. Die is zonder scherm te
draaien: de test haalt de functie uit het bestand en draait hem in Node.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

JS = Path(__file__).resolve().parent.parent / "app" / "static" / "variant-c.js"


def _functie() -> str:
    bron = JS.read_text(encoding="utf-8")
    m = re.search(r"^function volgendeVraag\(vragen, sleutel\) \{\n.*?^\}\n", bron, re.S | re.M)
    assert m, "volgendeVraag staat niet (meer) in variant-c.js"
    return m.group(0)


def volgende(beantwoord: str, hier: int):
    """beantwoord: één teken per vraag, 'x' = beantwoord, '.' = open. hier: 1-based."""
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is er niet")
    vragen = [{"sleutel": f"v{i + 1}", "beantwoord": c == "x"} for i, c in enumerate(beantwoord)]
    script = _functie() + (
        "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const a=JSON.parse(s);"
        "process.stdout.write(JSON.stringify(volgendeVraag(a.vragen,a.sleutel)))})")
    uit = subprocess.run([node, "-e", script], input=json.dumps({"vragen": vragen, "sleutel": f"v{hier}"}),
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(uit)


def test_gewoon_op_volgorde_naar_de_volgende_open_vraag():
    assert volgende("xx...", 2) == "v3"


def test_slaat_beantwoorde_vragen_erna_over():
    assert volgende("xx.xx.", 3) == "v6"


def test_alles_beantwoord_dan_sluit_de_vraag():
    """De fout van Josh: door elkaar beantwoord, de laatste open vraag (2) net beantwoord."""
    assert volgende("xxxxxx", 2) is None


def test_alles_beantwoord_ook_vanaf_de_laatste_vraag():
    assert volgende("xxxxxx", 6) is None


def test_open_vraag_ervoor_dan_terug_naar_die_vraag():
    """Niets meer open na deze vraag, wel ervoor: daarheen, niet naar een beantwoorde vraag."""
    assert volgende(".xxxxx", 4) == "v1"
    assert volgende("xx.xxx", 6) == "v3"


def test_nooit_naar_een_beantwoorde_vraag():
    for patroon in ("x.x.x", "..xxx", "xxx..", "x.xxx", "xxxx."):
        for hier in range(1, len(patroon) + 1):
            uit = volgende(patroon, hier)
            if uit is not None:
                assert patroon[int(uit[1:]) - 1] == ".", (patroon, hier, uit)


def test_een_overgeslagen_vraag_die_open_blijft_komt_niet_meteen_terug():
    """Overslaan zonder 'weet ik niet' laat de vraag open. Is dat de enige open vraag, dan sluit
    hij: anders zou 'Vraag overslaan' dezelfde vraag weer openen."""
    assert volgende("xx.xx", 3) is None
    assert volgende("x..xx", 3) == "v2"
