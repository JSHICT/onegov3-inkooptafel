"""Het lokale logboek als database: elke AI-aanroep, wat eruit kwam, en wat de inkoper ermee deed.

Het bestand is logboek/inkooptafel.sqlite, naast de JSONL-logboeken. Het staat alleen op deze
computer en gaat niet mee in git (zie .gitignore). Leegmaken: zet de server stil en verwijder het
bestand; bij de volgende aanroep maakt de tool een nieuwe, lege database.

Zes tabellen, plus 'schema' met het versienummer:

  aanroep     één regel per aanroep van een taalmodel (soort 'voorstel' of 'uitleg'), met model,
              status, duur, tokens, energie, CO2 en kosten. Bij een voorstel ook de omschrijving
              die de inkoper typte (dat is wat naar het model ging).
  voorstel    de voorstellen die door de controle kwamen: vraag, waarde, reden, citaat.
  weggegooid  de voorstellen die de controle weggooide, met de reden.
  keuze       wat de inkoper met een voorstel deed: overgenomen, aangepast of genegeerd.
  aanvraag    een opgeslagen aanvraag aan leveranciers: naam, organisatie, de invoer van de aankoop,
              het niveau en de bestekeisen zoals ze waren bij het opslaan (motor/leverancier.py).
  leverancier_antwoord  het ingevulde bestand van één leverancier bij een aanvraag: per eis
              voldoet, toelichting en bewijs, plus de fouten bij het inlezen.

Schemaversie 2 (opdracht 60) voegt aanvraag en leverancier_antwoord toe. Een database van versie 1
wordt bij het openen bijgewerkt: de nieuwe tabellen komen erbij, de oude gegevens blijven staan.

Fail-soft, niet fail-stil: bewaar_aanroep() laat een aanroep nooit mislukken door een fout in de
database. De fout komt wel in het terminalvenster. Het JSONL-logboek blijft daarnaast bestaan.

Kosten: GreenPT stuurt geen prijs mee. De motor rekent kosten_eur uit met de prijzen per model in
regels/ai.yaml (euro per miljoen tokens in en uit). Geen prijs of geen tokens: leeg. Nepmodel: 0.

Eén keer de JSONL-logboeken inladen (dubbele regels worden overgeslagen; kosten worden aangevuld):

    python -m motor.database --importeer
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import REGELS_DIR, TEAM_DIR

BESTANDSNAAM = "inkooptafel.sqlite"
LOGMAP = TEAM_DIR / "logboek"
SCHEMA_VERSIE = 2
ACTIES = ("overgenomen", "aangepast", "genegeerd")
SOORTEN = ("voorstel", "uitleg")

SCHEMA = """
CREATE TABLE IF NOT EXISTS schema (versie INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS aanroep (
    id                 INTEGER PRIMARY KEY,
    tijd               TEXT NOT NULL,
    soort              TEXT NOT NULL CHECK (soort IN ('voorstel', 'uitleg')),
    model              TEXT,
    aanbieder          TEXT,
    nepmodel           INTEGER NOT NULL DEFAULT 0,
    omschrijving       TEXT,
    case_naam          TEXT,
    aantal_voorstellen INTEGER,
    aantal_weggegooid  INTEGER,
    status             TEXT NOT NULL,
    reden              TEXT,
    duur_ms            INTEGER,
    tokens_in          INTEGER,
    tokens_uit         INTEGER,
    energie_wh         REAL,
    co2_gram           REAL,
    kosten_eur         REAL,
    sleutel            TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS voorstel (
    id         INTEGER PRIMARY KEY,
    aanroep_id INTEGER NOT NULL REFERENCES aanroep(id),
    vraag      TEXT NOT NULL,
    waarde     TEXT NOT NULL,
    reden      TEXT,
    citaat     TEXT
);
CREATE TABLE IF NOT EXISTS weggegooid (
    id         INTEGER PRIMARY KEY,
    aanroep_id INTEGER NOT NULL REFERENCES aanroep(id),
    vraag      TEXT,
    reden      TEXT
);
CREATE TABLE IF NOT EXISTS keuze (
    id          INTEGER PRIMARY KEY,
    voorstel_id INTEGER NOT NULL REFERENCES voorstel(id),
    tijd        TEXT NOT NULL,
    actie       TEXT NOT NULL CHECK (actie IN ('overgenomen', 'aangepast', 'genegeerd')),
    eind_waarde TEXT
);
CREATE TABLE IF NOT EXISTS aanvraag (
    id          INTEGER PRIMARY KEY,
    tijd        TEXT NOT NULL,
    naam        TEXT NOT NULL,
    organisatie TEXT,
    niveau      TEXT NOT NULL,
    invoer      TEXT NOT NULL,   -- JSON: de body van /api/uitkomst
    rijen       TEXT NOT NULL,   -- JSON: de bestekeisen bij het opslaan (de vragenlijst)
    aantallen   TEXT NOT NULL    -- JSON: in_bestek, zelf_regelen, controleren, weggelaten
);
CREATE TABLE IF NOT EXISTS leverancier_antwoord (
    id          INTEGER PRIMARY KEY,
    aanvraag_id INTEGER NOT NULL REFERENCES aanvraag(id),
    naam        TEXT NOT NULL,
    tijd        TEXT NOT NULL,
    antwoorden  TEXT NOT NULL,   -- JSON: {eis: {voldoet, toelichting, bewijs}}
    fouten      TEXT NOT NULL    -- JSON: [{regel, reden}]
);
"""


class OngeldigeKeuze(ValueError):
    pass


def pad_in(logmap: Path | None = None) -> Path:
    return Path(logmap or LOGMAP) / BESTANDSNAAM


def verbind(pad: Path) -> sqlite3.Connection:
    """Open (en maak zo nodig) de database.

    Een oudere schemaversie wordt bijgewerkt (CREATE TABLE IF NOT EXISTS heeft de nieuwe tabellen
    dan al gemaakt). Een nieuwere versie weigert de tool: die kent hij niet.
    """
    pad.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(pad, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    rij = db.execute("SELECT versie FROM schema").fetchone()
    if rij is None:
        db.execute("INSERT INTO schema (versie) VALUES (?)", (SCHEMA_VERSIE,))
        db.commit()
    elif rij["versie"] < SCHEMA_VERSIE:
        db.execute("UPDATE schema SET versie = ?", (SCHEMA_VERSIE,))
        db.commit()
    elif rij["versie"] > SCHEMA_VERSIE:
        db.close()
        raise RuntimeError(f"{pad.name} heeft schemaversie {rij['versie']}, deze tool kent {SCHEMA_VERSIE}")
    return db


def prijzen() -> dict:
    """Euro per miljoen tokens per model, uit regels/ai.yaml (blok 'prijzen'). Leeg als het ontbreekt."""
    with open(REGELS_DIR / "ai.yaml", encoding="utf-8") as f:
        blok = (yaml.safe_load(f) or {}).get("prijzen") or {}
    return blok.get("modellen") or {}


def kosten(model: str | None, nepmodel: bool, tokens_in: int | None, tokens_uit: int | None,
           tabel: dict | None = None) -> float | None:
    """De kosten van één aanroep in euro, of None als dat niet te zeggen is.

    Het nepmodel kost altijd 0 (het roept niets aan). Zonder prijs voor het model, of zonder
    tokens, is het None: liever leeg dan een verzonnen bedrag.
    """
    if nepmodel:
        return 0.0
    prijs = (prijzen() if tabel is None else tabel).get(model or "")
    if not prijs or tokens_in is None or tokens_uit is None:
        return None
    return (tokens_in * prijs["in"] + tokens_uit * prijs["uit"]) / 1_000_000


def sleutel_van(regel: dict) -> str:
    """Dezelfde sleutel voor een live aanroep en voor dezelfde regel uit het JSONL-logboek."""
    tekst = json.dumps(regel, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()


def _getal(x, soort):
    return x if isinstance(x, soort) and not isinstance(x, bool) else None


def gegevens_uit_regel(soort: str, regel: dict) -> dict:
    """Haal uit een logregel (dezelfde dict die naar JSONL gaat) wat in 'aanroep' komt."""
    controle = regel.get("controle") or {}
    impact = regel.get("impact") or {}
    usage = regel.get("usage") or {}
    if controle.get("geslaagd") is True:
        status = "ok"
    elif str(controle.get("reden") or "").startswith("niet bereikbaar"):
        status = "niet_bereikbaar"
    else:
        status = "afgekeurd"
    goed = controle.get("goedgekeurd") or []
    weg = controle.get("weggegooid") or []
    invoer = regel.get("invoer") if isinstance(regel.get("invoer"), dict) else {}
    return {
        "tijd": regel.get("tijd") or datetime.now().astimezone().isoformat(timespec="seconds"),
        "soort": soort,
        "model": regel.get("model"),
        "aanbieder": regel.get("aanbieder") or (None if regel.get("nepmodel") else "GreenPT"),
        "nepmodel": 1 if regel.get("nepmodel") else 0,
        "omschrijving": regel.get("omschrijving") if soort == "voorstel" else None,
        "case_naam": regel.get("case_naam") or invoer.get("naam"),
        "aantal_voorstellen": len(goed) if soort == "voorstel" else None,
        "aantal_weggegooid": len(weg) if soort == "voorstel" else None,
        "status": status,
        "reden": None if status == "ok" else controle.get("reden"),
        "duur_ms": _getal(impact.get("duur_ms"), int),
        "tokens_in": _getal(impact.get("tokens_in"), int) or _getal(usage.get("prompt_tokens"), int),
        "tokens_uit": _getal(impact.get("tokens_uit"), int) or _getal(usage.get("completion_tokens"), int),
        "energie_wh": _getal(impact.get("energie_wh"), (int, float)),
        "co2_gram": _getal(impact.get("co2_gram"), (int, float)),
        # GreenPT geeft geen prijs per aanroep mee; schrijf_aanroep() rekent het uit met de
        # prijzen in regels/ai.yaml.
        "kosten_eur": _getal(regel.get("kosten_eur"), (int, float)),
    }, goed, weg


def schrijf_aanroep(db: sqlite3.Connection, soort: str, regel: dict,
                    extra: dict | None = None, keer: int | None = None) -> tuple[int | None, list[int]]:
    """Schrijf één aanroep met zijn voorstellen. Geeft (aanroep_id, voorstel_ids).

    Staat dezelfde regel er al (zelfde sleutel), dan wordt niets dubbel geschreven en is het
    resultaat (None, []).
    keer: bij een import de hoeveelste gelijke regel in het bestand dit is (1, 2, ...). Bij een live
    aanroep (None) neemt de motor het eerste vrije volgnummer: twee gelijke aanroepen in dezelfde
    seconde zijn dan toch twee regels, en een latere import schrijft ze niet dubbel.
    extra: velden van 'aanroep' die niet in de logregel staan (duur en impact bij een uitleg,
    de naam van de aankoop). Ze tellen niet mee voor de sleutel.
    """
    if soort not in SOORTEN:
        raise ValueError(f"onbekende soort {soort!r}")
    velden, goed, weg = gegevens_uit_regel(soort, regel)
    velden.update({k: v for k, v in (extra or {}).items() if k in velden and v is not None})
    if velden["kosten_eur"] is None:
        velden["kosten_eur"] = kosten(velden["model"], bool(velden["nepmodel"]),
                                      velden["tokens_in"], velden["tokens_uit"])
    basis = sleutel_van(regel)
    velden["sleutel"] = basis
    namen = ", ".join(velden)
    plekken = ", ".join("?" for _ in velden)
    with db:
        n = keer or 1
        while True:
            velden["sleutel"] = basis if n == 1 else f"{basis}#{n}"
            cur = db.execute(f"INSERT OR IGNORE INTO aanroep ({namen}) VALUES ({plekken})", tuple(velden.values()))
            if cur.rowcount or keer is not None:
                break
            n += 1
        if cur.rowcount == 0:
            return None, []
        aanroep_id = cur.lastrowid
        ids = []
        for v in goed:
            c = db.execute("INSERT INTO voorstel (aanroep_id, vraag, waarde, reden, citaat) VALUES (?, ?, ?, ?, ?)",
                           (aanroep_id, v.get("vraag"), v.get("waarde"), v.get("reden"), v.get("citaat")))
            ids.append(c.lastrowid)
        for w in weg:
            db.execute("INSERT INTO weggegooid (aanroep_id, vraag, reden) VALUES (?, ?, ?)",
                       (aanroep_id, w.get("vraag"), w.get("reden")))
    return aanroep_id, ids


def bewaar_aanroep(soort: str, regel: dict, logmap: Path | None = None,
                   extra: dict | None = None) -> tuple[int | None, list[int]]:
    """Fail-soft: schrijf naar de database, en meld een fout in de terminal in plaats van te breken."""
    try:
        db = verbind(pad_in(logmap))
        try:
            return schrijf_aanroep(db, soort, regel, extra)
        finally:
            db.close()
    except Exception as fout:  # noqa: BLE001 - de aanroep zelf mag hier nooit door mislukken
        print(f"LET OP: de aanroep is niet in de logboek-database gezet ({type(fout).__name__}: {fout}). "
              "Het JSONL-logboek is wel geschreven.", file=sys.stderr)
        return None, []


def schrijf_keuze(invoer, logmap: Path | None = None, nu: datetime | None = None,
                  waarden_per_vraag: dict[str, list[str]] | None = None) -> dict:
    """Leg vast wat de inkoper met een voorstel deed. OngeldigeKeuze bij foute invoer.

    invoer: {voorstel_id, actie: overgenomen|aangepast|genegeerd, eind_waarde}
      overgenomen  eind_waarde mag weg; anders moet hij gelijk zijn aan het voorstel
      aangepast    eind_waarde is verplicht, een toegestane waarde, en anders dan het voorstel
      genegeerd    eind_waarde mag weg (null) of de waarde die de inkoper zelf koos
    """
    if not isinstance(invoer, dict):
        raise OngeldigeKeuze("stuur een JSON-object met voorstel_id, actie en eind_waarde")
    onbekend = set(invoer) - {"voorstel_id", "actie", "eind_waarde"}
    if onbekend:
        raise OngeldigeKeuze(f"onbekend veld: {', '.join(sorted(onbekend))}")
    vid, actie, eind = invoer.get("voorstel_id"), invoer.get("actie"), invoer.get("eind_waarde")
    if isinstance(vid, bool) or not isinstance(vid, int) or vid <= 0:
        raise OngeldigeKeuze("voorstel_id moet het id van een voorstel zijn (een heel getal)")
    if actie not in ACTIES:
        raise OngeldigeKeuze(f"actie moet een van {', '.join(ACTIES)} zijn")
    if eind is not None and (not isinstance(eind, str) or not eind.strip()):
        raise OngeldigeKeuze("eind_waarde moet tekst zijn, of null")
    eind = eind.strip().lower() if isinstance(eind, str) else None

    pad = pad_in(logmap)
    if not pad.is_file():
        raise OngeldigeKeuze(f"voorstel {vid} bestaat niet (er is nog geen logboek-database)")
    db = verbind(pad)
    try:
        rij = db.execute("SELECT vraag, waarde FROM voorstel WHERE id = ?", (vid,)).fetchone()
        if rij is None:
            raise OngeldigeKeuze(f"voorstel {vid} bestaat niet")
        toegestaan = (waarden_per_vraag or {}).get(rij["vraag"])
        if eind is not None and toegestaan and eind not in toegestaan:
            raise OngeldigeKeuze(f"eind_waarde {eind!r} mag niet bij de vraag {rij['vraag']}; "
                                 f"kies uit {', '.join(toegestaan)}")
        if actie == "overgenomen":
            if eind is not None and eind != rij["waarde"]:
                raise OngeldigeKeuze("bij 'overgenomen' is de eind_waarde het voorstel zelf; "
                                     "is het iets anders, stuur dan 'aangepast'")
            eind = rij["waarde"]
        elif actie == "aangepast":
            if eind is None:
                raise OngeldigeKeuze("bij 'aangepast' hoort een eind_waarde")
            if eind == rij["waarde"]:
                raise OngeldigeKeuze("de eind_waarde is gelijk aan het voorstel; stuur dan 'overgenomen'")
        tijd = (nu or datetime.now().astimezone()).isoformat(timespec="seconds")
        with db:
            cur = db.execute("INSERT INTO keuze (voorstel_id, tijd, actie, eind_waarde) VALUES (?, ?, ?, ?)",
                             (vid, tijd, actie, eind))
        return {"keuze_id": cur.lastrowid, "voorstel_id": vid, "actie": actie, "eind_waarde": eind,
                "tijd": tijd}
    finally:
        db.close()


def importeer(logmap: Path | None = None, bestanden: list[Path] | None = None) -> dict:
    """Laad JSONL-logboeken in de database. Een regel die er al staat, wordt overgeslagen."""
    logmap = Path(logmap or LOGMAP)
    if bestanden is None:
        bestanden = sorted(logmap.glob("voorstel-*.jsonl")) + sorted(logmap.glob("greenpt-*.jsonl"))
    telling = {"gelezen": 0, "nieuw": 0, "al_aanwezig": 0, "onleesbaar": 0, "kosten_aangevuld": 0}
    db = verbind(pad_in(logmap))
    try:
        for bestand in bestanden:
            soort = "voorstel" if bestand.name.startswith("voorstel-") else "uitleg"
            gezien: dict[str, int] = {}
            for regel_tekst in bestand.read_text(encoding="utf-8").splitlines():
                if not regel_tekst.strip():
                    continue
                telling["gelezen"] += 1
                try:
                    regel = json.loads(regel_tekst)
                except json.JSONDecodeError:
                    telling["onleesbaar"] += 1
                    continue
                s = sleutel_van(regel)
                gezien[s] = gezien.get(s, 0) + 1
                aanroep_id, _ = schrijf_aanroep(db, soort, regel, keer=gezien[s])
                telling["nieuw" if aanroep_id else "al_aanwezig"] += 1
        telling["kosten_aangevuld"] = vul_kosten_aan(db)
    finally:
        db.close()
    return telling


def vul_kosten_aan(db: sqlite3.Connection) -> int:
    """Reken kosten uit voor regels die er al stonden zonder kosten (bijvoorbeeld van vóór de prijzen)."""
    tabel = prijzen()
    n = 0
    with db:
        for r in db.execute("SELECT id, model, nepmodel, tokens_in, tokens_uit FROM aanroep "
                            "WHERE kosten_eur IS NULL").fetchall():
            eur = kosten(r["model"], bool(r["nepmodel"]), r["tokens_in"], r["tokens_uit"], tabel)
            if eur is not None:
                db.execute("UPDATE aanroep SET kosten_eur = ? WHERE id = ?", (eur, r["id"]))
                n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Het logboek van AI-aanroepen als lokale database.")
    ap.add_argument("--importeer", action="store_true",
                    help="laad logboek/voorstel-*.jsonl en greenpt-*.jsonl in de database")
    ap.add_argument("--logmap", type=Path, default=None, help="andere map dan logboek/")
    args = ap.parse_args(argv)
    if not args.importeer:
        ap.print_help()
        return 0
    telling = importeer(args.logmap)
    print(f"{telling['gelezen']} regels gelezen: {telling['nieuw']} nieuw, {telling['al_aanwezig']} stonden er al, "
          f"{telling['onleesbaar']} onleesbaar; kosten aangevuld bij {telling['kosten_aangevuld']}. "
          f"Database: {pad_in(args.logmap)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
