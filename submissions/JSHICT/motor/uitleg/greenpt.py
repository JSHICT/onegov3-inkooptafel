"""De aanroep van GreenPT, met urllib uit de standaardbibliotheek. Geen openai-pakket.

GreenPT is OpenAI-compatibel (https://docs.greenpt.ai/get-started):
  POST https://api.greenpt.ai/v1/chat/completions
  Authorization: Bearer <sleutel>
  {"model", "messages", "temperature", "max_tokens", "reasoning_effort", "response_format"}
    ->  choices[0].message.content, choices[0].finish_reason, usage

reasoning_effort en response_format: https://docs.greenpt.ai/reasoning. Zonder "none" denken
beide modellen eerst na, en dat denkwerk telt mee in max_tokens (zie regels/ai.yaml).
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Antwoord:
    """Wat er terugkomt: de tekst, waarom het model stopte, de tokens en het impactblok van
    GreenPT (energie en CO2 van deze aanroep; leeg als de dienst het niet meestuurt). Nooit de sleutel."""
    tekst: str
    finish_reason: str | None = None
    usage: dict = field(default_factory=dict)
    impact: dict = field(default_factory=dict)

    @property
    def denktokens(self) -> int:
        details = (self.usage or {}).get("completion_tokens_details") or {}
        return int(details.get("reasoning_tokens") or 0)


class GeenSleutel(Exception):
    pass


class NietBereikbaar(Exception):
    pass


def lees_sleutel(variabele: str, env_pad: Path, omgeving=None) -> str | None:
    """Uit de omgeving, anders uit .env (eigen kleine lezer, geen python-dotenv)."""
    omgeving = os.environ if omgeving is None else omgeving
    waarde = (omgeving.get(variabele) or "").strip()
    if waarde:
        return waarde
    if not env_pad.is_file():
        return None
    for regel in env_pad.read_text(encoding="utf-8").splitlines():
        regel = regel.strip()
        if not regel or regel.startswith("#") or "=" not in regel:
            continue
        naam, _, rest = regel.partition("=")
        naam = naam.strip()
        if naam.startswith("export "):
            naam = naam[7:].strip()
        if naam != variabele:
            continue
        rest = rest.strip()
        if len(rest) >= 2 and rest[0] == rest[-1] and rest[0] in "\"'":
            rest = rest[1:-1]
        return rest.strip() or None
    return None


def body_voor(instellingen: dict, berichten: list[dict]) -> dict:
    """De body van de aanroep, uit regels/ai.yaml. Los, zodat de tests hem kunnen nakijken."""
    body = {
        "model": instellingen["model"],
        "messages": berichten,
        "temperature": instellingen["temperatuur"],
        "max_tokens": instellingen["max_tokens"],
        "stream": False,
    }
    if instellingen.get("denken"):
        body["reasoning_effort"] = instellingen["denken"]
    if instellingen.get("antwoordvorm"):
        body["response_format"] = {"type": instellingen["antwoordvorm"]}
    return body


def roep_aan(instellingen: dict, sleutel: str, berichten: list[dict]) -> Antwoord:
    """Eén chat-aanroep. Geeft een Antwoord terug, of gooit NietBereikbaar."""
    body = json.dumps(body_voor(instellingen, berichten)).encode("utf-8")
    verzoek = urllib.request.Request(
        instellingen["adres"], data=body, method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {sleutel}"})
    try:
        with urllib.request.urlopen(verzoek, timeout=instellingen["wachttijd_seconden"]) as r:
            data = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as fout:
        uitleg = {401: "de sleutel wordt niet geaccepteerd", 402: "er is geen tegoed meer",
                  429: "te veel aanvragen, probeer het zo opnieuw",
                  503: "de dienst is tijdelijk vol", 504: "het model reageerde niet op tijd"}
        raise NietBereikbaar(f"HTTP {fout.code}: {uitleg.get(fout.code, 'onverwachte fout')}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as fout:
        raise NietBereikbaar(f"geen verbinding ({type(fout).__name__})") from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise NietBereikbaar("het antwoord van de dienst was geen JSON") from None
    try:
        keuze = data["choices"][0]
        tekst = keuze["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        raise NietBereikbaar("het antwoord van de dienst had een onbekende vorm") from None
    usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    impact = data.get("impact") if isinstance(data.get("impact"), dict) else {}
    return Antwoord(tekst=tekst, finish_reason=keuze.get("finish_reason"), usage=usage, impact=impact)
