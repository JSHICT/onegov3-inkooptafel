"""Een overzicht in Markdown van de logboek-database: wat deden de AI-aanroepen, en wat deed de inkoper?

    python -m motor.analyse                      # naar het scherm
    python -m motor.analyse --uit overzicht.md   # naar een bestand
    python -m motor.analyse --logmap andere/map  # een andere database dan logboek/inkooptafel.sqlite

Het overzicht noemt nooit de omschrijvingen die inkopers typten: alleen tellingen, vragen,
redenen van de controle, en energie, CO2, kosten en duur per model.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from . import database


def _getal(x, cijfers: int = 0) -> str:
    if x is None:
        return "onbekend"
    if cijfers == 0:
        return f"{round(x):,}".replace(",", ".")
    return f"{x:,.{cijfers}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def _euro(eur: float | None) -> str:
    """'€ 0,0058 (0,5800 cent)': euro en cent, allebei op 4 decimalen."""
    return f"€ {_getal(eur, 4)} ({_getal(eur * 100, 4)} cent)"


def _procent(deel: int, totaal: int) -> str:
    return f"{round(100 * deel / totaal)}%" if totaal else "-"


def _tabel(kop: list[str], rijen: list[list]) -> list[str]:
    uit = ["| " + " | ".join(kop) + " |", "|" + "|".join("---" for _ in kop) + "|"]
    uit += ["| " + " | ".join(str(c) for c in r) + " |" for r in rijen]
    return uit


def overzicht(db: sqlite3.Connection, nu: datetime | None = None) -> str:
    nu = nu or datetime.now().astimezone()
    r: list[str] = ["# Analyse van het AI-logboek", "",
                    f"Gemaakt op {nu:%d-%m-%Y %H:%M} uit de lokale logboek-database. "
                    "Zonder de omschrijvingen die inkopers typten.", ""]

    # ---- tellingen
    per_soort = db.execute("""
        SELECT soort, nepmodel, COUNT(*) AS n,
               SUM(status = 'ok') AS ok, SUM(status = 'afgekeurd') AS afgekeurd,
               SUM(status = 'niet_bereikbaar') AS weg
        FROM aanroep GROUP BY soort, nepmodel ORDER BY soort, nepmodel""").fetchall()
    n_voorstel = db.execute("SELECT COUNT(*) FROM voorstel").fetchone()[0]
    n_weg = db.execute("SELECT COUNT(*) FROM weggegooid").fetchone()[0]
    n_keuze = db.execute("SELECT COUNT(*) FROM keuze").fetchone()[0]
    r += ["## Aantallen", ""]
    r += _tabel(["Soort", "Model", "Aanroepen", "Goedgekeurd", "Afgekeurd", "Niet bereikbaar"],
                [[s["soort"], "nepmodel" if s["nepmodel"] else "echt model", s["n"], s["ok"] or 0,
                  s["afgekeurd"] or 0, s["weg"] or 0] for s in per_soort])
    r += ["", f"Voorstellen die door de controle kwamen: **{n_voorstel}**. Weggegooid door de controle: "
          f"**{n_weg}**. Keuzes van inkopers vastgelegd: **{n_keuze}**.", ""]

    # ---- wat de inkoper deed, per vraag
    per_vraag = db.execute("""
        SELECT v.vraag,
               COUNT(DISTINCT v.id) AS voorstellen,
               COUNT(k.id) AS keuzes,
               SUM(k.actie = 'overgenomen') AS over,
               SUM(k.actie = 'aangepast') AS aan,
               SUM(k.actie = 'genegeerd') AS neg
        FROM voorstel v LEFT JOIN laatste_keuze k ON k.voorstel_id = v.id
        GROUP BY v.vraag ORDER BY v.vraag""").fetchall()
    r += ["## Wat de inkoper met de voorstellen deed, per vraag", "",
          "Telt per voorstel de laatste keuze. Een voorstel zonder keuze is nog niet beoordeeld, of het "
          "scherm stuurde de keuze (nog) niet.", ""]
    if per_vraag:
        r += _tabel(["Vraag", "Voorstellen", "Met keuze", "Overgenomen", "Aangepast", "Genegeerd"],
                    [[v["vraag"], v["voorstellen"], v["keuzes"], _procent(v["over"] or 0, v["keuzes"]),
                      _procent(v["aan"] or 0, v["keuzes"]), _procent(v["neg"] or 0, v["keuzes"])]
                     for v in per_vraag])
    else:
        r.append("Nog geen voorstellen.")
    r.append("")

    # ---- vaakst aangepast
    aangepast = db.execute("""
        SELECT v.vraag, COUNT(*) AS n,
               GROUP_CONCAT(v.waarde || ' -> ' || k.eind_waarde, '; ') AS wissels
        FROM laatste_keuze k JOIN voorstel v ON v.id = k.voorstel_id
        WHERE k.actie = 'aangepast' GROUP BY v.vraag ORDER BY n DESC, v.vraag LIMIT 10""").fetchall()
    r += ["## Vaakst aangepast (daar moet de prompt beter)", ""]
    if aangepast:
        r += _tabel(["Vraag", "Keer aangepast", "Voorstel -> eindwaarde"],
                    [[a["vraag"], a["n"], a["wissels"]] for a in aangepast])
    else:
        r.append("Nog geen enkel voorstel is aangepast.")
    r.append("")

    # ---- redenen van de controle
    redenen = db.execute("""
        SELECT reden, COUNT(*) AS n FROM weggegooid GROUP BY reden ORDER BY n DESC, reden""").fetchall()
    afgekeurd = db.execute("""
        SELECT soort, reden, COUNT(*) AS n FROM aanroep WHERE status != 'ok'
        GROUP BY soort, reden ORDER BY n DESC, reden""").fetchall()
    r += ["## Waarom de controle iets weggooide", "", "Losse voorstellen die weggegooid werden:", ""]
    r += _tabel(["Reden", "Aantal"], [[x["reden"], x["n"]] for x in redenen]) if redenen else ["Geen."]
    r += ["", "Hele antwoorden die werden afgekeurd of niet aankwamen:", ""]
    r += (_tabel(["Soort", "Reden", "Aantal"], [[x["soort"], x["reden"] or "onbekend", x["n"]] for x in afgekeurd])
          if afgekeurd else ["Geen."])
    r.append("")

    # ---- per model
    per_model = db.execute("""
        SELECT model, nepmodel, COUNT(*) AS n,
               SUM(energie_wh) AS wh, SUM(co2_gram) AS co2, SUM(kosten_eur) AS eur,
               COUNT(energie_wh) AS n_wh, COUNT(kosten_eur) AS n_eur,
               AVG(duur_ms) AS duur, COUNT(duur_ms) AS n_duur, SUM(tokens_in) AS tin, SUM(tokens_uit) AS tuit
        FROM aanroep GROUP BY model, nepmodel ORDER BY nepmodel, model""").fetchall()
    r += ["## Energie, CO₂, kosten en duur per model", ""]
    r += _tabel(["Model", "Aanroepen", "Tokens in / uit", "Energie (Wh)", "CO₂ (gram)", "Kosten (euro)",
                 "Gemiddelde duur (ms)"],
                [[(m["model"] or "onbekend") + (" (nep)" if m["nepmodel"] and "nep" not in (m["model"] or "") else ""),
                  m["n"],
                  f"{_getal(m['tin'])} / {_getal(m['tuit'])}",
                  f"{_getal(m['wh'], 4)} ({m['n_wh']} van {m['n']} gemeten)",
                  _getal(m["co2"], 5), _kosten_cel(m),
                  f"{_getal(m['duur'])} ({m['n_duur']} van {m['n']} gemeten)"] for m in per_model])
    totaal = db.execute("SELECT SUM(kosten_eur), COUNT(kosten_eur), COUNT(*) FROM aanroep").fetchone()
    zonder = [m["model"] or "onbekend" for m in per_model if m["n_eur"] < m["n"]]
    r += ["", f"**Totale kosten: {_euro(totaal[0] or 0.0)}**, over {totaal[1]} van {totaal[2]} aanroepen"
          + (f"; {totaal[2] - totaal[1]} zonder bedrag, omdat het logboek geen tokens heeft of er geen prijs "
             f"is ({', '.join(zonder)})." if zonder else ".")]
    r += ["", "Energie en CO₂ komen uit het impactblok dat GreenPT bij elk antwoord meestuurt "
          "(motor/voorstel/impact.py). Bij het nepmodel zijn het vaste voorbeeldwaarden, geen meting. "
          "Kosten: tokens maal de prijs per model uit regels/ai.yaml (GreenPT, docs.greenpt.ai/model-cards, "
          "gelezen op 9 december 2026); GreenPT stuurt zelf geen prijs mee. Het nepmodel kost 0. "
          "Oudere uitleg-aanroepen hebben geen duur en geen impact in het logboek; die tellen voor "
          "die kolommen niet mee.", ""]
    return "\n".join(r)


def _kosten_cel(m) -> str:
    model = m["model"] or "onbekend"
    if not m["n_eur"]:
        return f"geen prijs bekend voor {model}"
    tekst = _euro(m["eur"])
    if m["n_eur"] < m["n"]:
        tekst += f" ({m['n_eur']} van {m['n']} met bedrag)"
    return tekst


def _met_laatste_keuze(db: sqlite3.Connection) -> None:
    # Een inkoper kan van gedachten veranderen: per voorstel telt de laatste keuze.
    db.execute("""CREATE TEMP VIEW IF NOT EXISTS laatste_keuze AS
        SELECT k.* FROM keuze k
        WHERE k.id = (SELECT MAX(k2.id) FROM keuze k2 WHERE k2.voorstel_id = k.voorstel_id)""")


def maak(logmap: Path | None = None, nu: datetime | None = None) -> str:
    pad = database.pad_in(logmap)
    if not pad.is_file():
        return f"# Analyse van het AI-logboek\n\nEr is nog geen database ({pad.name}). Gebruik eerst de " \
               "voorstellen of de uitleg, of laad de JSONL-logboeken: python -m motor.database --importeer\n"
    db = database.verbind(pad)
    try:
        _met_laatste_keuze(db)
        return overzicht(db, nu)
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Overzicht van de logboek-database in Markdown.")
    ap.add_argument("--uit", type=Path, default=None, help="schrijf naar dit bestand in plaats van het scherm")
    ap.add_argument("--logmap", type=Path, default=None, help="andere map dan logboek/")
    args = ap.parse_args(argv)
    tekst = maak(args.logmap)
    if args.uit:
        args.uit.write_text(tekst, encoding="utf-8", newline="\n")
        print(f"Geschreven naar {args.uit}")
    else:
        print(tekst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
