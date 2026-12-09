# Eisen voor digitale autonomie — BAG-applicatie

- Aanschaf: Multi-tenant SaaS-applicatie voor de BAG voor vier gemeenten, met koppelingen, implementatie en hosting
- Organisatie: Gemeente Purmerend
- Niveau: SEAL-2 (indicatief)

## Hoe het niveau tot stand kwam

Profiel A -> SEAL-2, op grond van: geen verzwarende factor.

Profiel: proceskritikaliteit kern, beschikbaarheid 3, integriteit 4, vertrouwelijkheid vertrouwelijk.
- proceskritikaliteit kern: oordeel proceseigenaar
- B 3: bepaald door B1, B3, B4
- I 4: bepaald door I1, I5
- V vertrouwelijk: bepaald door V5

## Samenvatting

| | Aantal |
|---|---|
| Van toepassing | 17 |
| Weggelaten | 85 |
| Te controleren | 0 |
| Wat u zelf regelt | 12 |
| Bibliotheek | 114 |

## Eisen die van toepassing zijn

Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past.

### Data (6)

#### SVB-A-DS-01 — Informatiebeveiliging en toegangsbeperking

Informatie met specifiek belang wordt fysiek en/of logisch gescheiden; toegang blijft beperkt tot gebruikers die die informatie voor hun taak nodig hebben.

- Soort eis: baseline
- bron: BIO2 | 8.03.01 / 8.03.02 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: BIO2-basis. "Informatie met specifiek belang" is te vaag voor een vlag. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-02 — Basislogging ingericht

Logging wordt minimaal en herleidbaar ingericht, inclusief verplichte logelementen, overzicht van logbestanden en risicogedreven bewaartermijnen, mede afgestemd op langdurige aanwezigheid van aanvallers.

- Soort eis: baseline
- bron: BIO2 | 8.15.01 t/m 8.15.04 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: BIO2-basis; die "blijft in hogere profielen als basis gelden". · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-03 — Verwerking en datalocatie contractueel herleidbaar

Verwerking, opslag en toegang zijn contractueel en technisch herleidbaar ingericht binnen het gekozen juridische kader, inclusief expliciete vastlegging van datalocatie waar relevant.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-DS-05 — Lifecycle-controls voor data

Lifecycle-controls voor export, bewaartermijnen, vernietiging en beëindiging zijn vastgelegd en uitvoerbaar.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-6 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; export en vernietiging gelden ook als u zelf beheert. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-06 — Privileged access op data beperkt en gelogd

Privileged access op data en beheerfuncties is beperkt, gelogd en periodiek herbeoordeeld.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### JSHICT-AVG-28 — Verwerkersovereenkomst volgens artikel 28 AVG

De opdrachtnemer sluit met de opdrachtgever een verwerkersovereenkomst die voldoet aan artikel 28 AVG, en verwerkt persoonsgegevens alleen op schriftelijke instructie van de opdrachtgever.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: AVG | art. 28 lid 3
- Spoor: hoort bij SEAL-2 · wettelijke eis; de voorwaarde is de reikwijdte van de wet zelf · voorwaarde persoonsgegevens = ja: persoonsgegevens is ja -> ja · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

### Operationeel (7)

#### SVB-A-OS-01 — Jaarlijkse leverancierscontrole en auditrecht

Leveranciers tonen jaarlijks in opzet, bestaan en werking aan dat zij aan de gestelde eisen voldoen; de entiteit voert daarnaast zelfstandig validatieonderzoek uit en borgt de mogelijkheid tot externe audit.

- Soort eis: baseline
- bron: BIO2 | 5.20.03 / 5.20.04 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-OS-02 — Incidentafhandelingsproces ingericht

Er is een toegankelijk meldloket, een formele meldprocedure, expliciete proceseigenaarschap voor incidentoplossing, maandelijkse rapportage en koppeling met crisisbeheersing.

- Soort eis: baseline
- bron: BIO2 | 5.24.01 t/m 5.24.05 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-03 — Rollen, verantwoordelijkheden en escalatiepaden vastgelegd

Rollen, verantwoordelijkheden en escalatiepaden in de beheerketen zijn expliciet vastgelegd.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; er bestaat altijd een beheerketen. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-04 — Incidentafhandeling, logging en monitoring basisniveau

Incidentafhandeling, logging en monitoring zijn aantoonbaar ingericht op basisniveau.

- Soort eis: referentie
- bron: EU | SOV-4 / SOV-7 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-05 — Jurisdictionele context beoordeeld

Voor de leverancier, verwerker, relevante onderaannemers, supportketen en contractuele leveringsketen is vastgesteld welk recht van toepassing is, welke jurisdicties feitelijk kunnen doorwerken en of sprake is van materiële blootstelling aan niet-EU/EER-bevoegdheden, sanctieregimes of leveringsbeperkingen.

- Soort eis: referentie
- bron: EU | SOV-2 | SEAL-1/2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: De tekst noemt uitdrukkelijk ook de "contractuele leveringsketen", dus hij geldt ook bij alleen licenties.

#### SVB-A-OS-06 — Eigendom en zeggenschap leverancier inzichtelijk

Eigendom, zeggenschap, moedermaatschappij, kritieke onderaannemers, supportmodel en relevante change-of-control-risico's zijn op basisniveau inzichtelijk en worden betrokken bij de plaatsings- en risicoafweging.

- Soort eis: referentie
- bron: EU | SOV-1 / SOV-5 | SEAL-2 basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-A-OS-09 — Incidentbehandeling schriftelijk vastgelegd

Incidentenbehandeling is schriftelijk ingericht, inclusief detectie, registratie, opvolging, proportionele logging en vastlegging van leerpunten.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Incidentenbehandeling (Cbw art. 21 lid 3b; Cbb art. 8) | wettelijke ondergrens
- Spoor: hoort bij SEAL-2 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

### Technologisch (4)

#### SVB-A-TS-01 — Exit-strategie vastgelegd in contract

Voorafgaand aan contractering wordt beoordeeld of leveranciersafhankelijkheid beheersbaar is; een expliciet uitgewerkte exit-strategie is vast onderdeel van het contract.

- Soort eis: baseline
- bron: BIO2 | 5.20.06 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: BIO2-basis. Ook bij licenties word je afhankelijk.

#### SVB-A-TS-02 — Back-up en herstelbeleid ingericht

Back-upbeleid, expliciete RPO/RTO-afweging, gescheiden back-uplocatie en minimaal jaarlijkse hersteltest zijn verplicht ingericht.

- Soort eis: baseline
- bron: BIO2 | 8.13.01 t/m 8.13.04 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-TS-06 — Gebruik van standaarden en interoperabiliteit geborgd

Gebruik van standaarden en interoperabiliteit wordt in sourcing geborgd; de mate van overdraagbaarheid van diensten wordt expliciet meegenomen in de keuze van de sourcing-leveringsvorm.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 2.2 / 2.6 | basis
- Spoor: hoort bij SEAL-2 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-A-TS-09 — Toegangsbeleid en assetbeheer vastgelegd

Logische en fysieke toegang en het beheer van kritieke assets zijn beleidsmatig vastgelegd en aantoonbaar toegepast.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Toegangsbeleid en assetbeheer (Cbw art. 21 lid 3i; Cbb art. 15 en 16) | wettelijke ondergrens
- Spoor: hoort bij SEAL-2 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

## Weggelaten, en waarom

Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Achter elke reden staat waardoor hij wegvalt: door het SEAL-niveau, of doordat hij niet over deze aankoop gaat.

- **SVB-B-DS-01 — Data inclusief metadata binnen EER — contractueel en technisch**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-03 — Logintegriteit geborgd**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-04 — Cryptografiebeleid met sleutelbeheerverantwoordelijkheid**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-05 — Aanvullende transparantie bij support- en beheerdata-toegang**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-07 — AI-diensten: datagebruik contractueel en technisch beheerst**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-08 — Klantdata exclusief binnen EU — technisch verifieerbaar**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-DS-10 — Classificatie en cryptografie gekoppeld aan workload-risicoanalyse**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-02 — SOC 2 Type II of gelijkwaardig, plus CSA CCM-implementatie**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-03 — Privileged access via PAM, herleidbaar naar individuen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-04 — Verzwaarde monitoring en logging met herleidbare detectie**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-05 — Ketentransparantie toeleveranciers verplicht**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-06 — Jaarlijkse leveranciersbeoordeling op IB-eisen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-07 — Netwerktoegang externe leveranciers risicogestuurd en tijdelijk**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-08 — Extra governance op changes, incidenten en noodwijzigingen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-09 — Service delivery chain aantoonbaar inzichtelijk**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-10 — Wijzigingen eigendom, zeggenschap en control plane gemeld**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-11 — Security operations onder voldoende organisatie/EU-regie**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-12 — Volledige service delivery chain vanuit Europees grondgebied**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-13 — Operationele soevereiniteitseisen in inkoopcriteria**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-14 — Leveranciersconcentratie en financiële gezondheid bewaakt**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-15 — Dreigingsanalyse statelijke actoren expliciet betrokken**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-16 — Forensische ondersteuning contractueel geregeld**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-17 — Toeleveranciersbeveiliging aantoonbaar beoordeeld**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-18 — Beveiligingseisen toegepast bij verwerving en onderhoud**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-19 — Doeltreffendheid maatregelen periodiek geëvalueerd**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-20 — Ernstige verstoringen geïdentificeerd voor continuïteitskritieke voorzieningen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-OS-22 — Ketenafspraken over escalatie en herstelondersteuning**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-01 — Opdrachtspecifieke architectuur beschikbaar**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-02 — Leverancier ondersteunt exit- en retransitiestrategie**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-03 — CSP-beleid voor clouddienstenselectie en -beëindiging**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-04 — Hoog-risico kwetsbaarheden versneld gemitigeerd**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-05 — Aanvullende governance bij change of control**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-07 — Open standaarden en open-source ter beperking lock-in**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-08 — Modulaire sourcing en multi-leverancier-aanpak**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-09 — Lock-in actief beperkt via portabiliteit en overdraagbaarheid**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-10 — MFA en beveiligde communicatie op beheer- en supportkanalen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-11 — Herstel- en continuïteitsmaatregelen aantoonbaar verbeterd**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Geldt pas vanaf SEAL-3 (profiel B); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-01 — Nederland als voorkeurslocatie voor kroonjuweel-data**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-02 — Sleutelbeheer bij organisatie — BYOK/HYOK/HSM/dual control**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-03 — Cryptografie en cryptografische continuïteit verzwaard**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-04 — Bestuurlijke governance bij informatieverzoeken en eigendomswijzigingen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-05 — Maximale regie op toegang en verwerking kroonjuwelen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-06 — AI-verwerking Profiel C maximaal of selectief gescheiden beheerst**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-07 — Sovereignty washing voorkomen — volledige datacontrole inclusief metadata**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-08 — Verzwaarde contracteisen onderaannemers als harde voorwaarde**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-DS-09 — Cryptografische behendigheid voor trust anchors**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-01 — Public cloud Profiel C: aantoonbaar of alternatieve plaatsing**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-02 — Beheer op afstand maximaal beperkt en volledig herleidbaar**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-03 — Leveranciers en afhankelijkheden volledig zichtbaar per te beschermen belang**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-04 — Eigendom en zeggenschap meldplichtig bij wijzigingen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-05 — Speciale bevoegdheden kwartaalbeoordeling, externe toegang strikt tijdelijk**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-06 — Wettelijke CSIRT-meldingen en CVD-procedure ingericht**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-07 — Bestuurlijke besluitplicht bij change of control kritieke categorie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-08 — Kritieke beheer- en supporttaken onder zwaardere organisatie/EU-regie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-09 — Security operations Profiel C onder maximale of gescheiden organisatie/EU-regie**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-10 — Jurisdiction & Governance als knock-outcriterium**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-11 — Vitale dienstverlening alleen onder strikte voorwaarden uitbesteed**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-12 — Geschiktheidstest en risicoanalyse bij overname leverancier**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-13 — Forensische toegang onafhankelijk van leveranciersmedewerking geborgd**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-14 — Dreigingsinformatie kroonjuwelen leidt tot versnelde besluitvorming**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-15 — Expliciete beoordeling leveranciers met onaanvaardbare risico's**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-16 — Langdurige uitvalscenario's uitgewerkt voor kroonjuwelen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-17 — Kritieke afhankelijkheden niet volledig bij één onbeheersbare partij**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-18 — Crisisbestendige regie- en escalatieafspraken voor geselecteerde voorzieningen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-OS-19 — Periodieke rapportage crisisbestendigheid Profiel C**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-01 — Aantoonbare leveranciersondersteuning exit, architectuurtransparantie en toetsing**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-02 — Exit kroonjuwelen verbonden met hersteldoelen en getoetst herstelvermogen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-03 — Portabiliteit-by-design; leveranciersafhankelijkheden op expliciet besluit**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-04 — Aantoonbaar alternatief landingpad, second source of gescheiden voorziening**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-05 — Sovereign prison niet geaccepteerd voor kritieke digitale voorzieningen**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-06 — Minimumniveaus soevereiniteit als technische specificaties in aanbesteding**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-07 — Exit-plannen periodiek getest**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-08 — Dubbele dijkbewaking bij overdracht dienstverlening**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-09 — Aanvullende organisatie-eisen bij hoge bestuurlijke impactanalyse**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-10 — Noodvoorzieningen en crisiscommunicatie voor trust anchors ingericht**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-11 — Kritieke beheerrollen en privileged access gescheiden en zwaarder gemonitord**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-12 — Aantoonbaar uitvoerbaar uitwijk- en doorstartpad voor kritieke componenten**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_
- **SVB-C-TS-13 — Hersteldata kroonjuwelen niet volledig afhankelijk van één leverancier**  
  Geldt pas vanaf SEAL-4 (profiel C); deze aankoop komt uit op SEAL-2. _(valt weg door het niveau)_

## Controleren

Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.

Geen.

## Wat u zelf regelt

Deze eisen gaan over uw eigen organisatie, niet over de leverancier. Ze horen niet in het bestek, maar wel op uw actielijst.

- **SVB-A-DS-04 — Inzicht in verwerkte gegevenscategorieën**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-07 — BIA en PIA als onderdeel risicoanalyse**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-08 — Monitoring opslag overheidsdata door externe leveranciers**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-DS-09 — Risicoanalyse, classificatie en cryptografie vastgesteld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-07 — Sourcing-leveringsvorm sluit aan op regieorganisatie**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-08 — Financiële status leveranciers periodiek gecontroleerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-OS-10 — Dreigingsinformatie beoordeeld en gedocumenteerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-03 — Kritieke koppelingen en platformafhankelijkheden in kaart**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-04 — Minimaal exitplan aanwezig**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-05 — Leveranciersspecifieke afhankelijkheden zichtbaar gemaakt**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-07 — Formeel exit-plan en uitwijkmogelijkheden bij uitbesteding**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-A-TS-08 — Bedrijfscontinuïteitsbeleid en herstelafspraken vastgesteld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.

---

Bibliotheek: data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml.
Gegenereerd: met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert.
Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.
