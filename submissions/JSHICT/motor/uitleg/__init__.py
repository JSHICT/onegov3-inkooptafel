"""Plek B: een uitleg in gewone taal van een uitkomst, door een taalmodel via GreenPT.

Het model legt uit en beslist niets. Het vaste patroon (docs/MOTOR-EN-AI.md, par. 5):

  1. schone invoer      -> invoer.schone_invoer()   (alleen wat nodig is; geen aanschaftekst,
                                                     geen organisatie, geen eisteksten)
  2. vaste uitvoervorm  -> regels/prompts/uitleg.md vraagt om JSON
  3. controle erna      -> controle.controleer()    (gewone code, geen AI)
  4. mens bevestigt     -> er valt niets te bevestigen: de uitleg verandert de selectie niet
  5. werkt zonder model -> leg_uit() geeft altijd een nette melding, nooit een stille fout
  6. vastgepind model, prompt als bestand, aanroepen gelogd -> regels/ai.yaml, logboek/

De enige functie die het netwerk op gaat is greenpt.roep_aan(). Die wordt alleen aangeroepen
vanuit leg_uit(), en leg_uit() alleen na een klik in het scherm (POST /api/uitleg).
"""

from .uitleg import leg_uit, NEPMODEL_VARIABELE
from .invoer import schone_invoer, VERSTUURD_IN_EEN_ZIN

__all__ = ["leg_uit", "schone_invoer", "VERSTUURD_IN_EEN_ZIN", "NEPMODEL_VARIABELE"]
