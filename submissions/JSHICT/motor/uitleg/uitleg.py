"""leg_uit(): van een uitkomst naar een gecontroleerde uitleg, of een nette melding."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Callable

import yaml

from .. import REGELS_DIR, TEAM_DIR
from . import greenpt, nepmodel
from .controle import Afgekeurd, controleer
from .invoer import VERSTUURD_IN_EEN_ZIN, schone_invoer, toegestane_ids

NEPMODEL_VARIABELE = "INKOOPTAFEL_NEPMODEL"
LOGMAP = TEAM_DIR / "logboek"
ENV_PAD = TEAM_DIR / ".env"


class OngeldigeUitkomst(ValueError):
    pass


def instellingen() -> dict:
    with open(REGELS_DIR / "ai.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["uitleg"]


def berichten_voor(invoer: dict, inst: dict) -> list[dict]:
    prompt = (REGELS_DIR / inst["prompt"]).read_text(encoding="utf-8")
    return [{"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(invoer, ensure_ascii=False)}]


def nepmodel_aan(omgeving=None) -> bool:
    omgeving = os.environ if omgeving is None else omgeving
    return (omgeving.get(NEPMODEL_VARIABELE) or "").strip() == "1"


def _controleer_uitkomst(uitkomst) -> None:
    if not isinstance(uitkomst, dict):
        raise OngeldigeUitkomst("stuur een uitkomst van de motor mee (een JSON-object)")
    for veld in ("niveau", "tellers", "eisen", "actielijst", "controleren", "weggelaten"):
        if veld not in uitkomst:
            raise OngeldigeUitkomst(f"dit is geen uitkomst van de motor: het veld '{veld}' ontbreekt")
    if (uitkomst.get("meta") or {}).get("voorbeeld"):
        raise OngeldigeUitkomst("dit is een voorbeeldbestand, geen uitkomst van de motor; "
                                "kies een testaankoop om een uitleg te vragen")


def _log(logmap: Path, regel: dict, nu: datetime) -> str:
    logmap.mkdir(parents=True, exist_ok=True)
    pad = logmap / f"greenpt-{nu:%Y%m%d}.jsonl"
    with open(pad, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(regel, ensure_ascii=False) + "\n")
    return pad.name


def _als_antwoord(ruw) -> greenpt.Antwoord:
    """Een aanroep mag een Antwoord teruggeven of alleen de tekst (het nepmodel, de tests)."""
    return ruw if isinstance(ruw, greenpt.Antwoord) else greenpt.Antwoord(tekst=ruw or "")


def _uitgelopen(antwoord: greenpt.Antwoord, max_tokens: int) -> str | None:
    """De reden als het model stopte omdat zijn ruimte op was, anders None."""
    if antwoord.finish_reason == "length":
        extra = f", waarvan {antwoord.denktokens} om na te denken" if antwoord.denktokens else ""
        return (f"het gebruikte alle {max_tokens} tokens{extra} en stopte voordat het antwoord af "
                "was (finish_reason 'length')")
    if not antwoord.tekst.strip() and antwoord.denktokens:
        return (f"het gebruikte {antwoord.denktokens} tokens om na te denken en gaf daarna geen "
                "antwoord")
    return None


def leg_uit(uitkomst: dict, *, roep: Callable[[dict, str, list], str] | None = None,
            sleutel: Callable[[], str | None] | None = None, nep: bool | None = None,
            logmap: Path | None = None, nu: datetime | None = None) -> dict:
    """Vraag een uitleg. Verandert de uitkomst nooit. Geeft altijd een dict met 'status'.

    status: ok | geen_sleutel | niet_bereikbaar | afgekeurd
    """
    _controleer_uitkomst(uitkomst)
    inst = instellingen()
    nep = nepmodel_aan() if nep is None else nep
    nu = nu or datetime.now().astimezone()
    logmap = logmap or LOGMAP

    invoer = schone_invoer(copy.deepcopy(uitkomst))
    berichten = berichten_voor(invoer, inst)
    model = nepmodel.NAAM if nep else inst["model"]
    basis = {"model": model, "nepmodel": nep, "verstuurd": VERSTUURD_IN_EEN_ZIN}

    if nep:
        aanroep = lambda _inst, _sleutel, ber: nepmodel.antwoord(ber)  # noqa: E731
        geheim = "nep"
    else:
        geheim = (sleutel or (lambda: greenpt.lees_sleutel(inst["sleutel_variabele"], ENV_PAD)))()
        if not geheim:
            return {**basis, "status": "geen_sleutel",
                    "melding": "Geen GreenPT-sleutel ingesteld. Er is niets verstuurd. De eisenset "
                               "hierboven is volledig; alleen de uitleg in gewone taal ontbreekt."}
        aanroep = roep or greenpt.roep_aan

    regel = {
        "tijd": nu.isoformat(timespec="seconds"),
        "model": model,
        "nepmodel": nep,
        "adres": None if nep else inst["adres"],
        "temperatuur": inst["temperatuur"],
        "max_tokens": inst["max_tokens"],
        "denken": inst.get("denken"),
        "antwoordvorm": inst.get("antwoordvorm"),
        "prompt": f"regels/{inst['prompt']}",
        "prompt_sha256": hashlib.sha256(berichten[0]["content"].encode("utf-8")).hexdigest(),
        "invoer": invoer,
        "antwoord": None,
        "finish_reason": None,
        "usage": None,
        "controle": None,
    }
    try:
        antwoord = _als_antwoord(aanroep(inst, geheim, berichten))
    except greenpt.NietBereikbaar as fout:
        regel["controle"] = {"geslaagd": False, "reden": f"niet bereikbaar: {fout}"}
        _log(logmap, regel, nu)
        return {**basis, "status": "niet_bereikbaar",
                "melding": f"GreenPT niet bereikbaar ({fout}). De eisenset hierboven is volledig; "
                           "alleen de uitleg in gewone taal ontbreekt."}

    ruw = antwoord.tekst
    regel["antwoord"] = ruw
    regel["finish_reason"] = antwoord.finish_reason
    regel["usage"] = antwoord.usage or None
    uitgelopen = _uitgelopen(antwoord, inst["max_tokens"])
    if uitgelopen:
        regel["controle"] = {"geslaagd": False, "reden": uitgelopen}
        _log(logmap, regel, nu)
        return {**basis, "status": "afgekeurd",
                "melding": f"Het model liep uit zijn ruimte: {uitgelopen}. Er is niets getoond. De "
                           "eisenset hierboven is volledig; alleen de uitleg in gewone taal ontbreekt."}
    try:
        uitleg = controleer(ruw, toegestane_ids(invoer), inst["samenvatting_max_woorden"], invoer=invoer)
    except Afgekeurd as fout:
        regel["controle"] = {"geslaagd": False, "reden": str(fout)}
        _log(logmap, regel, nu)
        return {**basis, "status": "afgekeurd",
                "melding": f"De uitleg kwam niet door de controle: {fout}. Het antwoord is weggegooid."}
    regel["controle"] = {"geslaagd": True, "reden": None}
    logbestand = _log(logmap, regel, nu)
    return {**basis, "status": "ok", "melding": None, "logbestand": logbestand, **uitleg}
