# Eisen voor digitale autonomie — Licenties via wederverkoper

- Aanschaf: Raamovereenkomst met een wederverkoper voor licenties op standaardsoftware
- Organisatie: GGD Hollands Noorden
- Niveau: SEAL-3 (indicatief, voorzichtig)

## Hoe het niveau tot stand kwam

Profiel B -> SEAL-3. Nog niet bekend: kritiek_proces. Regel 'kritiek proces' kan dan kloppen, dus de motor kiest voorzichtig profiel B. Zoek het uit; daarna kan het niveau lager uitkomen.

Profiel: proceskritikaliteit onbekend, beschikbaarheid nog niet bepaald, integriteit nog niet bepaald, vertrouwelijkheid onbekend.
- proceskritikaliteit onbekend: gevolg of noodoplossing onbekend: laten uitzoeken
- V onbekend: bepaald door V5

## Samenvatting

| | Aantal |
|---|---|
| Van toepassing | 10 |
| Weggelaten | 58 |
| Te controleren | 8 |
| Wat u zelf regelt | 38 |
| Bibliotheek | 114 |

## Eisen die van toepassing zijn

Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past.

### Operationeel (5)

#### SVB-A-OS-05 — Jurisdictionele context beoordeeld

Voor de leverancier, verwerker, relevante onderaannemers, supportketen en contractuele leveringsketen is vastgesteld welk recht van toepassing is, welke jurisdicties feitelijk kunnen doorwerken en of sprake is van materiële blootstelling aan niet-EU/EER-bevoegdheden, sanctieregimes of leveringsbeperkingen.

- Soort eis: referentie
- bron: EU | SOV-2 | SEAL-1/2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: De tekst noemt uitdrukkelijk ook de "contractuele leveringsketen", dus hij geldt ook bij alleen licenties.

#### SVB-A-OS-06 — Eigendom en zeggenschap leverancier inzichtelijk

Eigendom, zeggenschap, moedermaatschappij, kritieke onderaannemers, supportmodel en relevante change-of-control-risico's zijn op basisniveau inzichtelijk en worden betrokken bij de plaatsings- en risicoafweging.

- Soort eis: referentie
- bron: EU | SOV-1 / SOV-5 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-B-OS-05 — Ketentransparantie toeleveranciers verplicht

Voorafgaand aan en tijdens de looptijd is ketentransparantie over toeleveranciers verplicht; beveiligingseisen werken door in de supply chain en de beveiliging van toeleveringsketens is expliciet onderdeel van de risicoanalyse.

- Soort eis: baseline
- bron: BIO2 | 5.21.02 t/m 5.21.05 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-OS-09 — Service delivery chain aantoonbaar inzichtelijk

Voor kritieke leveranciers, onderaannemers, supportpartijen, softwareleveranciers en beheerketenpartijen is de service delivery chain aantoonbaar inzichtelijk, inclusief locatie, jurisdictie, toegangspaden, afhankelijkheden, auditrechten en meldplichten bij materiële wijzigingen.

- Soort eis: referentie
- bron: EU | SOV-5 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-OS-10 — Wijzigingen eigendom, zeggenschap en control plane gemeld

Wijzigingen in eigendom, zeggenschap, financiering, onderaanneming, supportmodel, control plane, sanctiepositie of toepasselijk recht worden vooraf of onverwijld gemeld en beoordeeld op soevereiniteitsimpact.

- Soort eis: referentie
- bron: EU | SOV-1 / SOV-2 / SOV-5 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

### Technologisch (5)

#### SVB-A-TS-01 — Exit-strategie vastgelegd in contract

Voorafgaand aan contractering wordt beoordeeld of leveranciersafhankelijkheid beheersbaar is; een expliciet uitgewerkte exit-strategie is vast onderdeel van het contract.

- Soort eis: baseline
- bron: BIO2 | 5.20.06 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis. Ook bij licenties word je afhankelijk.

#### SVB-A-TS-06 — Gebruik van standaarden en interoperabiliteit geborgd

Gebruik van standaarden en interoperabiliteit wordt in sourcing geborgd; de mate van overdraagbaarheid van diensten wordt expliciet meegenomen in de keuze van de sourcing-leveringsvorm.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 2.2 / 2.6 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-B-TS-01 — Opdrachtspecifieke architectuur beschikbaar

Voor Profiel B-voorzieningen met verhoogde afhankelijkheid, gegevensgevoeligheid of continuïteitsimpact is een actuele opdrachtspecifieke architectuur beschikbaar. Deze bevat ten minste de relevante locaties van verwerking, opslag, transport, beheeractiviteiten, gebruikte infrastructuur- en systeemcomponenten, toegewezen IT-functies, beheerketens en materiële subverwerkers.

- Soort eis: referentie
- bron: ABRO | 5.3.1 | referentiepunt / versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-TS-02 — Leverancier ondersteunt exit- en retransitiestrategie

Voor Profiel B-voorzieningen ondersteunt de leverancier de exit- en retransitiestrategie van de organisatie met actuele documentatie, overdraagbare configuratie- en datainformatie, redelijke medewerking, testbare overdrachtsafspraken en inzicht in afhankelijkheden die exit kunnen belemmeren.

- Soort eis: referentie
- bron: ABRO | 5.5.3 | referentiepunt / versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-TS-09 — Lock-in actief beperkt via portabiliteit en overdraagbaarheid

Lock-in wordt actief beperkt via interoperabiliteit, overdraagbaarheid, beheersing van huidige en toekomstige retransitierisico's en maatregelen om continuïteit tijdens overdracht te waarborgen.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.4 / 4.1 / 4.2 / 4.3 / 5.2 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

## Weggelaten, en waarom

Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Achter elke reden staat waardoor hij wegvalt: door het SEAL-niveau, of doordat hij niet over deze aankoop gaat.

- **SVB-A-DS-03 — Verwerking en datalocatie contractueel herleidbaar**  
  U koopt alleen licenties. Uw gegevens staan niet bij de leverancier, dus er zijn geen opslag en datalocatie om contractueel vast te leggen. _(gaat niet over deze aankoop)_
- **SVB-A-DS-08 — Monitoring opslag overheidsdata door externe leveranciers**  
  Geen leverancier slaat uw gegevens op, dus er valt niets te monitoren. _(gaat niet over deze aankoop)_
- **SVB-A-OS-01 — Jaarlijkse leverancierscontrole en auditrecht**  
  De leverancier beheert niets voor u. Een jaarlijkse beveiligingsaudit (ISO 27001, SOC 2) bij een wederverkoper van licenties toetst niets wat u raakt. _(gaat niet over deze aankoop)_
- **SVB-A-TS-07 — Formeel exit-plan en uitwijkmogelijkheden bij uitbesteding**  
  U besteedt geen dienst uit maar koopt licenties, dus deze voorwaarde voor uitbesteding is niet aan de orde. Het gewone exitplan (SVB-A-TS-04) blijft wel staan. _(gaat niet over deze aankoop)_
- **SVB-B-DS-01 — Data inclusief metadata binnen EER — contractueel en technisch**  
  De dienst is geen clouddienst. Deze eis gaat over de EER-locatie van een clouddienst. _(gaat niet over deze aankoop)_
- **SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde**  
  De dienst is geen clouddienst; er is geen cloudaanbieder die sleutels zou beheren. _(gaat niet over deze aankoop)_
- **SVB-B-DS-05 — Aanvullende transparantie bij support- en beheerdata-toegang**  
  De leverancier heeft geen beheer- of supporttoegang tot uw gegevens. _(gaat niet over deze aankoop)_
- **SVB-B-DS-08 — Klantdata exclusief binnen EU — technisch verifieerbaar**  
  De leverancier beheert de dienst niet, dus heeft hij geen toegang tot uw gegevens. _(gaat niet over deze aankoop)_
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  De dienst is geen clouddienst. Deze risicoanalyse gaat over het gebruik van een clouddienst. _(gaat niet over deze aankoop)_
- **SVB-B-OS-02 — SOC 2 Type II of gelijkwaardig, plus CSA CCM-implementatie**  
  De dienst is geen clouddienst. De Cloud Controls Matrix gaat over clouddiensten; de gewone audit bij de leverancier (SVB-A-OS-01) blijft staan. _(gaat niet over deze aankoop)_
- **SVB-B-OS-12 — Volledige service delivery chain vanuit Europees grondgebied**  
  De leverancier beheert de dienst niet, dus er is geen leveringsketen van beheer om te lokaliseren. _(gaat niet over deze aankoop)_
- **SVB-B-OS-13 — Operationele soevereiniteitseisen in inkoopcriteria**  
  Uw bestuur heeft geen extra autonomie gevraagd. Deze EuroStack-eis is bedoeld voor strategische inkoop. _(gaat niet over deze aankoop)_
- **SVB-B-OS-15 — Dreigingsanalyse statelijke actoren expliciet betrokken**  
  Dit is een eigen aanscherping van de SVB bovenop de externe bronnen. Die gebruikt u alleen als uw organisatie zelf extra eisen wil. _(gaat niet over deze aankoop)_
- **SVB-B-OS-16 — Forensische ondersteuning contractueel geregeld**  
  De leverancier beheert de dienst niet, dus hij heeft geen loggegevens voor onderzoek. _(gaat niet over deze aankoop)_
- **SVB-B-TS-03 — CSP-beleid voor clouddienstenselectie en -beëindiging**  
  U koopt geen clouddienst. Deze aankoop raakt uw beleid voor cloudaanbieders niet. _(gaat niet over deze aankoop)_
- **SVB-B-TS-07 — Open standaarden en open-source ter beperking lock-in**  
  Uw bestuur heeft geen extra autonomie gevraagd. Deze EuroStack-eis vraagt "overwegend open-source software"; als harde eis sluit dat veel aanbieders uit. Open standaarden blijven geborgd via SVB-A-TS-06. _(gaat niet over deze aankoop)_
- **SVB-C-DS-01 — Nederland als voorkeurslocatie voor kroonjuweel-data**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-02 — Sleutelbeheer bij organisatie — BYOK/HYOK/HSM/dual control**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-03 — Cryptografie en cryptografische continuïteit verzwaard**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-04 — Bestuurlijke governance bij informatieverzoeken en eigendomswijzigingen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-05 — Maximale regie op toegang en verwerking kroonjuwelen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-06 — AI-verwerking Profiel C maximaal of selectief gescheiden beheerst**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-07 — Sovereignty washing voorkomen — volledige datacontrole inclusief metadata**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-08 — Verzwaarde contracteisen onderaannemers als harde voorwaarde**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-DS-09 — Cryptografische behendigheid voor trust anchors**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-01 — Public cloud Profiel C: aantoonbaar of alternatieve plaatsing**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-02 — Beheer op afstand maximaal beperkt en volledig herleidbaar**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-03 — Leveranciers en afhankelijkheden volledig zichtbaar per te beschermen belang**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-04 — Eigendom en zeggenschap meldplichtig bij wijzigingen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-05 — Speciale bevoegdheden kwartaalbeoordeling, externe toegang strikt tijdelijk**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-06 — Wettelijke CSIRT-meldingen en CVD-procedure ingericht**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-07 — Bestuurlijke besluitplicht bij change of control kritieke categorie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-08 — Kritieke beheer- en supporttaken onder zwaardere organisatie/EU-regie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-09 — Security operations Profiel C onder maximale of gescheiden organisatie/EU-regie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-10 — Jurisdiction & Governance als knock-outcriterium**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-11 — Vitale dienstverlening alleen onder strikte voorwaarden uitbesteed**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-12 — Geschiktheidstest en risicoanalyse bij overname leverancier**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-13 — Forensische toegang onafhankelijk van leveranciersmedewerking geborgd**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-14 — Dreigingsinformatie kroonjuwelen leidt tot versnelde besluitvorming**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-15 — Expliciete beoordeling leveranciers met onaanvaardbare risico's**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-16 — Langdurige uitvalscenario's uitgewerkt voor kroonjuwelen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-17 — Kritieke afhankelijkheden niet volledig bij één onbeheersbare partij**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-18 — Crisisbestendige regie- en escalatieafspraken voor geselecteerde voorzieningen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-OS-19 — Periodieke rapportage crisisbestendigheid Profiel C**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-01 — Aantoonbare leveranciersondersteuning exit, architectuurtransparantie en toetsing**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-02 — Exit kroonjuwelen verbonden met hersteldoelen en getoetst herstelvermogen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-03 — Portabiliteit-by-design; leveranciersafhankelijkheden op expliciet besluit**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-04 — Aantoonbaar alternatief landingpad, second source of gescheiden voorziening**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-05 — Sovereign prison niet geaccepteerd voor kritieke digitale voorzieningen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-06 — Minimumniveaus soevereiniteit als technische specificaties in aanbesteding**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-07 — Exit-plannen periodiek getest**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-08 — Dubbele dijkbewaking bij overdracht dienstverlening**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-09 — Aanvullende organisatie-eisen bij hoge bestuurlijke impactanalyse**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-10 — Noodvoorzieningen en crisiscommunicatie voor trust anchors ingericht**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-11 — Kritieke beheerrollen en privileged access gescheiden en zwaarder gemonitord**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-12 — Aantoonbaar uitvoerbaar uitwijk- en doorstartpad voor kritieke componenten**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **SVB-C-TS-13 — Hersteldata kroonjuwelen niet volledig afhankelijk van één leverancier**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-3. _(valt weg door het niveau)_
- **JSHICT-AVG-28 — Verwerkersovereenkomst volgens artikel 28 AVG**  
  De leverancier beheert de dienst niet; u verwerkt de persoonsgegevens zelf. Er is dan geen verwerker, dus artikel 28 AVG vraagt geen verwerkersovereenkomst met deze leverancier. _(gaat niet over deze aankoop)_

## Controleren

Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.

- **SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist**  
  Blijft staan omdat nog niet bekend is of er bijzondere of geheime gegevens in zitten. Is het antwoord nee, dan valt hij weg: Er zitten geen bijzondere of geheime gegevens in. Deze extra controles, zoals pseudonimisering en het scheiden van datasets, zijn bedoeld voor gevoelige gegevens.
- **SVB-B-DS-07 — AI-diensten: datagebruik contractueel en technisch beheerst**  
  Blijft staan omdat nog niet bekend is of er AI in de dienst zit. Is het antwoord nee, dan valt hij weg: Er zit geen AI in deze dienst.
- **SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens**  
  Blijft staan omdat nog niet bekend is of er bijzondere of geheime gegevens in zitten en het proces kritiek is. Is het antwoord nee, dan valt hij weg: Er zitten geen bijzondere gegevens in en het proces is niet kritiek.
- **SVB-B-OS-20 — Ernstige verstoringen geïdentificeerd voor continuïteitskritieke voorzieningen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en de dienst hangt niet in een keten. Deze eis komt uit de Wwke en is volgens de bron geen algemene basis.
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Blijft staan omdat nog niet bekend is of er bijzondere of geheime gegevens in zitten en het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en de gegevens zijn niet bijzonder gevoelig.
- **SVB-B-OS-22 — Ketenafspraken over escalatie en herstelondersteuning**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en de dienst hangt niet in een keten. Deze eis komt uit de Wwke en is volgens de bron geen algemene basis.
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek. Een tweede, uitgewerkte uitwijkroute is alleen voor kritieke onderdelen bedoeld.
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek. Deze Wwke-eis is bedoeld voor voorzieningen met verhoogde continuïteitsimpact.

## Wat u zelf regelt

Deze eisen gaan over uw eigen organisatie, niet over de leverancier. Ze horen niet in het bestek, maar wel op uw actielijst.

- **SVB-A-DS-01 — Informatiebeveiliging en toegangsbeperking**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-02 — Basislogging ingericht**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-04 — Inzicht in verwerkte gegevenscategorieën**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-05 — Lifecycle-controls voor data**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-06 — Privileged access op data beperkt en gelogd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-07 — BIA en PIA als onderdeel risicoanalyse**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-09 — Risicoanalyse, classificatie en cryptografie vastgesteld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-02 — Incidentafhandelingsproces ingericht**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-03 — Rollen, verantwoordelijkheden en escalatiepaden vastgelegd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-04 — Incidentafhandeling, logging en monitoring basisniveau**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-07 — Sourcing-leveringsvorm sluit aan op regieorganisatie**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-08 — Financiële status leveranciers periodiek gecontroleerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-09 — Incidentbehandeling schriftelijk vastgelegd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-10 — Dreigingsinformatie beoordeeld en gedocumenteerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-02 — Back-up en herstelbeleid ingericht**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-03 — Kritieke koppelingen en platformafhankelijkheden in kaart**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-04 — Minimaal exitplan aanwezig**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-05 — Leveranciersspecifieke afhankelijkheden zichtbaar gemaakt**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-08 — Bedrijfscontinuïteitsbeleid en herstelafspraken vastgesteld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-09 — Toegangsbeleid en assetbeheer vastgelegd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-DS-03 — Logintegriteit geborgd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-DS-04 — Cryptografiebeleid met sleutelbeheerverantwoordelijkheid**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-DS-10 — Classificatie en cryptografie gekoppeld aan workload-risicoanalyse**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-03 — Privileged access via PAM, herleidbaar naar individuen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-04 — Verzwaarde monitoring en logging met herleidbare detectie**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-06 — Jaarlijkse leveranciersbeoordeling op IB-eisen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-07 — Netwerktoegang externe leveranciers risicogestuurd en tijdelijk**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-08 — Extra governance op changes, incidenten en noodwijzigingen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-11 — Security operations onder voldoende organisatie/EU-regie**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-14 — Leveranciersconcentratie en financiële gezondheid bewaakt**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-17 — Toeleveranciersbeveiliging aantoonbaar beoordeeld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-18 — Beveiligingseisen toegepast bij verwerving en onderhoud**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-19 — Doeltreffendheid maatregelen periodiek geëvalueerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-04 — Hoog-risico kwetsbaarheden versneld gemitigeerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-05 — Aanvullende governance bij change of control**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-08 — Modulaire sourcing en multi-leverancier-aanpak**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-10 — MFA en beveiligde communicatie op beheer- en supportkanalen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-11 — Herstel- en continuïteitsmaatregelen aantoonbaar verbeterd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.

---

Bibliotheek: data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml.
Gegenereerd: met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert.
Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.
