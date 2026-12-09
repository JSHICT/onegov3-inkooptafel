"""Het impactblok van GreenPT omrekenen naar Wh en gram CO2.

GreenPT stuurt in de body van elk antwoord een veld 'impact' mee. Gemeten op 9 december 2026:

    {"version": "20250922", "inferenceTime": {"total": 173, "unit": "ms"},
     "energy": {"total": 2602, "unit": "Wms"}, "emissions": {"total": 58, "unit": "ugCO2e"}}

Wms is wattmilliseconde: 2602 Wms = 2,602 Ws = 2,602 / 3600 Wh. ugCO2e is microgram.
Een eenheid die we niet kennen, rekenen we niet om: dan is de waarde null. Liever niets dan een
getal dat een factor duizend scheelt. Ontbreekt het blok, dan zijn de waarden ook null.
"""

from __future__ import annotations

# Naar Wh. Ws (= joule) / 3600; Wms / 3600 / 1000.
ENERGIE_NAAR_WH = {
    "wh": 1.0, "kwh": 1000.0, "mwh": 0.001,
    "ws": 1 / 3600, "j": 1 / 3600, "kj": 1000 / 3600,
    "wms": 1 / 3_600_000,
}
# Naar gram CO2-equivalent.
CO2_NAAR_GRAM = {
    "gco2e": 1.0, "gco2": 1.0, "g": 1.0,
    "kgco2e": 1000.0, "kgco2": 1000.0,
    "mgco2e": 0.001, "mgco2": 0.001,
    "ugco2e": 1e-6, "ugco2": 1e-6, "µgco2e": 1e-6, "µgco2": 1e-6,
}


def _waarde(blok, tabel: dict) -> float | None:
    if not isinstance(blok, dict):
        return None
    totaal, eenheid = blok.get("total"), blok.get("unit")
    if isinstance(totaal, bool) or not isinstance(totaal, (int, float)) or not isinstance(eenheid, str):
        return None
    factor = tabel.get(eenheid.strip().lower().replace("μ", "µ"))
    return None if factor is None else totaal * factor


def omrekenen(impact: dict | None, usage: dict | None, duur_ms: int) -> dict:
    """Het 'impact'-blok van het contract met het scherm."""
    impact = impact if isinstance(impact, dict) else {}
    usage = usage if isinstance(usage, dict) else {}
    tijd = impact.get("inferenceTime")
    rekentijd = None
    if isinstance(tijd, dict) and str(tijd.get("unit", "")).lower() == "ms" \
            and isinstance(tijd.get("total"), (int, float)):
        rekentijd = int(tijd["total"])
    versie = impact.get("version")
    return {
        "duur_ms": int(duur_ms),
        "rekentijd_ms": rekentijd,
        "tokens_in": usage.get("prompt_tokens") if isinstance(usage.get("prompt_tokens"), int) else None,
        "tokens_uit": usage.get("completion_tokens") if isinstance(usage.get("completion_tokens"), int) else None,
        "energie_wh": _waarde(impact.get("energy"), ENERGIE_NAAR_WH),
        "co2_gram": _waarde(impact.get("emissions"), CO2_NAAR_GRAM),
        "bron": f"GreenPT impact, versie {versie}" if versie else None,
    }
