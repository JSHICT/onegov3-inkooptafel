# Uitkomsten van de acht testaankopen

Opnieuw maken: `python uitkomsten/maak.py` vanuit `submissions/JSHICT` (Node is nodig voor de Markdown).

Elke rij is één doorgerekende aankoop uit `cases/`. *Bestek* is wat als eis in de aanbesteding komt, *actielijst* wat de opdrachtgever zelf regelt, *controleren* wat open blijft tot een vraag beantwoord is. *Weggelaten* staat uitgesplitst: door het SEAL-niveau, of doordat de eis niet over deze aankoop gaat.

| Aankoop | Niveau | Bestek | Actielijst | Controleren | Weg door niveau | Weg door scope | Bestanden |
|---|---|---:|---:|---:|---:|---:|---|
| BAG-applicatie (SEAL-3) | SEAL-3 | 38 | 21 | 2 | 41 | 12 | [bag-purmerend-seal3.md](bag-purmerend-seal3.md) · [json](bag-purmerend-seal3.json) |
| BAG-applicatie | SEAL-2 | 17 | 12 | 0 | 85 | 0 | [bag-purmerend.md](bag-purmerend.md) · [json](bag-purmerend.json) |
| Forensische applicatie | SEAL-3 | 37 | 19 | 10 | 41 | 7 | [ggd-forensisch.md](ggd-forensisch.md) · [json](ggd-forensisch.json) |
| Forensische applicatie, zwaar | SEAL-4 | 87 | 27 | 0 | 0 | 0 | [menging-ggd-ai-bestuur-seal4.md](menging-ggd-ai-bestuur-seal4.md) · [json](menging-ggd-ai-bestuur-seal4.json) |
| Hosting zonder cloud | SEAL-3 | 38 | 23 | 0 | 41 | 12 | [menging-hosting-zonder-cloud.md](menging-hosting-zonder-cloud.md) · [json](menging-hosting-zonder-cloud.json) |
| Cloud-kantoorsuite | SEAL-3 | 38 | 20 | 4 | 41 | 11 | [menging-kantoorsuite-cloud.md](menging-kantoorsuite-cloud.md) · [json](menging-kantoorsuite-cloud.json) |
| Planningssoftware, eigen beheer | SEAL-2 | 4 | 20 | 0 | 85 | 5 | [menging-zelf-beheerd-zonder-persoonsgegevens.md](menging-zelf-beheerd-zonder-persoonsgegevens.md) · [json](menging-zelf-beheerd-zonder-persoonsgegevens.json) |
| Licenties via wederverkoper | SEAL-3 | 10 | 38 | 8 | 41 | 17 | [reseller-ggd-hn.md](reseller-ggd-hn.md) · [json](reseller-ggd-hn.json) |

De bibliotheek telt 114 eisen; bestek, actielijst, controleren en weggelaten tellen samen altijd tot dat aantal op.

## De vijf verschillen tussen de BAG-applicatie en de forensische applicatie

Allebei komen ze uit op SEAL-3, dus het niveau laat ze niet verschillen. Wat ze wel verschillend maakt, is de scope: bij de BAG is beantwoord dat er geen bijzondere gegevens in zitten en dat het proces niet kritiek is; bij de forensische applicatie is dat nog niet beantwoord, en dan blijft een eis staan tot iemand het uitzoekt. Daardoor vallen deze eisen bij de BAG weg en bij de GGD niet.

- **SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist**  
  Bij de forensische applicatie: bestek. Bij de BAG weggelaten (scope): Er zitten geen bijzondere of geheime gegevens in. Deze extra controles, zoals pseudonimisering en het scheiden van datasets, zijn bedoeld voor gevoelige gegevens.
- **SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens**  
  Bij de forensische applicatie: bestek. Bij de BAG weggelaten (scope): Er zitten geen bijzondere gegevens in en het proces is niet kritiek.
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Bij de forensische applicatie: controleren. Bij de BAG weggelaten (scope): Het proces is niet kritiek en de gegevens zijn niet bijzonder gevoelig.
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Bij de forensische applicatie: controleren. Bij de BAG weggelaten (scope): Het proces is niet kritiek. Een tweede, uitgewerkte uitwijkroute is alleen voor kritieke onderdelen bedoeld.
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Bij de forensische applicatie: controleren. Bij de BAG weggelaten (scope): Het proces is niet kritiek. Deze Wwke-eis is bedoeld voor voorzieningen met verhoogde continuïteitsimpact.

Bij de BAG zijn er ook twijfelgevallen. Daar klopt een deel van de voorwaarde niet, maar dat deel rust op een bron die zegt dat de maatregel niet voor iedere dienst geldt. Zulke eisen vallen niet weg; ze staan bij controleren (`bij_twijfel` in `regels/voorwaarden.yaml`):

- **SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde**  
  Bij de forensische applicatie: controleren. Bij de BAG controleren: Er zitten geen bijzondere of geheime gegevens in. Toch valt deze eis niet zomaar weg: de ABRO zegt dat deze maatregel niet voor iedere dienst nodig is, alleen waar nationale veiligheidsbelangen, bijzondere opdrachten of iets vergelijkbaars daarom vragen. Ga na of uw aankoop zo'n geval is.
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  Bij de forensische applicatie: controleren. Bij de BAG controleren: Er zitten geen gevoelige gegevens in en het proces is niet kritiek. Toch valt deze eis niet zomaar weg: de ABRO zegt dat deze maatregel niet voor iedere dienst nodig is, alleen waar nationale veiligheidsbelangen, bijzondere opdrachten of iets vergelijkbaars daarom vragen. Ga na of uw aankoop zo'n geval is.

Andersom is er geen enkel verschil: er is geen eis die bij de BAG meetelt en bij de forensische applicatie wegvalt.

---

De eis-ID's, titels, teksten en bronnen komen uit `data/svb-maatregelen.yaml` en `submissions/JSHICT/regels/extra-eisen.yaml`. De keuzes komen uit de regels in `submissions/JSHICT/regels/`; geen eis is door een taalmodel gekozen.
