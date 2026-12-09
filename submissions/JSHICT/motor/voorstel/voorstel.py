"""stel_voor(): van een omschrijving naar gecontroleerde voorstellen, of een nette melding."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import yaml

from .. import REGELS_DIR
from .. import database
from ..uitleg import greenpt
from ..uitleg.uitleg import ENV_PAD, LOGMAP, _uitgelopen, nepmodel_aan
from . import impact as impactmodule
from . import nepmodel
from .controle import Afgekeurd, controleer
from .vragen import alle_vragen, is_beantwoord, verborgen_vlaggen

# Wat er echt verstuurd wordt; berichten_voor() hieronder doet precies dit, en een test kijkt het na.
VERSTUURD_IN_EEN_ZIN = (
    "Naar GreenPT gaat alleen de omschrijving die u hier typt, met de vragen van dit scherm die nog "
    "open staan (ook als u 'weet ik niet' koos) en hun mogelijke antwoorden: ja of nee. Vragen die u "
    "al beantwoordde, gaan niet mee, en uw antwoorden ook niet. De vragen over de gevolgen van "
    "uitval, de noodoplossing en het soort proces gaan nooit mee: die beantwoordt u altijd zelf. Uw "
    "organisatie en de eisen gaan niet mee. Typ dus geen namen of andere persoonsgegevens in de "
    "omschrijving.")


class OngeldigeInvoer(ValueError):
    pass


def instellingen() -> dict:
    with open(REGELS_DIR / "ai.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["voorstel"]


def _lees_invoer(invoer, max_tekens: int) -> tuple[str, dict]:
    if not isinstance(invoer, dict):
        raise OngeldigeInvoer("stuur een JSON-object met 'omschrijving' en 'al_beantwoord'")
    omschrijving = invoer.get("omschrijving")
    if not isinstance(omschrijving, str) or not omschrijving.strip():
        raise OngeldigeInvoer("typ eerst een omschrijving van wat u koopt")
    if len(omschrijving) > max_tekens:
        raise OngeldigeInvoer(f"de omschrijving is te lang: hooguit {max_tekens} tekens, "
                              f"dit zijn er {len(omschrijving)}")
    al = invoer.get("al_beantwoord")
    al = {} if al is None else al
    if not isinstance(al, dict):
        raise OngeldigeInvoer("'al_beantwoord' moet een object zijn: vraag-id met antwoord")
    return omschrijving.strip(), al


def open_vragen(al_beantwoord: dict) -> tuple[list[dict], dict[str, str]]:
    """De vragen die naar het model gaan, en de vragen die worden overgeslagen (met reden)."""
    overslaan = {}
    for vraag, waarde in al_beantwoord.items():
        if is_beantwoord(waarde):
            overslaan[vraag] = "deze vraag is al beantwoord"
    for vraag in verborgen_vlaggen(al_beantwoord):
        overslaan.setdefault(vraag, "deze vraag verschijnt niet bij de antwoorden die u al gaf")
    vragen = [v for v in alle_vragen() if v["id"] not in overslaan]
    return vragen, overslaan


def berichten_voor(omschrijving: str, vragen: list[dict], inst: dict) -> list[dict]:
    prompt = (REGELS_DIR / inst["prompt"]).read_text(encoding="utf-8")
    naar_model = [{k: v[k] for k in ("id", "vraag", "uitleg", "waarden") if v.get(k)} for v in vragen]
    return [{"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps({"omschrijving": omschrijving, "vragen": naar_model},
                                                   ensure_ascii=False)}]


def _log(logmap: Path, regel: dict, nu: datetime) -> str:
    logmap.mkdir(parents=True, exist_ok=True)
    pad = logmap / f"voorstel-{nu:%Y%m%d}.jsonl"
    with open(pad, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(regel, ensure_ascii=False) + "\n")
    return pad.name


def _bewaar(logmap: Path, regel: dict, nu: datetime, inst: dict) -> tuple[str, int | None, list[int]]:
    """JSONL-logboek (zoals altijd) en daarnaast de lokale database (fail-soft, zie motor/database.py)."""
    naam = _log(logmap, regel, nu)
    aanroep_id, ids = database.bewaar_aanroep("voorstel", regel, logmap, extra={"aanbieder": inst["aanbieder"]})
    return naam, aanroep_id, ids


def stel_voor(invoer: dict, *, roep: Callable | None = None, sleutel: Callable[[], str | None] | None = None,
              nep: bool | None = None, logmap: Path | None = None, nu: datetime | None = None,
              inst: dict | None = None) -> dict:
    """Vraag voorstellen. Beslist niets en verandert niets. Geeft altijd een dict met 'status'.

    status: ok | geen_sleutel | niet_bereikbaar | afgekeurd
    """
    inst = inst or instellingen()
    omschrijving, al_beantwoord = _lees_invoer(invoer, inst["omschrijving_max_tekens"])
    nep = nepmodel_aan() if nep is None else nep
    nu = nu or datetime.now().astimezone()
    logmap = logmap or LOGMAP
    model = nepmodel.NAAM if nep else inst["model"]
    leeg_impact = impactmodule.omrekenen(None, None, 0)
    basis = {"model": model, "aanbieder": inst["aanbieder"], "nepmodel": nep,
             "verstuurd": VERSTUURD_IN_EEN_ZIN, "voorstellen": [], "weggegooid": [], "impact": leeg_impact,
             "aanroep_id": None}

    vragen, overslaan = open_vragen(al_beantwoord)
    if not vragen:
        return {**basis, "status": "ok", "melding": "Alle vragen zijn al beantwoord. Er is niets verstuurd."}

    if nep:
        aanroep = lambda _inst, _sleutel, ber: greenpt.Antwoord(  # noqa: E731
            tekst=nepmodel.antwoord(ber), finish_reason="stop", usage=dict(nepmodel.VOORBEELD_USAGE),
            impact=dict(nepmodel.VOORBEELD_IMPACT))
        geheim = "nep"
    else:
        geheim = (sleutel or (lambda: greenpt.lees_sleutel(inst["sleutel_variabele"], ENV_PAD)))()
        if not geheim:
            return {**basis, "status": "geen_sleutel",
                    "melding": "Geen GreenPT-sleutel ingesteld. Er is niets verstuurd. U kunt de vragen "
                               "gewoon zelf beantwoorden."}
        aanroep = roep or greenpt.roep_aan

    berichten = berichten_voor(omschrijving, vragen, inst)
    regel = {
        "tijd": nu.isoformat(timespec="seconds"), "model": model, "nepmodel": nep,
        "adres": None if nep else inst["adres"], "temperatuur": inst["temperatuur"],
        "max_tokens": inst["max_tokens"], "denken": inst.get("denken"), "antwoordvorm": inst.get("antwoordvorm"),
        "prompt": f"regels/{inst['prompt']}",
        "prompt_sha256": hashlib.sha256(berichten[0]["content"].encode("utf-8")).hexdigest(),
        "omschrijving": omschrijving, "al_beantwoord": al_beantwoord,
        "gevraagd": [v["id"] for v in vragen], "antwoord": None, "finish_reason": None,
        "usage": None, "impact_ruw": None, "impact": None, "controle": None,
    }
    begin = time.monotonic()
    try:
        ruw = aanroep(inst, geheim, berichten)
        antwoord = ruw if isinstance(ruw, greenpt.Antwoord) else greenpt.Antwoord(tekst=ruw or "")
    except greenpt.NietBereikbaar as fout:
        regel["controle"] = {"geslaagd": False, "reden": f"niet bereikbaar: {fout}"}
        _, basis["aanroep_id"], _ = _bewaar(logmap, regel, nu, inst)
        return {**basis, "status": "niet_bereikbaar",
                "melding": f"GreenPT niet bereikbaar ({fout}). U kunt de vragen gewoon zelf beantwoorden."}
    duur_ms = round((time.monotonic() - begin) * 1000)
    impact = impactmodule.omrekenen(antwoord.impact, antwoord.usage, duur_ms)
    if nep:
        impact["bron"] = "nepmodel: voorbeeldwaarden, geen meting"
    regel.update(antwoord=antwoord.tekst, finish_reason=antwoord.finish_reason, usage=antwoord.usage or None,
                 impact_ruw=antwoord.impact or None, impact=impact)
    basis["impact"] = impact

    uitgelopen = _uitgelopen(antwoord, inst["max_tokens"])
    if uitgelopen:
        regel["controle"] = {"geslaagd": False, "reden": uitgelopen}
        _, basis["aanroep_id"], _ = _bewaar(logmap, regel, nu, inst)
        return {**basis, "status": "afgekeurd",
                "melding": f"Het model liep uit zijn ruimte: {uitgelopen}. Er is niets voorgesteld."}
    try:
        goed, weg = controleer(antwoord.tekst, omschrijving, alle_vragen(), overslaan)
    except Afgekeurd as fout:
        regel["controle"] = {"geslaagd": False, "reden": str(fout)}
        _, basis["aanroep_id"], _ = _bewaar(logmap, regel, nu, inst)
        return {**basis, "status": "afgekeurd",
                "melding": f"Het voorstel kwam niet door de controle: {fout}. Er is niets voorgesteld."}
    if weg and not goed:
        regel["controle"] = {"geslaagd": False, "reden": "alle voorstellen weggegooid", "weggegooid": weg}
        _, basis["aanroep_id"], _ = _bewaar(logmap, regel, nu, inst)
        return {**basis, "status": "afgekeurd", "weggegooid": weg,
                "melding": "Geen enkel voorstel kwam door de controle. Er is niets voorgesteld."}
    regel["controle"] = {"geslaagd": True, "goedgekeurd": goed, "weggegooid": weg}
    logbestand, basis["aanroep_id"], ids = _bewaar(logmap, regel, nu, inst)
    # Elk voorstel krijgt zijn id uit de database, zodat het scherm later kan melden wat de
    # inkoper ermee deed (POST /api/voorstel/keuze). Faalt de database, dan is het id null.
    goed = [{**v, "id": ids[i] if i < len(ids) else None} for i, v in enumerate(goed)]
    melding = None if goed else "De omschrijving zegt niets over de open vragen. Er is niets voorgesteld."
    return {**basis, "status": "ok", "melding": melding, "voorstellen": goed, "weggegooid": weg,
            "logbestand": logbestand}
