# Eisen voor digitale autonomie — Forensische applicatie, zwaar

- Aanschaf: Forensische applicatie als clouddienst met AI-ondersteuning bij verslaglegging
- Organisatie: GGD (fictieve variant)
- Niveau: SEAL-4 (eigen keuze)

## Hoe het niveau tot stand kwam

Eigen keuze SEAL-4 (indicatief was SEAL-3). Reden: Het bestuur merkt medische gegevens van arrestanten aan als kroonjuweel en kiest daarom profiel C (fictief, voor de test).

Profiel: proceskritikaliteit kritiek, beschikbaarheid nog niet bepaald, integriteit nog niet bepaald, vertrouwelijkheid geheim.
- proceskritikaliteit kritiek: gevolg bij 72 uur uitval ernstig en geen noodoplossing
- V geheim: bepaald door V3

## Samenvatting

| | Aantal |
|---|---|
| Van toepassing | 87 |
| Weggelaten | 0 |
| Te controleren | 0 |
| Wat u zelf regelt | 27 |
| Bibliotheek | 114 |

## Eisen die van toepassing zijn

Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past.

### Data (25)

#### SVB-A-DS-01 — Informatiebeveiliging en toegangsbeperking

Informatie met specifiek belang wordt fysiek en/of logisch gescheiden; toegang blijft beperkt tot gebruikers die die informatie voor hun taak nodig hebben.

- Soort eis: baseline
- bron: BIO2 | 8.03.01 / 8.03.02 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: BIO2-basis. "Informatie met specifiek belang" is te vaag voor een vlag. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-02 — Basislogging ingericht

Logging wordt minimaal en herleidbaar ingericht, inclusief verplichte logelementen, overzicht van logbestanden en risicogedreven bewaartermijnen, mede afgestemd op langdurige aanwezigheid van aanvallers.

- Soort eis: baseline
- bron: BIO2 | 8.15.01 t/m 8.15.04 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: BIO2-basis; die "blijft in hogere profielen als basis gelden". · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-03 — Verwerking en datalocatie contractueel herleidbaar

Verwerking, opslag en toegang zijn contractueel en technisch herleidbaar ingericht binnen het gekozen juridische kader, inclusief expliciete vastlegging van datalocatie waar relevant.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-DS-05 — Lifecycle-controls voor data

Lifecycle-controls voor export, bewaartermijnen, vernietiging en beëindiging zijn vastgelegd en uitvoerbaar.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-6 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; export en vernietiging gelden ook als u zelf beheert. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-DS-06 — Privileged access op data beperkt en gelogd

Privileged access op data en beheerfuncties is beperkt, gelogd en periodiek herbeoordeeld.

- Soort eis: referentie
- bron: EU | SOV-3 / SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-01 — Data inclusief metadata binnen EER — contractueel en technisch

Data van de opdrachtgever, inclusief metadata en telemetrie, worden waar passend contractueel en technisch binnen Nederland of — na expliciete besluitvorming — de EER gehouden; beheer en onderhoud van de relevante clouddienst vinden binnen de EER plaats.

- Soort eis: referentie
- bron: ABRO | 5.1.4 / 5.1.5
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde cloud = ja: cloud is ja -> ja

#### SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde

Sleutelbeheer staat aantoonbaar onder regie van de opdrachtgever of van een expliciet goedgekeurde derde partij, niet van de CSP zelf.

- Soort eis: referentie
- bron: ABRO | 5.4.1
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde cloud = ja: cloud is ja -> ja · voorwaarde gevoelige_gegevens = ja: gevoelige_gegevens is ja -> ja

#### SVB-B-DS-03 — Logintegriteit geborgd

Oneigenlijke wijziging of verwijdering van loggegevens wordt als informatiebeveiligingsincident behandeld; de entiteit bepaalt risicogedreven periodieke integriteitstoetsing door een onafhankelijke functionaris.

- Soort eis: baseline
- bron: BIO2 | 8.15.05 / 8.15.06 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-04 — Cryptografiebeleid met sleutelbeheerverantwoordelijkheid

Cryptografiebeleid legt vast wanneer cryptografie wordt toegepast, wie sleutelbeheer uitvoert en op welke normen en sterkte het beschermingsniveau is gebaseerd.

- Soort eis: baseline
- bron: BIO2 | 8.24.01 / 8.24.04 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-05 — Aanvullende transparantie bij support- en beheerdata-toegang

Voor toegang tot gegevens via support- of beheersituaties gelden aanvullende transparantie- en meldafspraken, inclusief informatieplicht waar juridisch mogelijk bij informatieverzoeken van buitenlandse overheden.

- Soort eis: referentie
- bron: DigiD/change-of-control | aanvullend
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist

Aanvullende datacontroles worden toegepast waar risico of gevoeligheid dat vereist, zoals segmentatie, pseudonimisering, scheiding van datasets of verscherpte export- en verwijdermechanismen.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde gevoelige_gegevens = ja: gevoelige_gegevens is ja -> ja · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-DS-07 — AI-diensten: datagebruik contractueel en technisch beheerst

Voor AI-diensten zijn datagebruik, no-training/no-retention, inferentielocatie, logging, modeltelemetrie, embeddings, fine-tuning, verwijderbaarheid en gebruik voor modelverbetering contractueel, technisch en bewijsbaar beheerst.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde ai = ja: ai is ja -> ja

#### SVB-B-DS-08 — Klantdata exclusief binnen EU — technisch verifieerbaar

Alle klantdata, inclusief metadata en back-ups, verblijven exclusief binnen de EU; er zijn verifieerbare technische maatregelen die toegang van de provider tot onversleutelde klantdata cryptografisch onmogelijk maken.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §2 IV | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja · voorwaarde extra_eisen_bestuur = ja: extra_eisen_bestuur is ja -> ja

#### SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens

Bij vitale diensten of diensten met bijzondere gegevens worden aanvullende contractuele voorwaarden opgenomen rond onderaannemers, informatiebeveiliging en auditrechten.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.5 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde gevoelige_gegevens = ja of kritiek_proces = ja: gevoelige_gegevens is ja, kritiek_proces is ja -> ja

#### SVB-B-DS-10 — Classificatie en cryptografie gekoppeld aan workload-risicoanalyse

Voor gevoelige datasets zijn classificatie, cryptografie en beveiligingseisen expliciet gekoppeld aan de workload-risicoanalyse; wijzigingen hierin zijn beheerst en herleidbaar.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | classificatie, cryptografie en workloadspecifieke beveiligingseisen (Cbw art. 21 lid 3a, h en i; Cbb art. 7, 13 en 16) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-C-DS-01 — Nederland als voorkeurslocatie voor kroonjuweel-data

Voor Profiel C-componenten geldt Nederland als voorkeurslocatie voor data van de organisatie, inclusief metadata, telemetrie, logging-, beheer- en supportdata. Verwerking binnen de EER kan bestuurlijk acceptabel zijn wanneer aantoonbaar wordt voldaan aan eisen voor gegevenslocatie, toegang, beheer, logging, support, subverwerkers, sleutelbeheer, exit en toetsing en verantwoording. Afwijkingen buiten de EER vragen expliciete besluitvorming, mitigerende maatregelen en restrisicoacceptatie. Indien ABRO formeel van toepassing wordt verklaard, gelden de ABRO-eisen als contractuele ondergrens.

- Soort eis: referentie
- bron: ABRO | 5.1.4 | referentiepunt / mogelijke contractuele ondergrens
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-02 — Sleutelbeheer bij organisatie — BYOK/HYOK/HSM/dual control

Voor Profiel C-componenten ligt de regie op sleutelbeheer bij de organisatie of bij een expliciet goedgekeurde derde partij met contractuele, technische en organisatorische waarborgen. De cloud- of hostingprovider is niet de enige sleutelhouder en mag niet zelfstandig kunnen beschikken over sleutelmateriaal, herstelmogelijkheden of kritieke decryptiebevoegdheden. Waar passend worden BYOK, HYOK, HSM, gescheiden sleutelbeheer, dual control, break-glass-procedures en periodieke sleutelbeheer-assurance toegepast.

- Soort eis: referentie
- bron: ABRO | 5.4.1 | referentiepunt / Profiel C
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-03 — Cryptografie en cryptografische continuïteit verzwaard

Voor kritieke gegevensverwerking worden cryptografiebeleid, sleutelbeheer en cryptografische continuïteit verzwaard ingericht; waar nodig zijn afspraken over reservecertificaten van een alternatieve leverancier onderdeel van BCM-gereedheid.

- Soort eis: baseline
- bron: BIO2 | 8.24.01 / 8.24.04 / 8.24.05 | selectieve verzwaring
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-04 — Bestuurlijke governance bij informatieverzoeken en eigendomswijzigingen

Voor informatieverzoeken van overheidsinstanties, data-toegang en eigendomswijzigingen gelden aanvullende governance-eisen, inclusief escalatie, bestuurlijke betrokkenheid en waar passend contractuele verzet- en meldplichten.

- Soort eis: referentie
- bron: DigiD/change-of-control | aanvullend
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-05 — Maximale regie op toegang en verwerking kroonjuwelen

Voor de betreffende kroonjuwelen wordt maximale regie op toegang en verwerking verlangd; kritieke data, metadata en beheerinformatie worden zwaarder gescheiden of beperkt behandeld.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-06 — AI-verwerking Profiel C maximaal of selectief gescheiden beheerst

Voor kritieke AI-toepassingen of AI-verwerking binnen Profiel C worden datagebruik, promptdata, embeddings, modeltelemetrie, inferentie, modelhosting, sleutelbeheer, logging, verwijderbaarheid en beheerketen maximaal of selectief gescheiden beheerst. Gebruik voor training, modelverbetering of niet-SVB-doeleinden is uitgesloten tenzij expliciet en bestuurlijk gemotiveerd afgeweken wordt.

- Soort eis: referentie
- bron: EU | SOV-3 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-07 — Sovereignty washing voorkomen — volledige datacontrole inclusief metadata

Voor kroonjuwelen is louter EU-datalocatie onvoldoende; datacontrole inclusief metadata, back-ups en onversleutelde provider-toegang moet zodanig zijn ingericht dat 'sovereignty washing' en schijnbescherming worden voorkomen.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §1 / §2 IV | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-08 — Verzwaarde contracteisen onderaannemers als harde voorwaarde

Voor vitale diensten of diensten met bijzondere gegevens worden verzwaarde contracteisen rondom onderaannemers, informatiebeveiliging en auditrechten niet als nice-to-have maar als harde voorwaarde gehanteerd.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.5 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-DS-09 — Cryptografische behendigheid voor trust anchors

Voor trust anchors en kroonjuwelen is cryptografiebeleid uitgewerkt op zodanig niveau dat sleutel- en encryptiekeuzes snel en beheerst kunnen worden aangepast aan veranderende dreiging, kwetsbaarheden of normering.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | cryptografie en cryptografische behendigheid (Cbw art. 21 lid 3h; Cbb art. 13) | wettelijke ondergrens/maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · doelgroep nog niet bepaald; voorlopig de leverancier

#### JSHICT-AVG-28 — Verwerkersovereenkomst volgens artikel 28 AVG

De opdrachtnemer sluit met de opdrachtgever een verwerkersovereenkomst die voldoet aan artikel 28 AVG, en verwerkt persoonsgegevens alleen op schriftelijke instructie van de opdrachtgever.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: AVG | art. 28 lid 3
- Spoor: hoort bij SEAL-4 · wettelijke eis; de voorwaarde is de reikwijdte van de wet zelf · voorwaarde persoonsgegevens = ja: persoonsgegevens is ja -> ja · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

### Operationeel (38)

#### SVB-A-OS-01 — Jaarlijkse leverancierscontrole en auditrecht

Leveranciers tonen jaarlijks in opzet, bestaan en werking aan dat zij aan de gestelde eisen voldoen; de entiteit voert daarnaast zelfstandig validatieonderzoek uit en borgt de mogelijkheid tot externe audit.

- Soort eis: baseline
- bron: BIO2 | 5.20.03 / 5.20.04 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja

#### SVB-A-OS-02 — Incidentafhandelingsproces ingericht

Er is een toegankelijk meldloket, een formele meldprocedure, expliciete proceseigenaarschap voor incidentoplossing, maandelijkse rapportage en koppeling met crisisbeheersing.

- Soort eis: baseline
- bron: BIO2 | 5.24.01 t/m 5.24.05 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-03 — Rollen, verantwoordelijkheden en escalatiepaden vastgelegd

Rollen, verantwoordelijkheden en escalatiepaden in de beheerketen zijn expliciet vastgelegd.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst; er bestaat altijd een beheerketen. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-04 — Incidentafhandeling, logging en monitoring basisniveau

Incidentafhandeling, logging en monitoring zijn aantoonbaar ingericht op basisniveau.

- Soort eis: referentie
- bron: EU | SOV-4 / SOV-7 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-OS-05 — Jurisdictionele context beoordeeld

Voor de leverancier, verwerker, relevante onderaannemers, supportketen en contractuele leveringsketen is vastgesteld welk recht van toepassing is, welke jurisdicties feitelijk kunnen doorwerken en of sprake is van materiële blootstelling aan niet-EU/EER-bevoegdheden, sanctieregimes of leveringsbeperkingen.

- Soort eis: referentie
- bron: EU | SOV-2 | SEAL-1/2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: De tekst noemt uitdrukkelijk ook de "contractuele leveringsketen", dus hij geldt ook bij alleen licenties.

#### SVB-A-OS-06 — Eigendom en zeggenschap leverancier inzichtelijk

Eigendom, zeggenschap, moedermaatschappij, kritieke onderaannemers, supportmodel en relevante change-of-control-risico's zijn op basisniveau inzichtelijk en worden betrokken bij de plaatsings- en risicoafweging.

- Soort eis: referentie
- bron: EU | SOV-1 / SOV-5 | SEAL-2 basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-A-OS-09 — Incidentbehandeling schriftelijk vastgelegd

Incidentenbehandeling is schriftelijk ingericht, inclusief detectie, registratie, opvolging, proportionele logging en vastlegging van leerpunten.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Incidentenbehandeling (Cbw art. 21 lid 3b; Cbb art. 8) | wettelijke ondergrens
- Spoor: hoort bij SEAL-4 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-02 — SOC 2 Type II of gelijkwaardig, plus CSA CCM-implementatie

De leverancier beschikt gedurende de contractperiode over een SOC 2 type 2-rapport of een door NBIV als gelijkwaardig beoordeelde verklaring voor de relevante scope, en maakt aantoonbaar hoe de meest recente CSA Cloud Controls Matrix (CSA CCM) is geïmplementeerd, inclusief opzet, bestaan en werking, afwijkingen en wijzigingen die voorafgaande beoordeling vereisen.

- Soort eis: referentie
- bron: ABRO | 5.2.2 / 5.2.3 / 5.2.4 / 5.2.5
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde cloud = ja: cloud is ja -> ja

#### SVB-B-OS-03 — Privileged access via PAM, herleidbaar naar individuen

Privileged access wordt beperkt via PAM, periodiek herbeoordeeld en gelogd; activiteiten vanaf beheerdersaccounts zijn herleidbaar naar individuen. Serviceaccounts zijn geregistreerd, periodiek beoordeeld en aan voorwaarden gebonden; break-glass-toegang is procedureel en aantoonbaar afgeschermd.

- Soort eis: referentie
- bron: ABRO | 4.3.9 / 4.3.16 / 4.3.18 / 4.3.20
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-04 — Verzwaarde monitoring en logging met herleidbare detectie

Monitoring en logging zijn verzwaard ingericht; systeem- en gebruikersactiviteiten zijn herleidbaar en relevante detectie- en alarmeringsmaatregelen zijn aanwezig.

- Soort eis: referentie
- bron: ABRO | 5.3.3 + H4 logging-eisen
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-05 — Ketentransparantie toeleveranciers verplicht

Voorafgaand aan en tijdens de looptijd is ketentransparantie over toeleveranciers verplicht; beveiligingseisen werken door in de supply chain en de beveiliging van toeleveringsketens is expliciet onderdeel van de risicoanalyse.

- Soort eis: baseline
- bron: BIO2 | 5.21.02 t/m 5.21.05 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-OS-08 — Extra governance op changes, incidenten en noodwijzigingen

Extra governance op changes, incidenten, noodwijzigingen en beheersing van operationele afhankelijkheden is ingericht.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-09 — Service delivery chain aantoonbaar inzichtelijk

Voor kritieke leveranciers, onderaannemers, supportpartijen, softwareleveranciers en beheerketenpartijen is de service delivery chain aantoonbaar inzichtelijk, inclusief locatie, jurisdictie, toegangspaden, afhankelijkheden, auditrechten en meldplichten bij materiële wijzigingen.

- Soort eis: referentie
- bron: EU | SOV-5 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-OS-10 — Wijzigingen eigendom, zeggenschap en control plane gemeld

Wijzigingen in eigendom, zeggenschap, financiering, onderaanneming, supportmodel, control plane, sanctiepositie of toepasselijk recht worden vooraf of onverwijld gemeld en beoordeeld op soevereiniteitsimpact.

- Soort eis: referentie
- bron: EU | SOV-1 / SOV-2 / SOV-5 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-OS-11 — Security operations onder voldoende organisatie/EU-regie

Security operations, logging, monitoring, kwetsbaarhedenbeheer, patching, incidentonderzoek en compliancebewijs zijn aantoonbaar ingericht onder voldoende organisatie- of EU-regie, inclusief toegang tot relevante logdata, detecties, auditsporen, kwetsbaarheidsinformatie en verantwoordingsinformatie.

- Soort eis: referentie
- bron: EU | SOV-7 | SEAL-3 versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-12 — Volledige service delivery chain vanuit Europees grondgebied

De volledige service delivery chain, inclusief datacenters, operational control plane en privileged personnel, is gelokaliseerd en wordt beheerd vanuit Europees grondgebied.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §2 III | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja · voorwaarde extra_eisen_bestuur = ja: extra_eisen_bestuur is ja -> ja

#### SVB-B-OS-16 — Forensische ondersteuning contractueel geregeld

Bij incidenten, security-events en forensisch onderzoek is contractueel en operationeel geborgd welke loggegevens, ondersteuning en onderzoeksmogelijkheden beschikbaar zijn voor de opdrachtgever.

- Soort eis: organisatiespecifiek
- bron: Organisatie-specifieke aanscherping
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde leverancier_beheert_dienst = ja: leverancier_beheert_dienst is ja -> ja · voorwaarde extra_eisen_bestuur = ja: extra_eisen_bestuur is ja -> ja

#### SVB-B-OS-18 — Beveiligingseisen toegepast bij verwerving en onderhoud

Beveiligingseisen uit de risicoanalyse worden toegepast bij verwerving, ontwikkeling, wijziging en onderhoud van netwerk- en informatiesystemen, inclusief omgang met kwetsbaarheden.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | secure acquisition, development en maintenance (Cbw art. 21 lid 3e; Cbb art. 11) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-OS-22 — Ketenafspraken over escalatie en herstelondersteuning

Met leveranciers en relevante ketenpartijen zijn afspraken vastgelegd over escalatie, informatievoorziening, meldroutes, beschikbaarheid van sleutelrollen, ondersteuning bij verstoring en samenwerking bij herstel.

- Soort eis: anticiperend
- bron: Wwke/CER | ketenafhankelijkheid
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde kritiek_proces = ja of ketenkoppeling = ja: kritiek_proces is ja, ketenkoppeling is nee -> ja

#### SVB-C-OS-01 — Public cloud Profiel C: aantoonbaar of alternatieve plaatsing

Voor Profiel C-componenten wordt public cloud alleen passend geacht wanneer de vereiste mate van scheiding, operationele regie, toegangsbeheersing, logging, sleutelregie, exit-vermogen, continuïteit en beperking van externe afhankelijkheden aantoonbaar kan worden gerealiseerd. Waar dat niet aantoonbaar kan worden gemaakt, is alternatieve plaatsing nodig: gescheiden hosting, colocatie, managed private cloud, soevereine cloudvariant of hybride patroon.

- Soort eis: referentie
- bron: ABRO | 5.1.1 | referentiepunt / mogelijke contractuele ondergrens
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-02 — Beheer op afstand maximaal beperkt en volledig herleidbaar

Beheer op afstand, onderhoud en toegang door leveranciers of toeleveranciers zijn maximaal beperkt, alleen procedureel toegestaan en volledig herleidbaar.

- Soort eis: referentie
- bron: ABRO | samenstel van eisen
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-03 — Leveranciers en afhankelijkheden volledig zichtbaar per te beschermen belang

Leveranciers, onderaannemers en operationele afhankelijkheden zijn volledig zichtbaar; per betrokken partij is inzichtelijk tot welke te beschermen belangen toegang bestaat en welke eisen contractueel zijn doorgelegd.

- Soort eis: referentie
- bron: ABRO | samenstel van eisen
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-04 — Eigendom en zeggenschap meldplichtig bij wijzigingen

Eigendom, zeggenschap, bestuursstructuur en voorgenomen wijzigingen daarin worden expliciet gemeld en beoordeeld; samenwerking met buitenlandse bedrijven of overheden is meldplichtig.

- Soort eis: referentie
- bron: ABRO | samenstel van eisen
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-05 — Speciale bevoegdheden kwartaalbeoordeling, externe toegang strikt tijdelijk

Speciale bevoegdheden worden minimaal ieder kwartaal beoordeeld; externe leveranciers krijgen alleen strikt risicogestuurd, tijdelijk en voorwaardelijk netwerktoegang.

- Soort eis: baseline
- bron: BIO2 | 8.02.01 / 8.05.01 | selectieve verzwaring
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-06 — Wettelijke CSIRT-meldingen en CVD-procedure ingericht

Voor kritieke voorzieningen omvat de incidentprocedure expliciet wettelijke CSIRT-meldingen, verwerking van meldingen in risicobehandeling en een ingerichte CVD-procedure (Coordinated Vulnerability Disclosure).

- Soort eis: baseline
- bron: BIO2 | 5.24.07 / 5.24.08 | selectieve verzwaring
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-07 — Bestuurlijke besluitplicht bij change of control kritieke categorie

Voor change of control, fusies, verkoop of significante wijzigingen in eigendom, zeggenschap of operationele afhankelijkheden geldt bestuurlijke besluitplicht. Daarbij wordt expliciet beoordeeld of aanvullende maatregelen volstaan of dat herplaatsing of exit nodig is.

- Soort eis: referentie
- bron: DigiD/change-of-control | aanvullend
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-08 — Kritieke beheer- en supporttaken onder zwaardere organisatie/EU-regie

Kritieke beheer- en supporttaken staan aantoonbaar onder zwaardere organisatie- of EU-regie en worden periodiek getoetst op uitvoerbaarheid bij verstoring.

- Soort eis: referentie
- bron: EU | SOV-4 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-09 — Security operations Profiel C onder maximale of gescheiden organisatie/EU-regie

Voor kritieke Profiel C-componenten staan security operations, logging, monitoring, kwetsbaarhedenbeheer, patching, incidentonderzoek, forensische toegang en compliancebewijs onder maximale of selectief gescheiden organisatie- of EU-regie. De de organisatie beschikt, of kan via een geaccepteerde partij beschikken, over zelfstandige toegang tot relevante logdata, detecties, auditsporen, kwetsbaarheidsinformatie en verantwoordingsinformatie.

- Soort eis: referentie
- bron: EU | SOV-7 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-10 — Jurisdiction & Governance als knock-outcriterium

Jurisdiction & Governance wordt als knock-outcriterium toegepast: ultimate parent in EU/EEA/EFTA, juridisch gevestigd in Europa en vrij van decisive non-EU control; wie hier niet aan voldoet, valt uit de tender.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §2 I / §5 step 1 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-11 — Vitale dienstverlening alleen onder strikte voorwaarden uitbesteed

Vitale dienstverlening kan alleen onder voorwaarden worden uitbesteed; resultaatverantwoordelijkheid voor vitale diensten blijft binnen de overheid.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 2.1 / 2.2 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-12 — Geschiktheidstest en risicoanalyse bij overname leverancier

Bij beëindiging wordt continuïteit expliciet geborgd; bij overnames van gecontracteerde leveranciers volgt opnieuw een geschiktheidstest en risicoanalyse.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 6.1 / 6.2 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-13 — Forensische toegang onafhankelijk van leveranciersmedewerking geborgd

Voor kritieke voorzieningen is aantoonbaar geborgd dat incidentonderzoek, forensische analyse en toegang tot relevante logging niet uitsluitend afhankelijk zijn van de bereidheid of standaardprocessen van de leverancier.

- Soort eis: organisatiespecifiek
- bron: Organisatie-specifieke aanscherping
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-14 — Dreigingsinformatie kroonjuwelen leidt tot versnelde besluitvorming

Gerichte attenderingen, beveiligingsadviezen en dreigingsinformatie voor kroonjuwelen en trust anchors leiden tot versnelde beoordeling, expliciete besluitvorming en aantoonbare aanpassing van maatregelen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | gerichte dreigingsinformatie en versnelde opvolging (Cbb art. 17) | wettelijke ondergrens/maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-15 — Expliciete beoordeling leveranciers met onaanvaardbare risico's

Voor kritieke componenten wordt expliciet beoordeeld of producten of diensten van specifieke leveranciers onaanvaardbare risico's meebrengen; waar nodig wordt toegewerkt naar vervanging, uitsluiting of een alternatief pad.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | leveranciers met nationale-veiligheidsrisico's (Cbb art. 18) | selectieve verzwaring
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-16 — Langdurige uitvalscenario's uitgewerkt voor kroonjuwelen

Voor kroonjuwelen, vertrouwensvoorzieningen en voorzieningen met disproportionele maatschappelijke of continuïteitsimpact zijn scenario's uitgewerkt voor langdurige onbeschikbaarheid, sabotage, ketenuitval, verlies van beheercontrole, verstoring van identity/toegang, datatoegang of uitval van kritieke leveranciers.

- Soort eis: anticiperend
- bron: Wwke/CER | crisisbestendigheid
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-17 — Kritieke afhankelijkheden niet volledig bij één onbeheersbare partij

Kritieke operationele afhankelijkheden in beheerketen, support, monitoring, logging, identity, privileged access en herstelprocessen mogen niet zonder expliciet besluit volledig samenvallen bij één onbeheersbare leverancier, jurisdictie, platform of beheerketen.

- Soort eis: anticiperend
- bron: Wwke/CER | ketenafhankelijkheid
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-18 — Crisisbestendige regie- en escalatieafspraken voor geselecteerde voorzieningen

Voor geselecteerde voorzieningen zijn crisisbestendige regie- en escalatieafspraken ingericht, inclusief prioritaire ondersteuning, toegang tot configuratie- en herstelinformatie, bestuurlijke escalatie, noodwijzigingen, overdracht en melding waar dat juridisch of bestuurlijk vereist is.

- Soort eis: anticiperend
- bron: Wwke/CER | escalatie en melding
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-OS-19 — Periodieke rapportage crisisbestendigheid Profiel C

Voor Profiel C-voorzieningen wordt periodiek gerapporteerd over de actuele staat van crisisbestendigheid, openstaande afhankelijkheden, testresultaten, restrisico's, uitzonderingen en verbetermaatregelen.

- Soort eis: anticiperend
- bron: Wwke/CER | aantoonbaarheid
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

### Technologisch (24)

#### SVB-A-TS-01 — Exit-strategie vastgelegd in contract

Voorafgaand aan contractering wordt beoordeeld of leveranciersafhankelijkheid beheersbaar is; een expliciet uitgewerkte exit-strategie is vast onderdeel van het contract.

- Soort eis: baseline
- bron: BIO2 | 5.20.06 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: BIO2-basis. Ook bij licenties word je afhankelijk.

#### SVB-A-TS-02 — Back-up en herstelbeleid ingericht

Back-upbeleid, expliciete RPO/RTO-afweging, gescheiden back-uplocatie en minimaal jaarlijkse hersteltest zijn verplicht ingericht.

- Soort eis: baseline
- bron: BIO2 | 8.13.01 t/m 8.13.04 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: BIO2-basis. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-A-TS-06 — Gebruik van standaarden en interoperabiliteit geborgd

Gebruik van standaarden en interoperabiliteit wordt in sourcing geborgd; de mate van overdraagbaarheid van diensten wordt expliciet meegenomen in de keuze van de sourcing-leveringsvorm.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 2.2 / 2.6 | basis
- Spoor: hoort bij SEAL-4 (profiel A) · geen scopevoorwaarde: Geen kenmerk in de tekst.

#### SVB-A-TS-09 — Toegangsbeleid en assetbeheer vastgelegd

Logische en fysieke toegang en het beheer van kritieke assets zijn beleidsmatig vastgelegd en aantoonbaar toegepast.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | Toegangsbeleid en assetbeheer (Cbw art. 21 lid 3i; Cbb art. 15 en 16) | wettelijke ondergrens
- Spoor: hoort bij SEAL-4 (profiel A) · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-TS-01 — Opdrachtspecifieke architectuur beschikbaar

Voor Profiel B-voorzieningen met verhoogde afhankelijkheid, gegevensgevoeligheid of continuïteitsimpact is een actuele opdrachtspecifieke architectuur beschikbaar. Deze bevat ten minste de relevante locaties van verwerking, opslag, transport, beheeractiviteiten, gebruikte infrastructuur- en systeemcomponenten, toegewezen IT-functies, beheerketens en materiële subverwerkers.

- Soort eis: referentie
- bron: ABRO | 5.3.1 | referentiepunt / versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-TS-02 — Leverancier ondersteunt exit- en retransitiestrategie

Voor Profiel B-voorzieningen ondersteunt de leverancier de exit- en retransitiestrategie van de organisatie met actuele documentatie, overdraagbare configuratie- en datainformatie, redelijke medewerking, testbare overdrachtsafspraken en inzicht in afhankelijkheden die exit kunnen belemmeren.

- Soort eis: referentie
- bron: ABRO | 5.5.3 | referentiepunt / versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-TS-04 — Hoog-risico kwetsbaarheden versneld gemitigeerd

Hoog-risico kwetsbaarheden worden versneld gemitigeerd; internetfacing systemen worden periodiek en release-gebonden getest, en bij niet-mitigeerbare high-risk bevindingen mag geen productiegang plaatsvinden.

- Soort eis: baseline
- bron: BIO2 | 8.08.01 t/m 8.08.05 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-TS-07 — Open standaarden en open-source ter beperking lock-in

Diensten worden gebouwd op open standaarden en overwegend open-source software om vendor lock-in te beperken, interoperabiliteit te borgen en operationele reversibility mogelijk te maken.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §2 II | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · voorwaarde extra_eisen_bestuur = ja: extra_eisen_bestuur is ja -> ja

#### SVB-B-TS-09 — Lock-in actief beperkt via portabiliteit en overdraagbaarheid

Lock-in wordt actief beperkt via interoperabiliteit, overdraagbaarheid, beheersing van huidige en toekomstige retransitierisico's en maatregelen om continuïteit tijdens overdracht te waarborgen.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 3.4 / 4.1 / 4.2 / 4.3 / 5.2 | versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4.

#### SVB-B-TS-10 — MFA en beveiligde communicatie op beheer- en supportkanalen

Waar passend worden multifactorauthenticatie, continue authenticatie en beveiligde communicatie toegepast op beheer-, support- en crisiscommunicatiekanalen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | MFA en beveiligde communicatie waar passend (Cbw art. 21 lid 3j) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-B-TS-11 — Herstel- en continuïteitsmaatregelen aantoonbaar verbeterd

Voor kritieke diensten zijn herstel- en continuïteitsmaatregelen zodanig ingericht dat verstoring, herstel en afhankelijkheid van leveranciers aantoonbaar beter beheersbaar zijn.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | continuïteit en herstel voor kritieke diensten (Cbw art. 21 lid 3c; Cbb art. 9) | wettelijke ondergrens/versterkt
- Spoor: hoort bij SEAL-4 (profiel B) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · beheerder: de leverancier beheert de dienst, dus dit vraagt u van hem

#### SVB-C-TS-01 — Aantoonbare leveranciersondersteuning exit, architectuurtransparantie en toetsing

Voor Profiel C-componenten levert de leverancier aantoonbare ondersteuning voor exit, compliance-onderzoeken, architectuurtransparantie en toetsing van relevante wijzigingen. De de organisatie beschikt over actuele en toetsbare informatie over architectuur, beheerketen, locaties, subverwerkers, kritieke systeemcomponenten, control-plane-afhankelijkheden, logging, sleutelbeheer, continuïteitsvoorzieningen en exit-afhankelijkheden. Wijzigingen worden vooraf beoordeeld op soevereiniteitsimpact en restrisico.

- Soort eis: referentie
- bron: ABRO | 5.5.3 / 5.3.1 / 5.5.1 | referentiepunt / Profiel C
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-02 — Exit kroonjuwelen verbonden met hersteldoelen en getoetst herstelvermogen

Voor kroonjuwelen is exit niet alleen contractueel benoemd, maar verbonden met expliciete hersteldoelen, gescheiden back-upopslag en periodiek getoetst herstelvermogen.

- Soort eis: baseline
- bron: BIO2 | 5.20.06 / 8.13.02 t/m 8.13.04 | selectieve verzwaring
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-03 — Portabiliteit-by-design; leveranciersafhankelijkheden op expliciet besluit

Portabiliteit-by-design is uitgangspunt voor de betreffende component; leveranciersspecifieke afhankelijkheden zijn alleen toegestaan op basis van expliciet besluit.

- Soort eis: referentie
- bron: EU | SOV-6 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-04 — Aantoonbaar alternatief landingpad, second source of gescheiden voorziening

Er bestaat een aantoonbaar alternatief landingpad, second source, fallback of gescheiden/hybride voorziening waar dat nodig is om handelingsvermogen bij verstoring te borgen.

- Soort eis: referentie
- bron: EU | SOV-6 | SEAL-4 maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-05 — Sovereign prison niet geaccepteerd voor kritieke digitale voorzieningen

Voor kritieke digitale voorzieningen wordt een 'sovereign prison' niet geaccepteerd: EU-opslag op gesloten, propriëtaire buitenlandse kerntechnologie zonder reversibility is expliciet een onwenselijk risicopatroon.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §1 / §2 II | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-06 — Minimumniveaus soevereiniteit als technische specificaties in aanbesteding

Voor strategische aanbestedingen worden minimumniveaus voor technische, operationele en data-soevereiniteit rechtstreeks in de uitvraag gezet als technische specificaties en scoringscriteria.

- Soort eis: referentie
- bron: EuroStack | Buy European Framework §5 step 2 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-07 — Exit-plannen periodiek getest

Exit-plannen worden periodiek getest; bevindingen leiden tot een bijgewerkte versie van het exit-plan.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | 6.3 | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-08 — Dubbele dijkbewaking bij overdracht dienstverlening

Bij overdracht van dienstverlening wordt 'dubbele dijkbewaking' geborgd, zodat kennis en kundigheid niet direct wegvallen na decharge van de latende partij.

- Soort eis: referentie
- bron: Rijksbrede Handreiking IT-sourcing | fase 6, activiteit 2 / dubbele dijkbewaking | maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-09 — Aanvullende organisatie-eisen bij hoge bestuurlijke impactanalyse

Waar de bestuurlijke impactanalyse daartoe aanleiding geeft, kunnen binnen Profiel C aanvullende organisatie-specifieke eisen worden gesteld, zoals zwaardere logische of fysieke scheiding, separate vertrouwensvoorzieningen, een nationaal alternatief pad of aanvullende crisisdoordraai-eisen. Deze aanscherpingen zijn het gevolg van expliciete bestuurlijke keuzes en vormen geen 'SEAL-5', maar extra SVB-eisen binnen het maximale profiel.

- Soort eis: organisatiespecifiek
- bron: Organisatie-specifieke aanscherping
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-10 — Noodvoorzieningen en crisiscommunicatie voor trust anchors ingericht

Voor trust anchors en kroonjuwelen zijn noodvoorzieningen, crisiscommunicatie en herstelvoorzieningen expliciet ingericht voor doordraai bij verstoring van primaire beheer- of leverancierskanalen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | continuïteit, noodvoorzieningen en crisiscommunicatie (Cbw art. 21 lid 3c en j; Cbb art. 9) | wettelijke ondergrens/maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-11 — Kritieke beheerrollen en privileged access gescheiden en zwaarder gemonitord

Kritieke beheerrollen, privileged access en noodtoegang zijn expliciet aangewezen, zoveel mogelijk gescheiden en zwaarder gemonitord; waar volledige scheiding niet mogelijk is, wordt dit onderbouwd en voorzien van compenserende maatregelen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- bron: Cbw/Cbb | scheiding van kritieke rollen en toegangen (Cbw art. 21 lid 3i en j; Cbb art. 6, 14 en 15) | wettelijke ondergrens/maximaal
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · wettelijke eis: valt nooit weg door de scope · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-12 — Aantoonbaar uitvoerbaar uitwijk- en doorstartpad voor kritieke componenten

Voor kritieke componenten volstaat een papieren exitplan niet; er is een aantoonbaar uitvoerbaar uitwijk-, doorstart- of alternatief handelingspad waarmee de de organisatie de dienstverlening kan herstellen, tijdelijk gecontroleerd kan voortzetten of naar een alternatief kan overbrengen wanneer de reguliere keten niet beschikbaar is.

- Soort eis: anticiperend
- bron: Wwke/CER | herstel/uitwijk/doorstart
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

#### SVB-C-TS-13 — Hersteldata kroonjuwelen niet volledig afhankelijk van één leverancier

Voor kroonjuwelen en vertrouwensvoorzieningen zijn hersteldata, configuratie, documentatie, exportmogelijkheden, sleutelmaterialen en beheerinformatie zodanig geborgd dat herstel of doorstart niet volledig afhankelijk is van de beschikbaarheid of medewerking van één kritieke leverancier of beheerketen.

- Soort eis: anticiperend
- bron: Wwke/CER | herstel/uitwijk/doorstart
- Spoor: hoort bij SEAL-4 (profiel C) · Nog niet op scope beoordeeld; staat erin op grond van SEAL-4. · doelgroep nog niet bepaald; voorlopig de leverancier

## Weggelaten, en waarom

Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Achter elke reden staat waardoor hij wegvalt: door het SEAL-niveau, of doordat hij niet over deze aankoop gaat.

Geen.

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
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-06 — Jaarlijkse leveranciersbeoordeling op IB-eisen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-07 — Netwerktoegang externe leveranciers risicogestuurd en tijdelijk**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-13 — Operationele soevereiniteitseisen in inkoopcriteria**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-14 — Leveranciersconcentratie en financiële gezondheid bewaakt**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-15 — Dreigingsanalyse statelijke actoren expliciet betrokken**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-17 — Toeleveranciersbeveiliging aantoonbaar beoordeeld**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-19 — Doeltreffendheid maatregelen periodiek geëvalueerd**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-20 — Ernstige verstoringen geïdentificeerd voor continuïteitskritieke voorzieningen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-03 — CSP-beleid voor clouddienstenselectie en -beëindiging**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-05 — Aanvullende governance bij change of control**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-08 — Modulaire sourcing en multi-leverancier-aanpak**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Dit regelt de opdrachtgever zelf; het hoort niet als eis in het bestek.

---

Bibliotheek: data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml.
Gegenereerd: met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert.
Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.
