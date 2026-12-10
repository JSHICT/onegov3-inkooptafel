# SOVRA · gemaakt door JSHICT · https://jshict.nl
"""Kleine lokale server die het scherm met de motor verbindt.

Starten, vanuit submissions/JSHICT:

    python app/server.py              # http://127.0.0.1:8000/
    python app/server.py --port 8010

Alleen de standaardbibliotheek van Python. Luistert alleen op 127.0.0.1: niets is van buiten
deze computer bereikbaar, en er gaat niets naar internet.

Adressen:
    GET  /                          -> doorsturen naar /static/
    GET  /static/..., /voorbeeld/..., /vendor/...   bestanden uit app/
    POST /api/uitkomst              invoer (antwoorden, scope, niveau_keuze, niveau_reden) -> uitkomst
    GET  /api/naslag                begrippen en bronnen in gewone taal (zitten ook in elke uitkomst)
    GET  /api/ibd-processen         de IBD-lijst met kritieke processen van gemeenten, met de bron
                                    (regels/ibd-kritieke-processen.yaml, CC BY-NC-SA 4.0)
    GET  /api/testaankopen          lijst van de testaankopen in cases/
    GET  /api/testaankopen/<naam>   de invoer van een testaankoop
    GET  /api/uitleg                wat er naar GreenPT gaat, en of het nepmodel aan staat
    POST /api/uitleg                een uitkomst -> uitleg in gewone taal (plek B)
    GET  /api/voorstel              wat er naar GreenPT gaat, of het nepmodel aan staat, en de vragen
                                    waar een voorstel voor kan komen
    POST /api/voorstel              {omschrijving, al_beantwoord} -> voorstellen voor antwoorden (plek A).
                                    Verandert niets: alleen wat de inkoper overneemt gaat naar /api/uitkomst.
                                    Het antwoord heeft 'aanroep_id', en elk voorstel een 'id'.
    POST /api/uitschrijven          {tekst} -> een uitgeschreven omschrijving voor vraag 1, met de open
                                    vragen tussen haken. Verandert niets: pas 'Gebruik deze tekst'
                                    zet hem in het veld. Zonder sleutel: het nepmodel.
    POST /api/voorstel/keuze        {voorstel_id, actie, eind_waarde} -> wat de inkoper met een voorstel
                                    deed, in de lokale logboek-database (motor/database.py)

    Leveranciers (motor/leverancier.py, regels/vergelijken.yaml; GEEN AI, GEEN score):
    GET  /api/vragenlijst?invoer=<JSON> of ?testaankoop=<naam>, of POST met de body van /api/uitkomst
                                    -> de vragenlijst: alleen de eisen 'in het bestek'
    POST /api/vragenlijst.csv       dezelfde body -> text/csv (UTF-8 met BOM, ';')
    POST /api/aanvraag              {naam, organisatie, invoer} -> {id}
    GET  /api/aanvragen             de opgeslagen aanvragen
    GET  /api/aanvraag/<id>         een aanvraag met de leveranciers
    POST /api/aanvraag/<id>/leverancier   {naam, csv} -> {id, gelezen, fouten}
    GET  /api/aanvraag/<id>/vergelijking  per leverancier tellen volgens vaste regels

Een fout in de invoer geeft 400 met een Nederlandse zin. Een onverwachte fout geeft 500 met een
Nederlandse zin; de technische melding komt alleen in dit terminalvenster, nooit in de browser.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
import traceback
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

APP_DIR = Path(__file__).resolve().parent
TEAM_DIR = APP_DIR.parent
if str(TEAM_DIR) not in sys.path:
    sys.path.insert(0, str(TEAM_DIR))

from motor import CASES_DIR, bereken, ibd, regels  # noqa: E402
from motor.naslag import naslag  # noqa: E402
from motor.regels import RegelFout, laad_case  # noqa: E402
from motor.stap1 import InvoerFout  # noqa: E402
from motor.uitleg import NEPMODEL_VARIABELE, VERSTUURD_IN_EEN_ZIN, leg_uit  # noqa: E402
from motor.uitleg.uitleg import OngeldigeUitkomst, nepmodel_aan  # noqa: E402
from motor.voorstel import VERSTUURD_IN_EEN_ZIN as VOORSTEL_VERSTUURD  # noqa: E402
from motor.voorstel import OngeldigeInvoer, stel_voor  # noqa: E402
from motor.voorstel.vragen import alle_vragen as voorstel_vragen  # noqa: E402
from motor import uitschrijven  # noqa: E402
from motor.database import OngeldigeKeuze, schrijf_keuze  # noqa: E402
from motor import leverancier  # noqa: E402

GEDEELD = ("static", "voorbeeld", "vendor")
MAX_INVOER = 1_000_000  # bytes
# Een upload van een leverancier: het bestand zelf mag 1 MB zijn (regels/vergelijken.yaml); het
# JSON-verzoek eromheen iets groter, omdat tekens in JSON langer kunnen worden.
MAX_UPLOAD = 2_000_000  # bytes
AANVRAAG = re.compile(r"^/api/aanvraag/([0-9]{1,9})(/leverancier|/vergelijking)?$")
NAAM = re.compile(r"^[a-z0-9-]+$")
# De map met de logboek-database. None = logboek/ (motor/database.py); de tests zetten hier een tijdelijke map.
LOGMAP = None

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def testaankopen() -> list[dict]:
    uit = []
    for pad in sorted(CASES_DIR.glob("*.yaml")):
        invoer = laad_case(pad)
        aanschaf = invoer.get("aanschaf") or {}
        uit.append({"naam": pad.stem, "titel": invoer.get("naam") or pad.stem,
                    "kort": aanschaf.get("kort") or pad.stem, "bestand": f"cases/{pad.name}"})
    return uit


class Afhandelaar(BaseHTTPRequestHandler):
    server_version = "Inkooptafel/1.0"

    # ---------- antwoorden

    def _json(self, status: int, data) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _fout(self, status: int, zin: str) -> None:
        self._json(status, {"fout": zin})

    def _bestand(self, pad: Path) -> None:
        data = pad.read_bytes()
        soort = mimetypes.guess_type(pad.name)[0] or "application/octet-stream"
        if soort.startswith("text/") or soort in ("application/json", "text/javascript"):
            soort += "; charset=utf-8"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", soort)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    # ---------- routes

    def do_GET(self) -> None:  # noqa: N802
        pad = unquote(urlsplit(self.path).path)
        try:
            if pad in ("/", ""):
                self.send_response(HTTPStatus.FOUND)
                self.send_header("Location", "/static/")
                self.end_headers()
                return
            if pad == "/api/uitleg":
                # Alleen wat het scherm vóór de klik moet weten. Geen sleutel, geen netwerk.
                self._json(200, {"verstuurd": VERSTUURD_IN_EEN_ZIN, "nepmodel": nepmodel_aan()})
                return
            if pad == "/api/voorstel":
                # Alleen wat het scherm vóór de klik moet weten. Geen sleutel, geen netwerk.
                # 'vragen': de vragen waar een voorstel voor kan komen (dezelfde lijst als de controle).
                self._json(200, {"verstuurd": VOORSTEL_VERSTUURD, "nepmodel": nepmodel_aan(),
                                 "vragen": [{k: v[k] for k in ("id", "soort", "vraag", "waarden")}
                                            for v in voorstel_vragen()]})
                return
            if pad == "/api/naslag":
                # De begrippen en bronnen los op te vragen. Ze zitten ook in elke uitkomst;
                # dit adres is er voor wie ze zonder berekening wil bekijken.
                self._json(200, naslag())
                return
            if pad == "/api/ibd-processen":
                self._json(200, ibd.voor_scherm())
                return
            if pad == "/api/testaankopen":
                self._json(200, testaankopen())
                return
            if pad == "/api/vragenlijst":
                self._vragenlijst_get()
                return
            if pad == "/api/aanvragen":
                self._leverancier_actie(lambda: leverancier.aanvragen(logmap=LOGMAP))
                return
            m = AANVRAAG.match(pad)
            if m and m.group(2) != "/leverancier":
                nr = int(m.group(1))
                if m.group(2) == "/vergelijking":
                    self._leverancier_actie(lambda: leverancier.vergelijking(nr, logmap=LOGMAP))
                else:
                    self._leverancier_actie(lambda: leverancier.aanvraag(nr, logmap=LOGMAP))
                return
            if pad.startswith("/api/testaankopen/"):
                naam = pad.rsplit("/", 1)[1]
                bestand = CASES_DIR / f"{naam}.yaml"
                if not NAAM.match(naam) or not bestand.is_file():
                    self._fout(404, f"Testaankoop '{naam}' bestaat niet.")
                    return
                self._json(200, laad_case(bestand))
                return
            if pad.startswith("/api/"):
                self._fout(404, "Dit adres bestaat niet.")
                return
            self._statisch(pad)
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis in de server. Kijk in het terminalvenster voor de details.")

    def _statisch(self, pad: str) -> None:
        delen = [d for d in pad.split("/") if d]
        if not delen or delen[0] not in GEDEELD:
            self.send_error(404, "Niet gevonden")
            return
        if pad.endswith("/"):
            delen.append("index.html")
        doel = (APP_DIR.joinpath(*delen)).resolve()
        basis = (APP_DIR / delen[0]).resolve()
        if basis not in doel.parents or not doel.is_file():
            self.send_error(404, "Niet gevonden")
            return
        self._bestand(doel)

    def _lees_json(self, max_bytes: int = MAX_INVOER, te_groot: str = "De invoer is te groot."):
        """Lees de JSON uit het verzoek, of stuur zelf een 400 en geef None terug."""
        lengte = int(self.headers.get("Content-Length") or 0)
        if lengte <= 0:
            self._fout(400, "De invoer is leeg.")
            return None
        if lengte > max_bytes:
            self._fout(400, te_groot)
            return None
        try:
            invoer = json.loads(self.rfile.read(lengte).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._fout(400, "De invoer is geen geldige JSON.")
            return None
        if not isinstance(invoer, dict):
            self._fout(400, "De invoer moet een JSON-object zijn.")
            return None
        return invoer

    def _uitleg(self) -> None:
        try:
            uitkomst = self._lees_json()
            if uitkomst is None:
                return
            self._json(200, leg_uit(uitkomst))
        except OngeldigeUitkomst as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij het maken van de uitleg. Kijk in het terminalvenster.")

    def _voorstel(self) -> None:
        try:
            invoer = self._lees_json()
            if invoer is None:
                return
            self._json(200, stel_voor(invoer))
        except OngeldigeInvoer as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij het maken van de voorstellen. Kijk in het terminalvenster.")

    def _uitschrijven(self) -> None:
        try:
            invoer = self._lees_json()
            if invoer is None:
                return
            self._json(200, uitschrijven.schrijf_uit(invoer))
        except uitschrijven.OngeldigeInvoer as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij het uitschrijven. Kijk in het terminalvenster.")

    def _keuze(self) -> None:
        try:
            invoer = self._lees_json()
            if invoer is None:
                return
            waarden = {v["id"]: list(v["waarden"]) for v in voorstel_vragen()}
            self._json(200, schrijf_keuze(invoer, logmap=LOGMAP, waarden_per_vraag=waarden))
        except OngeldigeKeuze as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij het vastleggen van de keuze. Kijk in het terminalvenster.")

    # ---------- leveranciers (motor/leverancier.py)

    def _leverancier_actie(self, actie) -> None:
        """Voer actie() uit en stuur het antwoord, met 400 en 404 als nette zinnen."""
        try:
            self._json(200, actie())
        except leverancier.NietGevonden as fout:
            self._fout(404, zin(fout))
        except (leverancier.OngeldigBestand, InvoerFout, RegelFout) as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij de leveranciers. Kijk in het terminalvenster.")

    def _vragenlijst_get(self) -> None:
        vraag = parse_qs(urlsplit(self.path).query)
        if "testaankoop" in vraag:
            naam = vraag["testaankoop"][0]
            bestand = CASES_DIR / f"{naam}.yaml"
            if not NAAM.match(naam) or not bestand.is_file():
                self._fout(404, f"Testaankoop '{naam}' bestaat niet.")
                return
            invoer = laad_case(bestand)
        elif "invoer" in vraag:
            try:
                invoer = json.loads(vraag["invoer"][0])
            except json.JSONDecodeError:
                self._fout(400, "De invoer is geen geldige JSON.")
                return
            if not isinstance(invoer, dict):
                self._fout(400, "De invoer moet een JSON-object zijn.")
                return
        else:
            self._fout(400, "Geef de aankoop mee: ?invoer=<JSON> of ?testaankoop=<naam>, of gebruik POST.")
            return
        regels.vergeet()
        self._leverancier_actie(lambda: leverancier.vragenlijst(invoer))

    def _vragenlijst_post(self, als_csv: bool) -> None:
        invoer = self._lees_json()
        if invoer is None:
            return
        regels.vergeet()
        if not als_csv:
            self._leverancier_actie(lambda: leverancier.vragenlijst(invoer))
            return
        try:
            lijst = leverancier.vragenlijst(invoer)
        except (InvoerFout, RegelFout) as fout:
            self._fout(400, zin(fout))
            return
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis bij het maken van de vragenlijst. Kijk in het terminalvenster.")
            return
        body = leverancier.maak_csv(lijst).encode("utf-8")
        naam = re.sub(r"[^a-z0-9]+", "-", (lijst["aankoop"]["naam"] or "aankoop").lower()).strip("-")[:60]
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="vragenlijst-{naam or "aankoop"}.csv"')
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _aanvraag_post(self) -> None:
        invoer = self._lees_json()
        if invoer is None:
            return
        regels.vergeet()
        self._leverancier_actie(lambda: leverancier.bewaar_aanvraag(invoer, logmap=LOGMAP))

    def _leverancier_post(self, nr: int) -> None:
        te_groot = " ".join(leverancier.regels()["fouten"]["te_groot"].split())
        invoer = self._lees_json(MAX_UPLOAD, te_groot)
        if invoer is None:
            return
        self._leverancier_actie(lambda: leverancier.bewaar_leverancier(nr, invoer, logmap=LOGMAP))

    def do_POST(self) -> None:  # noqa: N802
        pad = urlsplit(self.path).path
        if pad in ("/api/vragenlijst", "/api/vragenlijst.csv"):
            self._vragenlijst_post(als_csv=pad.endswith(".csv"))
            return
        if pad == "/api/aanvraag":
            self._aanvraag_post()
            return
        m = AANVRAAG.match(pad)
        if m and m.group(2) == "/leverancier":
            self._leverancier_post(int(m.group(1)))
            return
        if pad == "/api/voorstel/keuze":
            self._keuze()
            return
        if pad == "/api/uitleg":
            self._uitleg()
            return
        if pad == "/api/voorstel":
            self._voorstel()
            return
        if pad == "/api/uitschrijven":
            self._uitschrijven()
            return
        if pad != "/api/uitkomst":
            self._fout(404, "Dit adres bestaat niet.")
            return
        try:
            lengte = int(self.headers.get("Content-Length") or 0)
            if lengte <= 0:
                self._fout(400, "De invoer is leeg. Stuur antwoorden en scope als JSON.")
                return
            if lengte > MAX_INVOER:
                self._fout(400, "De invoer is te groot.")
                return
            try:
                invoer = json.loads(self.rfile.read(lengte).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._fout(400, "De invoer is geen geldige JSON.")
                return
            if not isinstance(invoer, dict):
                self._fout(400, "De invoer moet een object zijn met antwoorden en scope.")
                return
            regels.vergeet()  # wie de YAML aanpast, ziet het meteen
            self._json(200, bereken(invoer))
        except (InvoerFout, RegelFout) as fout:
            self._fout(400, zin(fout))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._fout(500, "Er ging iets mis in de motor. Kijk in het terminalvenster voor de details.")

    def log_message(self, fmt: str, *args) -> None:  # korter en zonder IP-adressen
        sys.stderr.write(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}\n")


def zin(fout: Exception) -> str:
    tekst = str(fout).strip()
    tekst = tekst[0].upper() + tekst[1:] if tekst else "De invoer klopt niet."
    return tekst if tekst.endswith((".", "?", "!")) else tekst + "."


def maak_server(poort: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", poort), Afhandelaar)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Lokale server voor de inkooptafel.")
    ap.add_argument("--port", type=int, default=8000, help="poort (standaard 8000)")
    args = ap.parse_args(argv)
    try:
        server = maak_server(args.port)
    except OSError:
        print(f"Poort {args.port} is bezet. Kies een andere, bijvoorbeeld: python app/server.py --port 8010")
        return 1
    print(f"Inkooptafel draait op http://127.0.0.1:{args.port}/  (stoppen: Ctrl+C)")
    if nepmodel_aan():
        print(f"LET OP: {NEPMODEL_VARIABELE}=1. De uitleg en de voorstellen komen van een nepmodel, "
              "niet van GreenPT.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGestopt.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
