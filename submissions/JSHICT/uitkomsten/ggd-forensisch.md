# Eisen voor digitale autonomie — Forensische applicatie

- Aanschaf: Vervanging van de forensische applicatie (lijkschouw, letselonderzoek, medische arrestantenzorg), aanschaf bij een marktpartij
- Organisatie: GGD
- Niveau: SEAL-3 (indicatief)

## Hoe het niveau tot stand kwam

Profiel B -> SEAL-3, op grond van: gevoelige gegevens.

Profiel: proceskritikaliteit onbekend, beschikbaarheid nog niet bepaald, integriteit nog niet bepaald, vertrouwelijkheid onbekend.
- proceskritikaliteit onbekend: gevolg of noodoplossing onbekend: laten uitzoeken
- V onbekend: bepaald door V3

## Samenvatting

| | Aantal |
|---|---|
| Van toepassing | 37 |
| Weggelaten | 48 |
| Te controleren | 10 |
| Wat u zelf regelt | 19 |
| Bibliotheek | 114 |

## Eisen die van toepassing zijn

Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past.

### Data (12)

#### SVB-A-DS-01 — Informatiebeveiliging en toegangsbeperking

Informatie met specifiek belang wordt fysiek en/of logisch gescheiden; toegang blijft beperkt tot gebruikers die die informatie voor hun taak nodig hebben.

- Soort eis: baseline
- bron: BIO2 | 8.03.01 / 8.03.02 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis. "Informatie met specifiek belang" is te vaag voor een vlag. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-02 — Basislogging ingericht

Logging wordt minimaal en herleidbaar ingericht, inclusief verplichte logelementen, overzicht van logbestanden en risicogedreven bewaartermijnen, mede afgestemd op langdurige aanwezigheid van aanvallers.

- Soort eis: baseline
- bron: BIO2 | 8.15.01 t/m 8.15.04 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis; die "blijft in hogere profielen als basis gelden". · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-03 — Verwerking en datalocatie contractueel herleidbaar

Verwerking, opslag en toegang zijn contractueel en technisch herleidbaar ingericht binnen het gekozen juridische kader, inclusief expliciete vastlegging van datalocatie waar relevant.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-DS-05 — Lifecycle-controls voor data

Lifecycle-controls voor export, bewaartermijnen, vernietiging en beëindiging zijn vastgelegd en uitvoerbaar.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-6 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; export en vernietiging gelden ook als u zelf beheert. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-06 — Privileged access op data beperkt en gelogd

Privileged access op data en beheerfuncties is beperkt, gelogd en periodiek herbeoordeeld.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-03 — Logintegriteit geborgd

Oneigenlijke wijziging of verwijdering van loggegevens wordt als informatiebeveiligingsincident behandeld; de entiteit bepaalt risicogedreven periodieke integriteitstoetsing door een onafhankelijke functionaris.

- Soort eis: baseline
- bron: BIO2 | 8.15.05 / 8.15.06 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-04 — Cryptografiebeleid met sleutelbeheerverantwoordelijkheid

Cryptografiebeleid legt vast wanneer cryptografie wordt toegepast, wie sleutelbeheer uitvoert en op welke normen en sterkte het beschermingsniveau is gebaseerd.

- Soort eis: baseline
- bron: BIO2 | 8.24.01 / 8.24.04 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-05 — Aanvullende transparantie bij support- en beheerdata-toegang

Voor toegang tot gegevens via support- of beheersituaties gelden aanvullende transparantie- en meldafspraken, inclusief informatieplicht waar juridisch mogelijk bij informatieverzoeken van buitenlandse overheden.

- Soort eis: referentie
- bron: DigiD/change-of-control | aanvullend
- Spoor: hoort bij SEAL-3 (profiel B) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist

Aanvullende datacontroles worden toegepast waar risico of gevoeligheid dat vereist, zoals segmentatie, pseudonimisering, scheiding van datasets of verscherpte export- en verwijdermechanismen.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · voorwaarde gevoelige_gegevens = ja: gevoelige_gegevens is ja -> ja · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens

Bij vitale diensten of diensten met bijzondere gegevens worden aanvullende contractuele voorwaarden opgenomen rond onderaannemers, informatiebeveiliging en auditrechten.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.5 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · voorwaarde gevoelige_gegevens = ja of kritiek_proces = ja: gevoelige_gegevens is ja, kritiek_proces is onbekend -> ja

#### SVB-B-DS-10 — Classificatie en cryptografie gekoppeld aan workload-risicoanalyse

Voor gevoelige datasets zijn classificatie, cryptografie en beveiligingseisen expliciet gekoppeld aan de workload-risicoanalyse; wijzigingen hierin zijn beheerst en herleidbaar.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | classificatie, cryptografie en workloadspecifieke beveiligingseisen (Cbw art. 21 lid 3a, h en i; Cbb art. 7, 13 en 16) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### JSHICT-AVG-28 — Verwerkersovereenkomst volgens artikel 28 AVG

De opdrachtnemer sluit met de opdrachtgever een verwerkersovereenkomst die voldoet aan artikel 28 AVG, en verwerkt persoonsgegevens alleen op schriftelijke instructie van de opdrachtgever.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: AVG | art. 28 lid 3
- Spoor: hoort bij SEAL-3 · wettelijke eis; de voorwaarde is de reikwijdte van de wet zelf · voorwaarde persoonsgegevens = ja: persoonsgegevens is ja -> ja · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

### Operationeel (15)

#### SVB-A-OS-01 — Jaarlijkse leverancierscontrole en auditrecht

Leveranciers tonen jaarlijks in opzet, bestaan en werking aan dat zij aan de gestelde eisen voldoen; de entiteit voert daarnaast zelfstandig validatieonderzoek uit en borgt de mogelijkheid tot externe audit.

- Soort eis: baseline
- bron: BIO2 | 5.20.03 / 5.20.04 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-OS-02 — Incidentafhandelingsproces ingericht

Er is een toegankelijk meldloket, een formele meldprocedure, expliciete proceseigenaarschap voor incidentoplossing, maandelijkse rapportage en koppeling met crisisbeheersing.

- Soort eis: baseline
- bron: BIO2 | 5.24.01 t/m 5.24.05 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-03 — Rollen, verantwoordelijkheden en escalatiepaden vastgelegd

Rollen, verantwoordelijkheden en escalatiepaden in de beheerketen zijn expliciet vastgelegd.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; er bestaat altijd een beheerketen. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-04 — Incidentafhandeling, logging en monitoring basisniveau

Incidentafhandeling, logging en monitoring zijn aantoonbaar ingericht op basisniveau.

- Soort eis: referentie
- bron: EU | SOV-4 / SOV-7 | SEAL-2 basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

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

#### SVB-A-OS-09 — Incidentbehandeling schriftelijk vastgelegd

Incidentenbehandeling is schriftelijk ingericht, inclusief detectie, registratie, opvolging, proportionele logging en vastlegging van leerpunten.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Incidentenbehandeling (Cbw art. 21 lid 3b; Cbb art. 8) | wettelijke ondergrens
- Spoor: hoort bij SEAL-3 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-03 — Privileged access via PAM, herleidbaar naar individuen

Privileged access wordt beperkt via PAM, periodiek herbeoordeeld en gelogd; activiteiten vanaf beheerdersaccounts zijn herleidbaar naar individuen. Serviceaccounts zijn geregistreerd, periodiek beoordeeld en aan voorwaarden gebonden; break-glass-toegang is procedureel en aantoonbaar afgeschermd.

- Soort eis: referentie
- bron: ABRO | 4.3.9 / 4.3.16 / 4.3.18 / 4.3.20
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-04 — Verzwaarde monitoring en logging met herleidbare detectie

Monitoring en logging zijn verzwaard ingericht; systeem- en gebruikersactiviteiten zijn herleidbaar en relevante detectie- en alarmeringsmaatregelen zijn aanwezig.

- Soort eis: referentie
- bron: ABRO | 5.3.3 + H4 logging-eisen
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-05 — Ketentransparantie toeleveranciers verplicht

Voorafgaand aan en tijdens de looptijd is ketentransparantie over toeleveranciers verplicht; beveiligingseisen werken door in de supply chain en de beveiliging van toeleveringsketens is expliciet onderdeel van de risicoanalyse.

- Soort eis: baseline
- bron: BIO2 | 5.21.02 t/m 5.21.05 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-OS-08 — Extra governance op changes, incidenten en noodwijzigingen

Extra governance op changes, incidenten, noodwijzigingen en beheersing van operationele afhankelijkheden is ingericht.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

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

#### SVB-B-OS-11 — Security operations onder voldoende organisatie/EU-regie

Security operations, logging, monitoring, kwetsbaarhedenbeheer, patching, incidentonderzoek en compliancebewijs zijn aantoonbaar ingericht onder voldoende organisatie- of EU-regie, inclusief toegang tot relevante logdata, detecties, auditsporen, kwetsbaarheidsinformatie en verantwoordingsinformatie.

- Soort eis: referentie
- bron: EU | SOV-7 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-18 — Beveiligingseisen toegepast bij verwerving en onderhoud

Beveiligingseisen uit de risicoanalyse worden toegepast bij verwerving, ontwikkeling, wijziging en onderhoud van netwerk- en informatiesystemen, inclusief omgang met kwetsbaarheden.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | secure acquisition, development en maintenance (Cbw art. 21 lid 3e; Cbb art. 11) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

### Technologisch (10)

#### SVB-A-TS-01 — Exit-strategie vastgelegd in contract

Voorafgaand aan contractering wordt beoordeeld of leveranciersafhankelijkheid beheersbaar is; een expliciet uitgewerkte exit-strategie is vast onderdeel van het contract.

- Soort eis: baseline
- bron: BIO2 | 5.20.06 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis. Ook bij licenties word je afhankelijk.

#### SVB-A-TS-02 — Back-up en herstelbeleid ingericht

Back-upbeleid, expliciete RPO/RTO-afweging, gescheiden back-uplocatie en minimaal jaarlijkse hersteltest zijn verplicht ingericht.

- Soort eis: baseline
- bron: BIO2 | 8.13.01 t/m 8.13.04 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-TS-06 — Gebruik van standaarden en interoperabiliteit geborgd

Gebruik van standaarden en interoperabiliteit wordt in sourcing geborgd; de mate van overdraagbaarheid van diensten wordt expliciet meegenomen in de keuze van de sourcing-leveringsvorm.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 2.2 / 2.6 | basis
- Spoor: hoort bij SEAL-3 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-A-TS-09 — Toegangsbeleid en assetbeheer vastgelegd

Logische en fysieke toegang en het beheer van kritieke assets zijn beleidsmatig vastgelegd en aantoonbaar toegepast.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Toegangsbeleid en assetbeheer (Cbw art. 21 lid 3i; Cbb art. 15 en 16) | wettelijke ondergrens
- Spoor: hoort bij SEAL-3 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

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

#### SVB-B-TS-04 — Hoog-risico kwetsbaarheden versneld gemitigeerd

Hoog-risico kwetsbaarheden worden versneld gemitigeerd; internetfacing systemen worden periodiek en release-gebonden getest, en bij niet-mitigeerbare high-risk bevindingen mag geen productiegang plaatsvinden.

- Soort eis: baseline
- bron: BIO2 | 8.08.01 t/m 8.08.05 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-TS-09 — Lock-in actief beperkt via portabiliteit en overdraagbaarheid

Lock-in wordt actief beperkt via interoperabiliteit, overdraagbaarheid, beheersing van huidige en toekomstige retransitierisico's en maatregelen om continuïteit tijdens overdracht te waarborgen.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.4 / 4.1 / 4.2 / 4.3 / 5.2 | versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3.

#### SVB-B-TS-10 — MFA en beveiligde communicatie op beheer- en supportkanalen

Waar passend worden multifactorauthenticatie, continue authenticatie en beveiligde communicatie toegepast op beheer-, support- en crisiscommunicatiekanalen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | MFA en beveiligde communicatie waar passend (Cbw art. 21 lid 3j) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-TS-11 — Herstel- en continuïteitsmaatregelen aantoonbaar verbeterd

Voor kritieke diensten zijn herstel- en continuïteitsmaatregelen zodanig ingericht dat verstoring, herstel en afhankelijkheid van leveranciers aantoonbaar beter beheersbaar zijn.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | continuïteit en herstel voor kritieke diensten (Cbw art. 21 lid 3c; Cbb art. 9) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-3 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-3. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

## Weggelaten, en waarom

Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Achter elke reden staat waardoor hij wegvalt: door het SEAL-niveau, of doordat hij niet over deze aankoop gaat.

- **SVB-B-DS-07 — AI-diensten: datagebruik contractueel en technisch beheerst**  
  Er zit geen AI in deze dienst. _(gaat niet over deze aankoop)_
- **SVB-B-DS-08 — Klantdata exclusief binnen EU — technisch verifieerbaar**  
  Uw bestuur heeft voor deze aankoop geen extra autonomie gevraagd. Deze eis komt uit EuroStack, en de SVB gebruikt die bron alleen als het bestuur daar uitdrukkelijk om vraagt. Hij sluit bovendien veel aanbieders uit. _(gaat niet over deze aankoop)_
- **SVB-B-OS-12 — Volledige service delivery chain vanuit Europees grondgebied**  
  Uw bestuur heeft geen extra autonomie gevraagd. Deze EuroStack-eis vraagt dat datacenters, beheer en personeel volledig in Europa zitten. Dat sluit veel aanbieders uit en past alleen bij een uitdrukkelijk bestuurlijk besluit. _(gaat niet over deze aankoop)_
- **SVB-B-OS-13 — Operationele soevereiniteitseisen in inkoopcriteria**  
  Uw bestuur heeft geen extra autonomie gevraagd. Deze EuroStack-eis is bedoeld voor strategische inkoop. _(gaat niet over deze aankoop)_
- **SVB-B-OS-15 — Dreigingsanalyse statelijke actoren expliciet betrokken**  
  Dit is een eigen aanscherping van de SVB bovenop de externe bronnen. Die gebruikt u alleen als uw organisatie zelf extra eisen wil. _(gaat niet over deze aankoop)_
- **SVB-B-OS-16 — Forensische ondersteuning contractueel geregeld**  
  Dit is een eigen aanscherping van de SVB bovenop de externe bronnen. Die gebruikt u alleen als uw organisatie zelf extra eisen wil. _(gaat niet over deze aankoop)_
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

## Controleren

Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.

- **SVB-B-DS-01 — Data inclusief metadata binnen EER — contractueel en technisch**  
  Blijft staan omdat nog niet bekend is of de dienst in de cloud draait. Is het antwoord nee, dan valt hij weg: De dienst is geen clouddienst. Deze eis gaat over de EER-locatie van een clouddienst.
- **SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde**  
  Blijft staan omdat nog niet bekend is of de dienst in de cloud draait. Is het antwoord nee, dan valt hij weg: De dienst is geen clouddienst; er is geen cloudaanbieder die sleutels zou beheren.
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  Blijft staan omdat nog niet bekend is of de dienst in de cloud draait. Is het antwoord nee, dan valt hij weg: De dienst is geen clouddienst. Deze risicoanalyse gaat over het gebruik van een clouddienst.
- **SVB-B-OS-02 — SOC 2 Type II of gelijkwaardig, plus CSA CCM-implementatie**  
  Blijft staan omdat nog niet bekend is of de dienst in de cloud draait. Is het antwoord nee, dan valt hij weg: De dienst is geen clouddienst. De Cloud Controls Matrix gaat over clouddiensten; de gewone audit bij de leverancier (SVB-A-OS-01) blijft staan.
- **SVB-B-OS-20 — Ernstige verstoringen geïdentificeerd voor continuïteitskritieke voorzieningen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en de dienst hangt niet in een keten. Deze eis komt uit de Wwke en is volgens de bron geen algemene basis.
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en hangt niet in een keten. Deze Wwke-eis is volgens de bron geen algemene basis.
- **SVB-B-OS-22 — Ketenafspraken over escalatie en herstelondersteuning**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek en de dienst hangt niet in een keten. Deze eis komt uit de Wwke en is volgens de bron geen algemene basis.
- **SVB-B-TS-03 — CSP-beleid voor clouddienstenselectie en -beëindiging**  
  Blijft staan omdat nog niet bekend is of de dienst in de cloud draait. Is het antwoord nee, dan valt hij weg: U koopt geen clouddienst. Deze aankoop raakt uw beleid voor cloudaanbieders niet.
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek. Een tweede, uitgewerkte uitwijkroute is alleen voor kritieke onderdelen bedoeld.
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Blijft staan omdat nog niet bekend is of het proces kritiek is. Is het antwoord nee, dan valt hij weg: Het proces is niet kritiek. Deze Wwke-eis is bedoeld voor voorzieningen met verhoogde continuïteitsimpact.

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
- **SVB-B-OS-06 — Jaarlijkse leveranciersbeoordeling op IB-eisen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-07 — Netwerktoegang externe leveranciers risicogestuurd en tijdelijk**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-14 — Leveranciersconcentratie en financiële gezondheid bewaakt**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-17 — Toeleveranciersbeveiliging aantoonbaar beoordeeld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-19 — Doeltreffendheid maatregelen periodiek geëvalueerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-05 — Aanvullende governance bij change of control**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-08 — Modulaire sourcing en multi-leverancier-aanpak**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.

---

Bibliotheek: data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml.
Gegenereerd: met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert.
Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.
