"""Plek A: voorstellen voor de antwoorden, door een taalmodel via GreenPT, vóór de motor.

De inkoper beschrijft optioneel in eigen woorden wat hij koopt. Het model stelt daaruit antwoorden
voor op de vragen. Het model beslist niets: alleen een voorstel dat de inkoper zelf overneemt, gaat
naar de motor (POST /api/uitkomst). Hetzelfde patroon als plek B (motor/uitleg/):

  1. schone invoer      -> alleen de omschrijving en de vragen die nog open staan, met hun waarden
                           (niet de antwoorden die al gegeven zijn, geen organisatie, geen eisen)
  2. vaste uitvoervorm  -> regels/prompts/voorstel.md vraagt om JSON
  3. controle erna      -> controle.controleer(): bekende vraag, toegestane waarde, letterlijk citaat
  4. mens bevestigt     -> het scherm stuurt een voorstel pas door als de inkoper het overneemt
  5. werkt zonder model -> stel_voor() geeft altijd een nette melding, nooit een stille fout
  6. vastgepind model, prompt als bestand, aanroepen gelogd -> regels/ai.yaml, logboek/voorstel-*.jsonl

Bij elk antwoord rekent impact.py het impactblok van GreenPT om naar Wh en gram CO2.
"""

from .voorstel import VERSTUURD_IN_EEN_ZIN, OngeldigeInvoer, stel_voor

__all__ = ["stel_voor", "VERSTUURD_IN_EEN_ZIN", "OngeldigeInvoer"]
