"""Alle testaankopen doorrekenen en als eisendocument opschrijven.

    python uitkomsten/maak.py              schrijft naar uitkomsten/
    python uitkomsten/maak.py --uit MAP    schrijft naar een andere map (gebruikt de test)

Per testaankoop in cases/ komen er twee bestanden: <naam>.json is de hele uitkomst van de
motor, <naam>.md is diezelfde uitkomst als leesbaar eisendocument. De Markdown wordt
geschreven door app/static/export.js via Node: precies dezelfde code als achter de knop
Exporteren in het scherm, zodat het document niet kan afwijken van wat een gebruiker krijgt.

Er staat geen datum in de bestanden. In meta.gegenereerd_op komt de vaste tekst
'gegenereerd met maak.py', zodat twee keer draaien hetzelfde oplevert en de bestanden
alleen veranderen als de regels of de motor veranderen.

Niets in dit script beslist iets over eisen. Het roept de motor aan en schrijft op.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
TEAM_DIR = HIER.parent  # submissions/JSHICT
if str(TEAM_DIR) not in sys.path:
    sys.path.insert(0, str(TEAM_DIR))

from motor import CASES_DIR, bereken  # noqa: E402
from motor.regels import laad_case  # noqa: E402

EXPORT_JS = TEAM_DIR / "app" / "static" / "export.js"
VASTE_DATUM = "met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert"

# Kleine getallen schrijven we voluit, zoals in een gewone tekst.
VOLUIT = {0: "geen", 1: "ene", 2: "twee", 3: "drie", 4: "vier", 5: "vijf", 6: "zes",
          7: "zeven", 8: "acht", 9: "negen", 10: "tien", 11: "elf", 12: "twaalf"}

# Het bruggetje naar export.js. Node krijgt drie paden mee en schrijft de Markdown weg.
NODE_CODE = (
    "const fs=require('fs');"
    "const api=require(process.argv[1]);"
    "const data=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
    "fs.writeFileSync(process.argv[3],api.maakMarkdown(data),'utf8');"
)


def schrijf(pad: Path, tekst: str) -> None:
    """Altijd met regeleindes van één teken, zodat Windows en Linux hetzelfde bestand geven."""
    if not tekst.endswith("\n"):
        tekst += "\n"
    pad.write_text(tekst, encoding="utf-8", newline="\n")


def uitkomst_van(case: Path) -> dict:
    u = bereken(laad_case(case))
    u["meta"]["gegenereerd_op"] = VASTE_DATUM
    return u


def naar_markdown(json_pad: Path, md_pad: Path) -> None:
    node = shutil.which("node")
    if not node:
        raise SystemExit(
            "Node is niet gevonden. De Markdown wordt door app/static/export.js geschreven, "
            "dezelfde code als in het scherm, en daar is Node voor nodig."
        )
    klaar = subprocess.run(
        [node, "-e", NODE_CODE, str(EXPORT_JS), str(json_pad), str(md_pad)],
        capture_output=True,
        text=True,
    )
    if klaar.returncode != 0:
        raise SystemExit(f"Node kon {json_pad.name} niet omzetten:\n{klaar.stderr.strip()}")
    # Node schrijft \n; op Windows de inhoud nog één keer door schrijf() halen is niet nodig,
    # maar we lezen hem wel terug om zeker te weten dat er iets in staat.
    if not md_pad.read_text(encoding="utf-8").strip():
        raise SystemExit(f"{md_pad.name} is leeg gebleven.")


def plaats(u: dict) -> dict[str, str]:
    """Per eis-ID waar hij staat: in het bestek, op de actielijst of bij controleren."""
    waar = {"eisen": "bestek", "actielijst": "actielijst", "controleren": "controleren"}
    return {e["id"]: waar[k] for k in waar for e in u[k]}


def verschillen(links: dict, rechts: dict) -> list[dict]:
    """Eisen die links meetellen en rechts zijn weggelaten, met de reden uit rechts."""
    weg_rechts = {w["id"]: w for w in rechts["weggelaten"]}
    uit = []
    for eis_id, waar in sorted(plaats(links).items()):
        if eis_id in weg_rechts:
            w = weg_rechts[eis_id]
            uit.append({"id": eis_id, "titel": w["titel"], "waar": waar,
                        "soort": w["soort"], "reden": w["reden"]})
    return uit


def leesmij(uitkomsten: dict[str, dict]) -> str:
    r = [
        "# Uitkomsten van de acht testaankopen",
        "",
        "Opnieuw maken: `python uitkomsten/maak.py` vanuit `submissions/JSHICT` "
        "(Node is nodig voor de Markdown).",
        "",
        "Elke rij is één doorgerekende aankoop uit `cases/`. *Bestek* is wat als eis in de "
        "aanbesteding komt, *actielijst* wat de opdrachtgever zelf regelt, *controleren* wat "
        "open blijft tot een vraag beantwoord is. *Weggelaten* staat uitgesplitst: door het "
        "SEAL-niveau, of doordat de eis niet over deze aankoop gaat.",
        "",
        "| Aankoop | Niveau | Bestek | Actielijst | Controleren | Weg door niveau | "
        "Weg door scope | Bestanden |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for naam, u in uitkomsten.items():
        t = u["tellers"]
        kort = (u.get("aanschaf") or {}).get("kort") or naam
        r.append(
            f"| {kort} | {u['niveau']['seal']} | {t['eisen']} | {t['actielijst']} | "
            f"{t['controleren']} | {t['weggelaten_niveau']} | {t['weggelaten_scope']} | "
            f"[{naam}.md]({naam}.md) · [json]({naam}.json) |"
        )
    r.append("")
    r.append("De bibliotheek telt " + str(next(iter(uitkomsten.values()))["tellers"]["bibliotheek"]) +
             " eisen; bestek, actielijst, controleren en weggelaten tellen samen altijd tot dat "
             "aantal op.")
    r.append("")

    a_naam, b_naam = "bag-purmerend-seal3", "ggd-forensisch"
    a, b = uitkomsten[a_naam], uitkomsten[b_naam]
    heen = verschillen(b, a)   # GGD telt mee, BAG laat weg
    terug = verschillen(a, b)  # BAG telt mee, GGD laat weg
    totaal = len(heen) + len(terug)
    r.append(f"## De {VOLUIT.get(totaal, totaal)} verschillen tussen de BAG-applicatie "
             "en de forensische applicatie")
    r.append("")
    r.append(
        f"Allebei komen ze uit op {a['niveau']['seal']}, dus het niveau laat ze niet verschillen. "
        "Wat ze wel verschillend maakt, is de scope: bij de BAG is beantwoord dat er geen "
        "bijzondere gegevens in zitten en dat het proces niet kritiek is; bij de forensische "
        "applicatie is dat nog niet beantwoord, en dan blijft een eis staan tot iemand het "
        "uitzoekt. Daardoor vallen deze eisen bij de BAG weg en bij de GGD niet."
    )
    r.append("")
    if not heen:
        r.append("Geen verschillen in deze richting.")
    for v in heen:
        r.append(f"- **{v['id']} — {v['titel']}**  ")
        r.append(f"  Bij de forensische applicatie: {v['waar']}. "
                 f"Bij de BAG weggelaten ({v['soort']}): {v['reden']}")
    r.append("")
    twijfel = [c for c in a["controleren"] if c.get("twijfel")]
    if twijfel:
        r.append("Bij de BAG zijn er ook twijfelgevallen. Daar klopt een deel van de voorwaarde "
                 "niet, maar dat deel rust op een bron die zegt dat de maatregel niet voor iedere "
                 "dienst geldt. Zulke eisen vallen niet weg; ze staan bij controleren "
                 "(`bij_twijfel` in `regels/voorwaarden.yaml`):")
        r.append("")
        for c in twijfel:
            r.append(f"- **{c['id']} — {c['titel']}**  ")
            r.append(f"  Bij de forensische applicatie: {plaats(b).get(c['id'], 'weggelaten')}. "
                     f"Bij de BAG controleren: {c['reden']}")
        r.append("")
    if terug:
        r.append("Andersom, eisen die bij de BAG wel meetellen en bij de GGD wegvallen:")
        r.append("")
        for v in terug:
            r.append(f"- **{v['id']} — {v['titel']}**  ")
            r.append(f"  Bij de BAG: {v['waar']}. "
                     f"Bij de forensische applicatie weggelaten ({v['soort']}): {v['reden']}")
    else:
        r.append("Andersom is er geen enkel verschil: er is geen eis die bij de BAG meetelt en "
                 "bij de forensische applicatie wegvalt.")
    r.append("")
    r.append("---")
    r.append("")
    r.append("De eis-ID's, titels, teksten en bronnen komen uit `data/svb-maatregelen.yaml` en "
             "`submissions/JSHICT/regels/extra-eisen.yaml`. De keuzes komen uit de regels in "
             "`submissions/JSHICT/regels/`; geen eis is door een taalmodel gekozen.")
    return "\n".join(r)


def maak(uit_map: Path) -> int:
    uit_map.mkdir(parents=True, exist_ok=True)
    uitkomsten: dict[str, dict] = {}
    for case in sorted(CASES_DIR.glob("*.yaml")):
        u = uitkomst_van(case)
        uitkomsten[case.stem] = u
        json_pad = uit_map / f"{case.stem}.json"
        schrijf(json_pad, json.dumps(u, ensure_ascii=False, indent=2))
        naar_markdown(json_pad, uit_map / f"{case.stem}.md")
        t = u["tellers"]
        print(f"{case.stem:46} {u['niveau']['seal']:7} bestek {t['eisen']:>3} · "
              f"actielijst {t['actielijst']:>3} · controleren {t['controleren']:>3}")
    schrijf(uit_map / "LEESMIJ.md", leesmij(uitkomsten))
    print(f"{len(uitkomsten)} aankopen geschreven naar {uit_map}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="python uitkomsten/maak.py",
                                 description="Alle testaankopen doorrekenen en opschrijven.")
    ap.add_argument("--uit", type=Path, default=HIER, help="map om naartoe te schrijven")
    return maak(ap.parse_args(argv).uit)


if __name__ == "__main__":
    raise SystemExit(main())
