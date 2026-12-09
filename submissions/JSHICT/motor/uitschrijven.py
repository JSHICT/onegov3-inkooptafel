"""De knop 'Uitschrijven' bij vraag 1: van een korte aankooptekst een omschrijving zoals een inkoper
bij een gemeente die maakt. Via GreenPT, op dezelfde manier als de voorstellen (motor/voorstel/).

De harde regel: het model verzint geen feiten. De uitgeschreven tekst gaat daarna naar 'Laat het
model antwoorden voorstellen', en dat model citeert letterlijk uit de tekst. Zet het eerste model er
een feit bij dat niet klopt ('met medische gegevens', 'met AI'), dan citeert het tweede dat als
bewijs. Daarom, net als bij de voorstellen:

  1. schone invoer      -> alleen de tekst die de inkoper typte; verder niets
  2. vaste uitvoervorm  -> regels/prompts/uitschrijven.md vraagt JSON {"tekst": ...}; wat ontbreekt,
                           komt als open vraag tussen vierkante haken
  3. controle erna      -> controleer(): staat een signaalwoord (AI, medisch, cloud, koppeling,
                           kritiek, ...) BUITEN de haken, terwijl het niet in de invoer stond, dan
                           wordt de hele uitkomst geweigerd (zie WAAROM_WEIGEREN)
  4. mens bevestigt     -> de tekst komt pas in vraag 1 met 'Gebruik deze tekst'; er wordt niets
                           beantwoord. Een open vraag tussen haken telt bij de voorstellen niet
                           als feit (motor/voorstel/controle.py, zonder_open_vragen)
  5. werkt zonder model -> zonder sleutel of met INKOOPTAFEL_NEPMODEL=1 een vaste, eerlijke
                           herschrijving: de invoer in een sjabloon, met de open vragen tussen haken
  6. aanroep gelogd     -> logboek/uitschrijven-JJJJMMDD.jsonl: model, tokens, energie en CO2
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import yaml

from . import REGELS_DIR
from .uitleg import greenpt
from .uitleg.uitleg import ENV_PAD, LOGMAP, _uitgelopen, nepmodel_aan
from .voorstel import impact as impactmodule
from .voorstel import nepmodel as voorstel_nepmodel
from .voorstel.controle import OPEN_VRAAG

NEPMODEL_NAAM = "nepmodel (geen taalmodel, vast sjabloon)"

VERSTUURD_IN_EEN_ZIN = (
    "Naar GreenPT gaat alleen de tekst die u in dit veld typt. Uw antwoorden, uw organisatie en de "
    "eisen gaan niet mee. Typ dus geen namen of andere persoonsgegevens.")

# Waarom weigeren en niet het woord zelf tussen haken zetten: ook tussen haken blijft het woord in
# de tekst staan, en een automatisch omgebouwde zin kan iets anders gaan betekenen dan het model
# of de inkoper bedoelde. Weigeren is zeker: er komt niets in het veld dat niet is nagekeken. De
# inkoper kan opnieuw uitschrijven, de tekst aanvullen, of vraag 1 gewoon zelf invullen.
WAAROM_WEIGEREN = ("Het model schreef iets op dat niet in uw tekst stond. Daarom is de uitkomst "
                   "niet gebruikt.")

# Signaalwoorden per onderwerp: dezelfde onderwerpen als de vragen die het model daarna
# voorstelt (motor/voorstel/nepmodel.py). Noemt de invoer één woord uit een groep, dan mag de
# uitkomst de hele groep gebruiken ('SaaS' in de invoer, 'cloud' in de uitkomst is goed).
SIGNAALWOORDEN = {
    "AI": r"\bAI\b|AI-\w+|kunstmatige intelligentie|taalmodel\w*|algoritm\w*|machine learning|chatbot\w*",
    "medische of bijzondere gegevens": (r"medisch\w*|gezondheid\w*|patiënt\w*|zorggegevens|bijzondere persoonsgegevens"
                                        r"|gevoelige (?:persoons)?gegevens|strafrecht\w*|letsel\w*|lijkschouw\w*"),
    "persoonsgegevens": r"persoonsgegevens|\bBSN\b|burgerservicenummer\w*",
    "cloud": r"\bcloud\w*|\bSaaS\b|hosting|gehost|online dienst|datacent\w*|webapplicatie|in de browser",
    "koppeling": r"koppel\w*|gekoppeld|basisregistrati\w*|ketenpartner\w*|\bAPI\b|uitwisseling|integratie\w*",
    "kritiek": r"kritiek\w*|kritisch\w*|vitaal|vitale|24/7|24 uur per dag",
}

# Het nepmodel: per onderwerp een open vraag, alleen als de invoer het onderwerp niet noemt.
NEP_VRAGEN = [
    (r"\bvoor\b|inwoner\w*|medewerker\w*|burger\w*|cliënt\w*|ambtena\w*",
     "Het is bedoeld voor [voor wie: medewerkers, inwoners of beide?]."),
    (r"beheer\w*|\bSaaS\b|hosting|gehost|\bcloud\w*",
     "Het beheer ligt bij [wie beheert het: de leverancier of de gemeente zelf?]."),
    (r"gegevens|persoonsgegevens|\bBSN\b|medisch\w*",
     "Er wordt gewerkt met [welke gegevens, en van wie?]."),
    (r"koppel\w*|gekoppeld|zaaksysteem|basisregistrati\w*|\bAPI\b",
     "Het werkt samen met [welke systemen, of staat het los?]."),
    (r"uitval\w*|beschikbaar\w*|storing\w*|24/7|kritiek\w*",
     "De dienst mag [hoe lang uitvallen voordat het werk stilvalt?]."),
]
NEP_SLOT = ("Het moet [welke taken precies ondersteunen?]. Het contract loopt [hoe lang, en met welke "
            "verlenging?]. Bij de aankoop horen [welke ondersteuning, opleiding en afspraken over het einde "
            "van het contract?].")


class OngeldigeInvoer(ValueError):
    pass


class Geweigerd(Exception):
    pass


def instellingen() -> dict:
    with open(REGELS_DIR / "ai.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["uitschrijven"]


def _lees_invoer(invoer, max_tekens: int) -> str:
    if not isinstance(invoer, dict):
        raise OngeldigeInvoer("stuur een JSON-object met 'tekst'")
    tekst = invoer.get("tekst")
    if not isinstance(tekst, str) or not tekst.strip():
        raise OngeldigeInvoer("typ eerst een korte tekst over wat u wilt aanschaffen")
    if len(tekst) > max_tekens:
        raise OngeldigeInvoer(f"de tekst is te lang: hooguit {max_tekens} tekens, dit zijn er {len(tekst)}")
    return re.sub(r"\s+", " ", tekst).strip()


def berichten_voor(tekst: str, inst: dict) -> list[dict]:
    prompt = (REGELS_DIR / inst["prompt"]).read_text(encoding="utf-8")
    return [{"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps({"tekst": tekst}, ensure_ascii=False)}]


def buiten_haken(tekst: str) -> str:
    return OPEN_VRAAG.sub(" ", tekst)


def nieuwe_signalen(invoer: str, uitkomst: str) -> list[str]:
    """De signaalwoorden die BUITEN de haken in de uitkomst staan, terwijl hun onderwerp niet in de
    invoer stond. Leeg: niets toegevoegd."""
    buiten = buiten_haken(uitkomst)
    nieuw = []
    for onderwerp, patroon in SIGNAALWOORDEN.items():
        m = re.search(patroon, buiten, re.I)
        if m and not re.search(patroon, invoer, re.I):
            nieuw.append(f"{onderwerp} ('{m.group(0)}')")
    return nieuw


def lees(ruw: str) -> str:
    tekst = (ruw or "").strip()
    if tekst.startswith("```"):
        tekst = re.sub(r"^```(?:json)?\s*|\s*```$", "", tekst)
    try:
        data = json.loads(tekst)
    except json.JSONDecodeError:
        raise Geweigerd("het antwoord was geen JSON") from None
    if not isinstance(data, dict) or not isinstance(data.get("tekst"), str) or not data["tekst"].strip():
        raise Geweigerd("het antwoord had geen veld 'tekst'")
    return re.sub(r"\s+", " ", data["tekst"]).strip()


def controleer(ruw: str, invoer: str, max_woorden: int) -> str:
    """De nagekeken tekst, of Geweigerd met de reden."""
    tekst = lees(ruw)
    if tekst.count("[") != tekst.count("]") or re.search(r"\[[^\]]*\[", tekst):
        raise Geweigerd("de vierkante haken klopten niet")
    woorden = len(tekst.split())
    if woorden > max_woorden:
        raise Geweigerd(f"de tekst was te lang ({woorden} woorden, hooguit {max_woorden})")
    nieuw = nieuwe_signalen(invoer, tekst)
    if nieuw:
        raise Geweigerd("buiten de haken stond iets wat niet in uw tekst stond: " + ", ".join(nieuw))
    return tekst


def nep_tekst(invoer: str) -> str:
    """Het nepmodel: de invoer letterlijk, in een vast sjabloon, met de open vragen tussen haken."""
    kern = invoer.rstrip(" .")
    zinnen = [f"De gemeente wil het volgende aanschaffen: {kern}."]
    zinnen += [vraag for patroon, vraag in NEP_VRAGEN if not re.search(patroon, invoer, re.I)]
    zinnen.append(NEP_SLOT)
    return " ".join(zinnen)


def _log(logmap: Path, regel: dict, nu: datetime) -> str:
    logmap.mkdir(parents=True, exist_ok=True)
    pad = logmap / f"uitschrijven-{nu:%Y%m%d}.jsonl"
    with open(pad, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(regel, ensure_ascii=False) + "\n")
    return pad.name


def schrijf_uit(invoer: dict, *, roep: Callable | None = None, sleutel: Callable[[], str | None] | None = None,
                nep: bool | None = None, logmap: Path | None = None, nu: datetime | None = None,
                inst: dict | None = None) -> dict:
    """Schrijf de tekst uit. Beslist niets en verandert niets. Geeft altijd een dict met 'status'.

    status: ok | niet_bereikbaar | geweigerd. Zonder sleutel: het nepmodel (de knop werkt altijd).
    """
    inst = inst or instellingen()
    tekst = _lees_invoer(invoer, inst["invoer_max_tekens"])
    nep = nepmodel_aan() if nep is None else nep
    geheim = None
    if not nep:
        geheim = (sleutel or (lambda: greenpt.lees_sleutel(inst["sleutel_variabele"], ENV_PAD)))()
        nep = not geheim
    nu = nu or datetime.now().astimezone()
    logmap = logmap or LOGMAP
    model = NEPMODEL_NAAM if nep else inst["model"]
    basis = {"model": model, "aanbieder": inst["aanbieder"], "nepmodel": nep, "verstuurd": VERSTUURD_IN_EEN_ZIN,
             "tekst": None, "impact": impactmodule.omrekenen(None, None, 0)}

    if nep:
        aanroep = lambda _inst, _sleutel, ber: greenpt.Antwoord(  # noqa: E731
            tekst=json.dumps({"tekst": nep_tekst(json.loads(ber[-1]["content"])["tekst"])}, ensure_ascii=False),
            finish_reason="stop", usage=dict(voorstel_nepmodel.VOORBEELD_USAGE),
            impact=dict(voorstel_nepmodel.VOORBEELD_IMPACT))
    else:
        aanroep = roep or greenpt.roep_aan

    berichten = berichten_voor(tekst, inst)
    regel = {
        "tijd": nu.isoformat(timespec="seconds"), "model": model, "nepmodel": nep,
        "adres": None if nep else inst["adres"], "temperatuur": inst["temperatuur"],
        "max_tokens": inst["max_tokens"], "denken": inst.get("denken"), "antwoordvorm": inst.get("antwoordvorm"),
        "prompt": f"regels/{inst['prompt']}",
        "prompt_sha256": hashlib.sha256(berichten[0]["content"].encode("utf-8")).hexdigest(),
        "invoer": tekst, "antwoord": None, "finish_reason": None, "usage": None, "impact_ruw": None,
        "impact": None, "controle": None,
    }
    begin = time.monotonic()
    try:
        ruw = aanroep(inst, geheim or "nep", berichten)
        antwoord = ruw if isinstance(ruw, greenpt.Antwoord) else greenpt.Antwoord(tekst=ruw or "")
    except greenpt.NietBereikbaar as fout:
        regel["controle"] = {"geslaagd": False, "reden": f"niet bereikbaar: {fout}"}
        _log(logmap, regel, nu)
        return {**basis, "status": "niet_bereikbaar",
                "melding": f"GreenPT niet bereikbaar ({fout}). Vraag 1 is niet veranderd."}
    duur_ms = round((time.monotonic() - begin) * 1000)
    impact = impactmodule.omrekenen(antwoord.impact, antwoord.usage, duur_ms)
    if nep:
        impact["bron"] = "nepmodel: voorbeeldwaarden, geen meting"
    regel.update(antwoord=antwoord.tekst, finish_reason=antwoord.finish_reason, usage=antwoord.usage or None,
                 impact_ruw=antwoord.impact or None, impact=impact)
    basis["impact"] = impact

    try:
        uitgelopen = _uitgelopen(antwoord, inst["max_tokens"])
        if uitgelopen:
            raise Geweigerd(f"het model liep uit zijn ruimte: {uitgelopen}")
        nette = controleer(antwoord.tekst, tekst, inst["uitkomst_max_woorden"])
    except Geweigerd as fout:
        regel["controle"] = {"geslaagd": False, "reden": str(fout)}
        logbestand = _log(logmap, regel, nu)
        return {**basis, "status": "geweigerd", "logbestand": logbestand, "reden": str(fout),
                "melding": f"{WAAROM_WEIGEREN} ({fout}.) Vraag 1 is niet veranderd. Probeer het opnieuw, "
                           "vul uw tekst aan, of schrijf de omschrijving zelf."}
    regel["controle"] = {"geslaagd": True, "tekst": nette}
    logbestand = _log(logmap, regel, nu)
    return {**basis, "status": "ok", "tekst": nette, "melding": None, "logbestand": logbestand}
