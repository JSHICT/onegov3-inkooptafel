"""De aanroep van GreenPT, met urllib uit de standaardbibliotheek. Geen openai-pakket.

GreenPT is OpenAI-compatibel (https://docs.greenpt.ai/get-started):
  POST https://api.greenpt.ai/v1/chat/completions
  Authorization: Bearer <sleutel>
  {"model", "messages", "temperature", "max_tokens"}  ->  choices[0].message.content
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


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


def roep_aan(instellingen: dict, sleutel: str, berichten: list[dict]) -> str:
    """Eén chat-aanroep. Geeft de tekst van het antwoord terug, of gooit NietBereikbaar."""
    body = json.dumps({
        "model": instellingen["model"],
        "messages": berichten,
        "temperature": instellingen["temperatuur"],
        "max_tokens": instellingen["max_tokens"],
        "stream": False,
    }).encode("utf-8")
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
        return data["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        raise NietBereikbaar("het antwoord van de dienst had een onbekende vorm") from None
