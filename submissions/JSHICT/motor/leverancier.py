"""Leveranciers: een vragenlijst uit de uitkomst, hun ingevulde bestand inlezen, en vergelijken.

GEEN AI en GEEN score. De tool telt alleen, met de vaste regels uit regels/vergelijken.yaml. Welke
leverancier past, beslist de mens (criterium M4). Het contract met het scherm staat in
app/LEESMIJ.md, sectie 'Leveranciers: vragenlijst en vergelijken'.

  vragenlijst(invoer)        de bestekeisen (alleen 'eisen' uit de uitkomst) als vragenlijst
  maak_csv(lijst)            dezelfde lijst als CSV: UTF-8 met BOM, ';', voldoet/toelichting/bewijs leeg
  lees_csv(tekst, eis_ids)   een ingevuld bestand inlezen, met een fout per regel die niet klopt
  bewaar_aanvraag(...)       een aanvraag in logboek/inkooptafel.sqlite (motor/database.py)
  bewaar_leverancier(...)    het ingevulde bestand van een leverancier bij een aanvraag
  vergelijking(aanvraag_id)  per leverancier tellen per status, en per eis wat elk antwoordde

De bestekeisen worden bij het opslaan van een aanvraag bewaard. Verandert er later iets aan de
regels, dan blijft de vergelijking gaan over de lijst die de leveranciers kregen.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime

import yaml

from . import REGELS_DIR, bereken, database

KOLOMMEN_VRAGENLIJST = ("eis", "titel", "eistekst", "betekent", "wettelijk", "bron")
STATUSSEN = ("aangetoond", "ja_zonder_bewijs", "deels", "nee", "niet_beantwoord")


class OngeldigBestand(ValueError):
    """Het bestand of de aanvraag klopt niet. De tekst is een zin voor de inkoper."""


class NietGevonden(LookupError):
    pass


# ------------------------------------------------------------------ regels

def regels() -> dict:
    """regels/vergelijken.yaml, elke keer vers gelezen, met een controle op de telregels."""
    with open(REGELS_DIR / "vergelijken.yaml", encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    gevonden = [s["status"] for s in doc["statussen"]]
    if sorted(gevonden) != sorted(STATUSSEN):
        raise ValueError(f"vergelijken.yaml: de statussen moeten precies {list(STATUSSEN)} zijn, niet {gevonden}")
    for s in doc["statussen"]:
        if s.get("bewijs") not in (None, "ingevuld", "leeg"):
            raise ValueError(f"vergelijken.yaml: status {s['status']}: bewijs is 'ingevuld' of 'leeg'")
    for veld in ("inleiding", "regels_tekst", "invulwaarden", "csv", "fouten", "wettelijk_goed"):
        if not doc.get(veld):
            raise ValueError(f"vergelijken.yaml: '{veld}' ontbreekt")
    return doc


def _zin(tekst: str, **waarden) -> str:
    return " ".join(str(tekst).format(**waarden).split())


# ------------------------------------------------------------------ de vragenlijst

def _rij(e: dict) -> dict:
    bron = e.get("bron") or {}
    return {
        "eis": e["id"],
        "titel": e.get("titel") or "",
        "eistekst": " ".join(str(e.get("tekst") or "").split()),
        "betekent": e.get("betekent_voor_u") or "",
        "wettelijk": e.get("status") == "wettelijk",
        "bron": ", ".join(x for x in (bron.get("naam"), bron.get("label")) if x),
    }


def _aankoop(invoer: dict) -> dict:
    aanschaf = invoer.get("aanschaf") or {}
    return {"naam": invoer.get("naam") or aanschaf.get("kort") or "aankoop",
            "organisatie": aanschaf.get("organisatie") or "",
            "omschrijving": aanschaf.get("omschrijving") or ""}


def uit_uitkomst(uitkomst: dict, aankoop: dict, nu: datetime | None = None) -> dict:
    doc = regels()
    rijen = [_rij(e) for e in uitkomst["eisen"]]
    niveau = uitkomst["niveau"]["seal"]
    wat = (aankoop.get("omschrijving") or aankoop.get("naam") or "een dienst").rstrip(".")
    return {
        "aankoop": aankoop,
        "niveau": niveau,
        "datum": (nu or datetime.now().astimezone()).date().isoformat(),
        "inleiding": _zin(doc["inleiding"], wat=wat, organisatie=aankoop.get("organisatie") or "Wij",
                          niveau=niveau, aantal=len(rijen)),
        "rijen": rijen,
        "niet_in_lijst": {"zelf_regelen": len(uitkomst["actielijst"]),
                          "controleren": len(uitkomst["controleren"]),
                          "weggelaten": len(uitkomst["weggelaten"])},
        "invulwaarden": list(doc["invulwaarden"]),
    }


def vragenlijst(invoer: dict, nu: datetime | None = None) -> dict:
    """De vragenlijst voor leveranciers. Alleen de eisen 'in het bestek' (uitkomst['eisen'])."""
    return uit_uitkomst(bereken(invoer), _aankoop(invoer), nu)


def maak_csv(lijst: dict) -> str:
    """De vragenlijst als CSV-tekst, met BOM (zodat Excel de tekens goed leest) en ';'."""
    doc = regels()
    uit = io.StringIO()
    w = csv.writer(uit, delimiter=doc["csv"]["scheidingsteken"], lineterminator="\r\n")
    w.writerow(doc["csv"]["kolommen"])
    for r in lijst["rijen"]:
        w.writerow([r["eis"], r["titel"], r["eistekst"], "ja" if r["wettelijk"] else "nee", "", "", ""])
    return "﻿" + uit.getvalue()


# ------------------------------------------------------------------ een ingevuld bestand lezen

def _kopregel(regel: str) -> tuple[str, list[str]] | None:
    """(scheidingsteken, kolomnamen) als deze regel de kopregel is, anders None."""
    for teken in (";", ","):
        namen = [c.strip().strip('"').lower() for c in next(csv.reader([regel], delimiter=teken), [])]
        if "eis" in namen and "voldoet" in namen:
            return teken, namen
    return None


def lees_csv(tekst: str, eis_ids: list[str]) -> tuple[dict, list[dict], int]:
    """Lees een ingevuld bestand. Geeft (antwoorden per eis, fouten, aantal gelezen regels).

    - BOM aan het begin mag; ';' en ',' mogen allebei (de kopregel bepaalt welke).
    - Regels vóór de kopregel (bijvoorbeeld 'FICTIEF voorbeeld') slaat de tool over.
    - Een onbekende eis of een foute waarde bij 'voldoet' is een fout; die regel telt niet.
    - Een eis die er niet in staat, wordt bij het vergelijken 'niet beantwoord'.
    """
    doc = regels()
    if len(tekst.encode("utf-8")) > doc["csv"]["max_bytes"]:
        raise OngeldigBestand(_zin(doc["fouten"]["te_groot"]))
    tekst = tekst.lstrip("﻿")
    regels_tekst = tekst.splitlines(keepends=True)
    start = None
    for i, regel in enumerate(regels_tekst):
        kop = _kopregel(regel.lstrip("﻿"))
        if kop:
            start, (teken, namen) = i, kop
            break
    if start is None:
        raise OngeldigBestand(_zin(doc["fouten"]["geen_kopregel"]))

    bekend = set(eis_ids)
    toegestaan = [w.lower() for w in doc["invulwaarden"]]
    toegestaan_tekst = ", ".join(f"'{w}'" for w in toegestaan[:-1]) + f" of '{toegestaan[-1]}'"
    f = doc["fouten"]
    antwoorden: dict = {}
    fouten: list[dict] = []
    lezer = csv.reader(io.StringIO("".join(regels_tekst[start + 1:])), delimiter=teken)
    for rij in lezer:
        nummer = start + 1 + lezer.line_num          # regelnummer in het hele bestand
        if not any(c.strip() for c in rij):
            continue
        cel = {naam: (rij[i].strip() if i < len(rij) else "") for i, naam in enumerate(namen)}
        eis = cel.get("eis", "")
        if not eis:
            fouten.append({"regel": nummer, "reden": _zin(f["geen_eis"])})
            continue
        if eis not in bekend:
            fouten.append({"regel": nummer, "reden": _zin(f["onbekende_eis"], eis=eis)})
            continue
        if eis in antwoorden:
            fouten.append({"regel": nummer, "reden": _zin(f["dubbel"], eis=eis)})
            continue
        voldoet = cel.get("voldoet", "").lower()
        if voldoet and voldoet not in toegestaan:
            fouten.append({"regel": nummer, "reden": _zin(f["foute_waarde"], eis=eis, waarde=cel.get("voldoet", ""),
                                                          toegestaan=toegestaan_tekst)})
            continue
        antwoorden[eis] = {"voldoet": voldoet, "toelichting": cel.get("toelichting", ""),
                           "bewijs": cel.get("bewijs", "")}
    return antwoorden, fouten, len(antwoorden)


# ------------------------------------------------------------------ tellen

def status_van(antwoord: dict | None, doc: dict | None = None) -> str:
    """De status van één antwoord, met de eerste telregel uit vergelijken.yaml die past."""
    doc = doc or regels()
    if antwoord is None:
        return "niet_beantwoord"
    voldoet = (antwoord.get("voldoet") or "").strip().lower()
    bewijs = "ingevuld" if (antwoord.get("bewijs") or "").strip() else "leeg"
    for s in doc["statussen"]:
        if voldoet in [str(v).lower() for v in s["voldoet"]] and s.get("bewijs") in (None, bewijs):
            return s["status"]
    return "niet_beantwoord"


def tel(rijen: list[dict], antwoorden: dict, doc: dict | None = None) -> tuple[dict, list[str], dict]:
    """(telling per status + totaal, wettelijke eisen die niet aangetoond zijn, status per eis)."""
    doc = doc or regels()
    telling = {s: 0 for s in STATUSSEN}
    per_eis, wettelijk_niet = {}, []
    for r in rijen:
        status = status_van(antwoorden.get(r["eis"]), doc)
        per_eis[r["eis"]] = status
        telling[status] += 1
        if r["wettelijk"] and status not in doc["wettelijk_goed"]:
            wettelijk_niet.append(r["eis"])
    telling["totaal"] = len(rijen)
    return telling, wettelijk_niet, per_eis


# ------------------------------------------------------------------ opslaan (logboek/inkooptafel.sqlite)

def _tekst(waarde, veld: str, verplicht: bool, max_lengte: int = 200) -> str:
    if waarde is None or waarde == "":
        if verplicht:
            raise OngeldigBestand(f"Vul '{veld}' in.")
        return ""
    if not isinstance(waarde, str):
        raise OngeldigBestand(f"'{veld}' moet tekst zijn.")
    waarde = " ".join(waarde.split())
    if verplicht and not waarde:
        raise OngeldigBestand(f"Vul '{veld}' in.")
    if len(waarde) > max_lengte:
        raise OngeldigBestand(f"'{veld}' is te lang: hooguit {max_lengte} tekens.")
    return waarde


def _nu(nu: datetime | None) -> str:
    return (nu or datetime.now().astimezone()).isoformat(timespec="seconds")


def bewaar_aanvraag(invoer: dict, logmap=None, nu: datetime | None = None) -> dict:
    """POST /api/aanvraag: {naam, organisatie, invoer} -> {id}. Rekent de uitkomst één keer uit."""
    vreemd = set(invoer) - {"naam", "organisatie", "invoer"}
    if vreemd:
        raise OngeldigBestand(f"Onbekende velden: {', '.join(sorted(vreemd))}.")
    naam = _tekst(invoer.get("naam"), "naam", True)
    organisatie = _tekst(invoer.get("organisatie"), "organisatie", False)
    aankoop_invoer = invoer.get("invoer")
    if not isinstance(aankoop_invoer, dict):
        raise OngeldigBestand("'invoer' moet de invoer van de aankoop zijn, zoals bij /api/uitkomst.")
    uitkomst = bereken(aankoop_invoer)               # InvoerFout gaat door naar de server (400)
    lijst = uit_uitkomst(uitkomst, _aankoop(aankoop_invoer), nu)
    aantallen = {"in_bestek": len(lijst["rijen"]), **lijst["niet_in_lijst"]}
    db = database.verbind(database.pad_in(logmap))
    try:
        with db:
            cur = db.execute(
                "INSERT INTO aanvraag (tijd, naam, organisatie, niveau, invoer, rijen, aantallen) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (_nu(nu), naam, organisatie, lijst["niveau"], json.dumps(aankoop_invoer, ensure_ascii=False),
                 json.dumps(lijst["rijen"], ensure_ascii=False), json.dumps(aantallen)))
        return {"id": cur.lastrowid}
    finally:
        db.close()


def _haal(db, aanvraag_id) -> dict:
    rij = db.execute("SELECT * FROM aanvraag WHERE id = ?", (aanvraag_id,)).fetchone()
    if rij is None:
        raise NietGevonden(f"Aanvraag {aanvraag_id} bestaat niet.")
    return rij


def aanvragen(logmap=None) -> list[dict]:
    """GET /api/aanvragen: de nieuwste eerst."""
    db = database.verbind(database.pad_in(logmap))
    try:
        return [dict(r) for r in db.execute(
            "SELECT a.id, a.naam, a.organisatie, a.niveau, a.tijd, "
            "(SELECT COUNT(*) FROM leverancier_antwoord l WHERE l.aanvraag_id = a.id) AS aantal_leveranciers "
            "FROM aanvraag a ORDER BY a.id DESC")]
    finally:
        db.close()


def aanvraag(aanvraag_id: int, logmap=None) -> dict:
    """GET /api/aanvraag/<id>."""
    db = database.verbind(database.pad_in(logmap))
    try:
        a = _haal(db, aanvraag_id)
        lev = [dict(r) for r in db.execute(
            "SELECT id, naam, tijd FROM leverancier_antwoord WHERE aanvraag_id = ? ORDER BY id", (aanvraag_id,))]
        return {"id": a["id"], "naam": a["naam"], "organisatie": a["organisatie"],
                "invoer": json.loads(a["invoer"]),
                "uitkomst_kort": {"niveau": a["niveau"], "aantallen": json.loads(a["aantallen"])},
                "leveranciers": lev}
    finally:
        db.close()


def bewaar_leverancier(aanvraag_id: int, invoer: dict, logmap=None, nu: datetime | None = None) -> dict:
    """POST /api/aanvraag/<id>/leverancier: {naam, csv} -> {id, gelezen, fouten}."""
    vreemd = set(invoer) - {"naam", "csv"}
    if vreemd:
        raise OngeldigBestand(f"Onbekende velden: {', '.join(sorted(vreemd))}.")
    naam = _tekst(invoer.get("naam"), "naam", True)
    tekst = invoer.get("csv")
    if not isinstance(tekst, str) or not tekst.strip():
        raise OngeldigBestand("Stuur de inhoud van het ingevulde bestand mee als 'csv'.")
    db = database.verbind(database.pad_in(logmap))
    try:
        a = _haal(db, aanvraag_id)
        rijen = json.loads(a["rijen"])
        antwoorden, fouten, gelezen = lees_csv(tekst, [r["eis"] for r in rijen])
        if not gelezen:
            meer = f" Eerste fout, regel {fouten[0]['regel']}: {fouten[0]['reden']}" if fouten else ""
            raise OngeldigBestand(_zin(regels()["fouten"]["niets_bruikbaars"]) + meer)
        with db:
            cur = db.execute(
                "INSERT INTO leverancier_antwoord (aanvraag_id, naam, tijd, antwoorden, fouten) VALUES (?, ?, ?, ?, ?)",
                (aanvraag_id, naam, _nu(nu), json.dumps(antwoorden, ensure_ascii=False),
                 json.dumps(fouten, ensure_ascii=False)))
        return {"id": cur.lastrowid, "gelezen": gelezen, "fouten": fouten}
    finally:
        db.close()


def vergelijking(aanvraag_id: int, logmap=None) -> dict:
    """GET /api/aanvraag/<id>/vergelijking: alleen tellen, geen score."""
    doc = regels()
    db = database.verbind(database.pad_in(logmap))
    try:
        a = _haal(db, aanvraag_id)
        rijen = json.loads(a["rijen"])
        lev = db.execute("SELECT id, naam, antwoorden FROM leverancier_antwoord WHERE aanvraag_id = ? ORDER BY id",
                         (aanvraag_id,)).fetchall()
    finally:
        db.close()
    leveranciers, per_lev = [], {}
    for l in lev:
        antw = json.loads(l["antwoorden"])
        telling, wettelijk_niet, per_eis = tel(rijen, antw, doc)
        leveranciers.append({"id": l["id"], "naam": l["naam"], "telling": telling,
                             "wettelijk_niet_aangetoond": wettelijk_niet})
        per_lev[l["id"]] = (antw, per_eis)
    eisen = []
    for r in rijen:
        per = {}
        for lid, (antw, per_eis) in per_lev.items():
            x = antw.get(r["eis"]) or {}
            per[str(lid)] = {"status": per_eis[r["eis"]], "toelichting": x.get("toelichting", ""),
                             "bewijs": x.get("bewijs", "")}
        eisen.append({"eis": r["eis"], "titel": r["titel"], "wettelijk": r["wettelijk"], "per_leverancier": per})
    return {"leveranciers": leveranciers, "eisen": eisen, "regels": _zin(doc["regels_tekst"])}
