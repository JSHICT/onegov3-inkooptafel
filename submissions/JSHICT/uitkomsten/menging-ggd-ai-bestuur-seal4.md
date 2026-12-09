# Eisen voor digitale autonomie — Forensische applicatie, zwaar

- Aanschaf: Forensische applicatie als clouddienst met AI-ondersteuning bij verslaglegging
- Organisatie: GGD (fictieve variant)
- Niveau: SEAL-4 (eigen keuze)

## Hoe het niveau tot stand kwam

U kiest zelf SEAL-4. Dat is hoger dan SEAL-3, waar de tool op uitkomt: uw aankoop komt uit op SVB-profiel B en daarmee indicatief op SEAL-3, omdat het proces kritiek is. De reden die u opgaf: Het bestuur merkt medische gegevens van arrestanten aan als kroonjuweel en kiest daarom profiel C (fictief, voor de test).

Wat de classificatietoets over uw aankoop zegt:

- Het proces is kritiek: de gevolgen van 72 uur uitval zijn ernstig, en er is geen noodoplossing.
- De gegevens zijn geheim. Dat volgt uit het ja-antwoord op vraag V3 van de classificatietoets.

Bij beschikbaarheid en integriteit telt de hoogste score van alle vragen; er wordt niet opgeteld of gemiddeld. Vertrouwelijkheid heeft drie standen: openbaar, vertrouwelijk of geheim. Achterin, onder Begrippen, staat waar die toets staat.

## DACC-indicatie (eigen voorstel, informatief)

- K (kritikaliteit van het proces): K4: Kritiek proces. Valt het uit, dan zijn de gevolgen ernstig en is er geen goede noodoplossing. (toets: kritiek)
- D (classificatie van de gegevens): D4: Geheime informatie. Uitlekken kan levens in gevaar brengen of grote schade doen. (toets: geheim)
- Indicatie: K4 en D4 geven SEAL-4. Het niveau uit de regels is SEAL-3.
- Verschil: De DACC-indicatie (eigen voorstel) komt uit op SEAL-4; de regels uit de SVB-profielen op SEAL-3. U kunt zelf een hoger niveau kiezen, met een reden.

Dit is een eigen voorstel, niet afgestemd met het DACC. Het team heeft de klassen en de tabel zelf bedacht, omdat de definities van het DACC niet beschikbaar zijn. De indicatie beslist niets: het niveau komt uit de SVB-profielen.

## Samenvatting

| | Aantal |
|---|---|
| Van toepassing | 87 |
| Weggelaten | 0 |
| Te controleren | 0 |
| Wat u zelf regelt | 27 |
| Bibliotheek | 114 |

## Eisen die van toepassing zijn

Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past. Wat de woorden en de afkortingen betekenen, staat achterin onder Begrippen en Bronnen.

### Data (25)

#### SVB-A-DS-01 — Informatiebeveiliging en toegangsbeperking

**Dit betekent voor u:** Uw gegevens met een bijzonder belang worden apart gehouden, en alleen medewerkers die ze voor hun werk nodig hebben, kunnen erbij.

Informatie met specifiek belang wordt fysiek en/of logisch gescheiden; toegang blijft beperkt tot gebruikers die die informatie voor hun taak nodig hebben.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.03.01 / 8.03.02 · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-DS-02 — Basislogging ingericht

**Dit betekent voor u:** Wat er in uw systeem gebeurt wordt vastgelegd en lang genoeg bewaard, zodat u ook een aanval die lang onopgemerkt bleef kunt nagaan.

Logging wordt minimaal en herleidbaar ingericht, inclusief verplichte logelementen, overzicht van logbestanden en risicogedreven bewaartermijnen, mede afgestemd op langdurige aanwezigheid van aanvallers.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.15.01 t/m 8.15.04 · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-DS-03 — Verwerking en datalocatie contractueel herleidbaar

**Dit betekent voor u:** In contract en techniek ligt vast waar uw gegevens staan, wie ze verwerkt en wie erbij kan, binnen het juridische kader dat u kiest.

Verwerking, opslag en toegang zijn contractueel en technisch herleidbaar ingericht binnen het gekozen juridische kader, inclusief expliciete vastlegging van datalocatie waar relevant.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-3 · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier.

#### SVB-A-DS-05 — Lifecycle-controls voor data

**Dit betekent voor u:** Het is vastgelegd, en het werkt ook, hoe u uw gegevens exporteert, hoe lang ze bewaard worden en hoe ze aan het einde worden vernietigd.

Lifecycle-controls voor export, bewaartermijnen, vernietiging en beëindiging zijn vastgelegd en uitvoerbaar.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doelen SOV-3 en SOV-6 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G07 (Volledige data-export inclusief metadata) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Data inclusief structuur en metadata is volledig exporteerbaar in open formaat zodat migratie mogelijk blijft.

- Sluit aan op: GIBIT 2025, Artikelen · artikel 29.6 onder ii (Exit-plan, overstap) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > het door Leverancier vernietigen van de Data waarvoor Opdrachtgever verantwoordelijk is (tegen afgifte van een verklaring van vernietiging);

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-DS-06 — Privileged access op data beperkt en gelogd

**Dit betekent voor u:** Accounts met beheerrechten op uw gegevens zijn beperkt; wat ermee gebeurt wordt vastgelegd, en wie ze heeft wordt regelmatig opnieuw bekeken.

Privileged access op data en beheerfuncties is beperkt, gelogd en periodiek herbeoordeeld.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doelen SOV-3 en SOV-4 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE S04 (Toegangsbeperking leverancier; alleen SaaS) — volledig  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Toegang tot data is beperkt, gecontroleerd en gelogd.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-DS-01 — Data inclusief metadata binnen EER — contractueel en technisch

**Dit betekent voor u:** Uw gegevens, ook die over gebruik, blijven waar passend in Nederland, of na een bewust besluit in de Europese Economische Ruimte; ook het beheer gebeurt daar.

Data van de opdrachtgever, inclusief metadata en telemetrie, worden waar passend contractueel en technisch binnen Nederland of — na expliciete besluitvorming — de EER gehouden; beheer en onderhoud van de relevante clouddienst vinden binnen de EER plaats.

- Soort eis: referentie
- Bron: ABRO · 5.1.4 / 5.1.5 · geldt vanaf SEAL-3
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G11 (EU/EER-jurisdictie of gelijkwaardig beschermingsniveau) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Data en dienstverlening vallen onder Europese wetgeving of gelijkwaardige bescherming.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de dienst in de cloud draait. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-DS-02 — Sleutelbeheer onder regie organisatie of goedgekeurde derde

**Dit betekent voor u:** De sleutels waarmee uw gegevens versleuteld zijn, beheert u zelf of een partij die u goedkeurt, en niet de cloudaanbieder.

Sleutelbeheer staat aantoonbaar onder regie van de opdrachtgever of van een expliciet goedgekeurde derde partij, niet van de CSP zelf.

- Soort eis: referentie
- Bron: ABRO · 5.4.1 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de dienst in de cloud draait. Het antwoord is ja, dus hij geldt hier. · Deze eis geldt als er bijzondere of geheime gegevens in zitten. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-DS-03 — Logintegriteit geborgd

**Dit betekent voor u:** Wordt een logbestand ten onrechte gewijzigd of gewist, dan is dat een beveiligingsincident. U laat de logbestanden naar risico periodiek nakijken door een onafhankelijke persoon.

Oneigenlijke wijziging of verwijdering van loggegevens wordt als informatiebeveiligingsincident behandeld; de entiteit bepaalt risicogedreven periodieke integriteitstoetsing door een onafhankelijke functionaris.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.15.05 / 8.15.06 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-DS-04 — Cryptografiebeleid met sleutelbeheerverantwoordelijkheid

**Dit betekent voor u:** In uw beleid voor versleuteling (cryptografie) staat wanneer u versleutelt, wie de sleutels beheert en op welke normen en sterkte de bescherming rust.

Cryptografiebeleid legt vast wanneer cryptografie wordt toegepast, wie sleutelbeheer uitvoert en op welke normen en sterkte het beschermingsniveau is gebaseerd.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.24.01 / 8.24.04 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-DS-05 — Aanvullende transparantie bij support- en beheerdata-toegang

**Dit betekent voor u:** Komt de leverancier via support of beheer bij uw gegevens, dan gelden extra meldafspraken. Vraagt een buitenlandse overheid erom, dan hoort u dat, waar dat mag.

Voor toegang tot gegevens via support- of beheersituaties gelden aanvullende transparantie- en meldafspraken, inclusief informatieplicht waar juridisch mogelijk bij informatieverzoeken van buitenlandse overheden.

- Soort eis: referentie
- Bron: DigiD/change-of-control · aanvullend · geldt vanaf SEAL-3
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G14 (Verplichting tot juridisch betwisten van datavorderingen) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Leverancier betwist externe toegangsvorderingen en informeert de gemeente.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-DS-06 — Aanvullende datacontroles waar risico dat vereist

**Dit betekent voor u:** Vraagt het risico of de gevoeligheid daarom, dan krijgen uw gegevens extra bescherming, zoals apart zetten, namen vervangen door codes of strenger verwijderen.

Aanvullende datacontroles worden toegepast waar risico of gevoeligheid dat vereist, zoals segmentatie, pseudonimisering, scheiding van datasets of verscherpte export- en verwijdermechanismen.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-3 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als er bijzondere of geheime gegevens in zitten. Het antwoord is ja, dus hij geldt hier. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-DS-07 — AI-diensten: datagebruik contractueel en technisch beheerst

**Dit betekent voor u:** Bij een AI-dienst ligt vast wat er met uw gegevens gebeurt: waar ze verwerkt worden, of ze bewaard worden en of het model ervan leert.

Voor AI-diensten zijn datagebruik, no-training/no-retention, inferentielocatie, logging, modeltelemetrie, embeddings, fine-tuning, verwijderbaarheid en gebruik voor modelverbetering contractueel, technisch en bewijsbaar beheerst.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-3 · geldt vanaf SEAL-3
- Sluit aan op: GIBIT 2025, Artikelen · artikel 14.6 (AI-systemen) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Leverancier waarborgt dat het AI-systeem capaciteiten heeft die de automatische registratie van gebeurtenissen tijdens de werking van het AI-systeem (‘logging’) mogelijk maken.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als er AI in de dienst zit. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-DS-08 — Klantdata exclusief binnen EU — technisch verifieerbaar

**Dit betekent voor u:** Al uw gegevens, ook de back-ups, blijven binnen de EU, en de aanbieder kan aantoonbaar niet bij uw onversleutelde gegevens.

Alle klantdata, inclusief metadata en back-ups, verblijven exclusief binnen de EU; er zijn verifieerbare technische maatregelen die toegang van de provider tot onversleutelde klantdata cryptografisch onmogelijk maken.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §2 IV · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier. · Deze eis geldt als uw bestuur extra autonomie heeft gevraagd. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-DS-09 — Aanvullende contracteisen bij vitale diensten of bijzondere gegevens

**Dit betekent voor u:** Gaat het om een vitale dienst of om bijzondere gegevens, dan neemt u extra contractafspraken op over onderaannemers, beveiliging en uw recht om te controleren.

Bij vitale diensten of diensten met bijzondere gegevens worden aanvullende contractuele voorwaarden opgenomen rond onderaannemers, informatiebeveiliging en auditrechten.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 3.5 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als er bijzondere of geheime gegevens in zitten, of als het proces kritiek is. De antwoorden zijn ja en ja, dus hij geldt hier.

#### SVB-B-DS-10 — Classificatie en cryptografie gekoppeld aan workload-risicoanalyse

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: bij gevoelige gegevens zijn indeling, versleuteling en beveiligingseisen uitdrukkelijk gekoppeld aan de risicoanalyse van deze dienst; wijzigingen zijn na te gaan.

Voor gevoelige datasets zijn classificatie, cryptografie en beveiligingseisen expliciet gekoppeld aan de workload-risicoanalyse; wijzigingen hierin zijn beheerst en herleidbaar.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · classificatie, cryptografie en workloadspecifieke beveiligingseisen (Cbw art. 21 lid 3a, h en i; Cbb art. 7, 13 en 16) · wettelijke ondergrens/versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-C-DS-01 — Nederland als voorkeurslocatie voor kroonjuweel-data

**Dit betekent voor u:** Uw gegevens, ook log-, beheer- en supportgegevens, staan bij voorkeur in Nederland. Elders in Europa (EER) mag als u alle eisen aantoont; daarbuiten alleen na uitdrukkelijk besluit.

Voor Profiel C-componenten geldt Nederland als voorkeurslocatie voor data van de organisatie, inclusief metadata, telemetrie, logging-, beheer- en supportdata. Verwerking binnen de EER kan bestuurlijk acceptabel zijn wanneer aantoonbaar wordt voldaan aan eisen voor gegevenslocatie, toegang, beheer, logging, support, subverwerkers, sleutelbeheer, exit en toetsing en verantwoording. Afwijkingen buiten de EER vragen expliciete besluitvorming, mitigerende maatregelen en restrisicoacceptatie. Indien ABRO formeel van toepassing wordt verklaard, gelden de ABRO-eisen als contractuele ondergrens.

- Soort eis: referentie
- Bron: ABRO · 5.1.4 · referentiepunt / mogelijke contractuele ondergrens · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-02 — Sleutelbeheer bij organisatie — BYOK/HYOK/HSM/dual control

**Dit betekent voor u:** U houdt de regie over de sleutels van uw versleutelde gegevens, of een partij die u goedkeurt. De cloud- of hostingaanbieder kan nooit alleen over sleutels beschikken.

Voor Profiel C-componenten ligt de regie op sleutelbeheer bij de organisatie of bij een expliciet goedgekeurde derde partij met contractuele, technische en organisatorische waarborgen. De cloud- of hostingprovider is niet de enige sleutelhouder en mag niet zelfstandig kunnen beschikken over sleutelmateriaal, herstelmogelijkheden of kritieke decryptiebevoegdheden. Waar passend worden BYOK, HYOK, HSM, gescheiden sleutelbeheer, dual control, break-glass-procedures en periodieke sleutelbeheer-assurance toegepast.

- Soort eis: referentie
- Bron: ABRO · 5.4.1 · referentiepunt / Profiel C · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-03 — Cryptografie en cryptografische continuïteit verzwaard

**Dit betekent voor u:** Voor kritieke gegevens zijn versleutelingsbeleid, sleutelbeheer en het blijven werken van de versleuteling zwaarder geregeld; waar nodig heeft u afspraken over reservecertificaten van een andere leverancier.

Voor kritieke gegevensverwerking worden cryptografiebeleid, sleutelbeheer en cryptografische continuïteit verzwaard ingericht; waar nodig zijn afspraken over reservecertificaten van een alternatieve leverancier onderdeel van BCM-gereedheid.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.24.01 / 8.24.04 / 8.24.05 · selectieve verzwaring · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-04 — Bestuurlijke governance bij informatieverzoeken en eigendomswijzigingen

**Dit betekent voor u:** Vraagt een overheid om gegevens, of wisselt de leverancier van eigenaar, dan gelden extra afspraken: escalatie naar uw bestuur, en waar passend een meld- en bezwaarplicht.

Voor informatieverzoeken van overheidsinstanties, data-toegang en eigendomswijzigingen gelden aanvullende governance-eisen, inclusief escalatie, bestuurlijke betrokkenheid en waar passend contractuele verzet- en meldplichten.

- Soort eis: referentie
- Bron: DigiD/change-of-control · aanvullend · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-05 — Maximale regie op toegang en verwerking kroonjuwelen

**Dit betekent voor u:** Voor uw kroonjuwelen (uw belangrijkste gegevens en systemen) houdt u maximale regie over toegang en verwerking; kritieke gegevens en beheerinformatie worden strenger gescheiden of beperkt.

Voor de betreffende kroonjuwelen wordt maximale regie op toegang en verwerking verlangd; kritieke data, metadata en beheerinformatie worden zwaarder gescheiden of beperkt behandeld.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-3 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-06 — AI-verwerking Profiel C maximaal of selectief gescheiden beheerst

**Dit betekent voor u:** Bij kritieke AI houdt u maximale of gescheiden regie over uw gegevens, ook prompts en logging. Trainen, het model verbeteren of ander gebruik mag alleen na een bestuursbesluit.

Voor kritieke AI-toepassingen of AI-verwerking binnen Profiel C worden datagebruik, promptdata, embeddings, modeltelemetrie, inferentie, modelhosting, sleutelbeheer, logging, verwijderbaarheid en beheerketen maximaal of selectief gescheiden beheerst. Gebruik voor training, modelverbetering of niet-SVB-doeleinden is uitgesloten tenzij expliciet en bestuurlijk gemotiveerd afgeweken wordt.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-3 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-07 — Sovereignty washing voorkomen — volledige datacontrole inclusief metadata

**Dit betekent voor u:** Voor uw kroonjuwelen is opslag in de EU niet genoeg: u heeft echte controle, ook over metadata en back-ups, en de aanbieder kan niet onversleuteld bij uw gegevens.

Voor kroonjuwelen is louter EU-datalocatie onvoldoende; datacontrole inclusief metadata, back-ups en onversleutelde provider-toegang moet zodanig zijn ingericht dat 'sovereignty washing' en schijnbescherming worden voorkomen.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §1 / §2 IV · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-08 — Verzwaarde contracteisen onderaannemers als harde voorwaarde

**Dit betekent voor u:** Bij een vitale dienst of bijzondere gegevens zijn zware contracteisen over onderaannemers, beveiliging en uw recht om te controleren een harde voorwaarde, geen wens.

Voor vitale diensten of diensten met bijzondere gegevens worden verzwaarde contracteisen rondom onderaannemers, informatiebeveiliging en auditrechten niet als nice-to-have maar als harde voorwaarde gehanteerd.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 3.5 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-DS-09 — Cryptografische behendigheid voor trust anchors

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: voor vertrouwensvoorzieningen (trust anchors) en kroonjuwelen kunt u sleutels en versleuteling snel en beheerst aanpassen als dreiging of normen veranderen.

Voor trust anchors en kroonjuwelen is cryptografiebeleid uitgewerkt op zodanig niveau dat sleutel- en encryptiekeuzes snel en beheerst kunnen worden aangepast aan veranderende dreiging, kwetsbaarheden of normering.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · cryptografie en cryptografische behendigheid (Cbw art. 21 lid 3h; Cbb art. 13) · wettelijke ondergrens/maximaal · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### JSHICT-AVG-28 — Verwerkersovereenkomst volgens artikel 28 AVG

**Dit betekent voor u:** U sluit met de leverancier een verwerkersovereenkomst volgens de privacywet (AVG), en hij gebruikt persoonsgegevens alleen zoals u schriftelijk opdraagt.

De opdrachtnemer sluit met de opdrachtgever een verwerkersovereenkomst die voldoet aan artikel 28 AVG, en verwerkt persoonsgegevens alleen op schriftelijke instructie van de opdrachtgever.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Algemene verordening gegevensbescherming (AVG) · art. 28 lid 3
- Sluit aan op: GIBIT 2025, Artikelen · artikel 31.1 (Verwerkersrelatie) — volledig  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Voor zover Leverancier in het kader van de uitvoering van de Overeenkomst persoonsgegevens voor Opdrachtgever in de hoedanigheid van verwerker in de zin van de Algemene Verordening Gegevensbescherming verwerkt, is op die verwerking de Verwerkersovereenkomst van toepassing.

- Spoor: Hoort bij niveau SEAL-4. · Wettelijke eis. Of hij geldt, volgt uit de wet zelf: · Deze eis geldt als de dienst persoonsgegevens verwerkt. Het antwoord is ja, dus hij geldt hier. · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier.

### Operationeel (38)

#### SVB-A-OS-01 — Jaarlijkse leverancierscontrole en auditrecht

**Dit betekent voor u:** De leverancier laat elk jaar zien dat hij aan de eisen voldoet. U controleert dat ook zelf, en u kunt een externe audit laten doen.

Leveranciers tonen jaarlijks in opzet, bestaan en werking aan dat zij aan de gestelde eisen voldoen; de entiteit voert daarnaast zelfstandig validatieonderzoek uit en borgt de mogelijkheid tot externe audit.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.20.03 / 5.20.04 · geldt vanaf SEAL-2
- Sluit aan op: GIBIT 2025, Artikelen · artikel 28.1 (Controlerecht) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Opdrachtgever is gerechtigd de naleving door Leverancier van de wezenlijke verplichtingen uit hoofde van de Overeenkomst, de Inkoopvoorwaarden en de daarmee samenhangende overeenkomsten (SLA, Verwerkersovereenkomst, etc.), alsmede de juistheid van toegezonden facturen, binnen een redelijke termijn door een onafhankelijke ter zake deskundige aan geheimhouding gebonden derde te laten controleren.

- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G22 (Onafhankelijk audit- en toezichtrecht) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Gemeente kan audits laten uitvoeren door onafhankelijke partijen op dienstverlening en beveiliging.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier.

#### SVB-A-OS-02 — Incidentafhandelingsproces ingericht

**Dit betekent voor u:** U heeft één plek om incidenten te melden, een vaste werkwijze, iemand die ze oplost, een maandelijks verslag en een lijn naar crisisbeheersing.

Er is een toegankelijk meldloket, een formele meldprocedure, expliciete proceseigenaarschap voor incidentoplossing, maandelijkse rapportage en koppeling met crisisbeheersing.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.24.01 t/m 5.24.05 · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-OS-03 — Rollen, verantwoordelijkheden en escalatiepaden vastgelegd

**Dit betekent voor u:** U legt vast wie in de beheerketen waarvoor verantwoordelijk is, en bij wie een probleem terechtkomt als het niet wordt opgelost.

Rollen, verantwoordelijkheden en escalatiepaden in de beheerketen zijn expliciet vastgelegd.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-4 · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-OS-04 — Incidentafhandeling, logging en monitoring basisniveau

**Dit betekent voor u:** U kunt laten zien dat incidenten worden afgehandeld, dat wordt vastgelegd wat er gebeurt en dat de dienst wordt bewaakt, op een basisniveau.

Incidentafhandeling, logging en monitoring zijn aantoonbaar ingericht op basisniveau.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doelen SOV-4 en SOV-7 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G23 (Transparantie in logging en processen) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Logging en processen zijn volledig inzichtelijk voor toezicht en controle.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-OS-05 — Jurisdictionele context beoordeeld

**Dit betekent voor u:** U weet welk recht geldt voor de leverancier en zijn hele keten, en of overheden buiten de EU, sancties of leveringsbeperkingen daar invloed op kunnen hebben.

Voor de leverancier, verwerker, relevante onderaannemers, supportketen en contractuele leveringsketen is vastgesteld welk recht van toepassing is, welke jurisdicties feitelijk kunnen doorwerken en of sprake is van materiële blootstelling aan niet-EU/EER-bevoegdheden, sanctieregimes of leveringsbeperkingen.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-2 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G11 (EU/EER-jurisdictie of gelijkwaardig beschermingsniveau) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Data en dienstverlening vallen onder Europese wetgeving of gelijkwaardige bescherming.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst.

#### SVB-A-OS-06 — Eigendom en zeggenschap leverancier inzichtelijk

**Dit betekent voor u:** U weet wie de leverancier bezit en bestuurt, van welke onderaannemers hij afhangt en wat een overname betekent, en u weegt dat mee in uw keuze.

Eigendom, zeggenschap, moedermaatschappij, kritieke onderaannemers, supportmodel en relevante change-of-control-risico's zijn op basisniveau inzichtelijk en worden betrokken bij de plaatsings- en risicoafweging.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doelen SOV-1 en SOV-5 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G12 (Transparantie eigendomsstructuur en zeggenschap) — volledig  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Leverancier geeft inzicht in eigendom en governance zodat juridische afhankelijkheden inzichtelijk zijn.

- Sluit aan op: GIBIT 2025, Artikelen · artikel 26.1 (Overname van onderneming) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Leverancier staat ervoor in dat, wanneer zijn onderneming wordt overgenomen door een derde, hij aan alle contractuele eisen zal blijven voldoen, dat de continuïteit geborgd blijft en dat de overname niet in strijd is met de bepalingen van art. 2.163f Aanbestedingswet.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst.

#### SVB-A-OS-09 — Incidentbehandeling schriftelijk vastgelegd

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: u heeft een schriftelijke werkwijze voor incidenten: opmerken, registreren, opvolgen, vastleggen wat nodig is en de lessen opschrijven.

Incidentenbehandeling is schriftelijk ingericht, inclusief detectie, registratie, opvolging, proportionele logging en vastlegging van leerpunten.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · Incidentenbehandeling (Cbw art. 21 lid 3b; Cbb art. 8) · wettelijke ondergrens · geldt vanaf SEAL-2
- Sluit aan op: GIBIT 2025, Artikelen · artikel 32.6 (Informatiebeveiliging) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Leverancier zal rapporteren over incidenten in verband met informatiebeveiliging.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-02 — SOC 2 Type II of gelijkwaardig, plus CSA CCM-implementatie

**Dit betekent voor u:** De leverancier laat u met een onafhankelijk controlerapport zien dat zijn beveiliging werkt, en hoe hij de erkende maatregelen voor cloudbeveiliging heeft ingevoerd.

De leverancier beschikt gedurende de contractperiode over een SOC 2 type 2-rapport of een door NBIV als gelijkwaardig beoordeelde verklaring voor de relevante scope, en maakt aantoonbaar hoe de meest recente CSA Cloud Controls Matrix (CSA CCM) is geïmplementeerd, inclusief opzet, bestaan en werking, afwijkingen en wijzigingen die voorafgaande beoordeling vereisen.

- Soort eis: referentie
- Bron: ABRO · 5.2.2 / 5.2.3 / 5.2.4 / 5.2.5 · geldt vanaf SEAL-3
- Sluit aan op: GIBIT 2025, Artikelen · artikel 38.1 (Periodieke derdenverklaring) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Leverancier zal bij generieke Dienstverlening op Afstand die door Leverancier aan meerdere klanten wordt aangeboden beschikken over een jaarlijks hernieuwde derdenverklaring (TPM) of geldige (ISO) certificering of beschrijving van een vergelijkbaar kwaliteitssysteem van een register EDP-auditor of andere ter zake onafhankelijke geaccrediteerde deskundige ter zake van de kwaliteit van de informatiebeveiligingsprocessen bij Leverancier.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de dienst in de cloud draait. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-OS-03 — Privileged access via PAM, herleidbaar naar individuen

**Dit betekent voor u:** Beheerrechten zijn beperkt via een beheersysteem (PAM), worden regelmatig herbekeken en gelogd, en elke beheerhandeling is terug te voeren op een persoon. Uw service- en noodaccounts zijn vastgelegd en afgeschermd.

Privileged access wordt beperkt via PAM, periodiek herbeoordeeld en gelogd; activiteiten vanaf beheerdersaccounts zijn herleidbaar naar individuen. Serviceaccounts zijn geregistreerd, periodiek beoordeeld en aan voorwaarden gebonden; break-glass-toegang is procedureel en aantoonbaar afgeschermd.

- Soort eis: referentie
- Bron: ABRO · 4.3.9 / 4.3.16 / 4.3.18 / 4.3.20 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-04 — Verzwaarde monitoring en logging met herleidbare detectie

**Dit betekent voor u:** Bewaking en logging zijn zwaarder ingericht: u kunt nagaan wie wat deed in het systeem, en er zijn maatregelen om aanvallen te ontdekken en alarm te slaan.

Monitoring en logging zijn verzwaard ingericht; systeem- en gebruikersactiviteiten zijn herleidbaar en relevante detectie- en alarmeringsmaatregelen zijn aanwezig.

- Soort eis: referentie
- Bron: ABRO · 5.3.3 + H4 logging-eisen · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-05 — Ketentransparantie toeleveranciers verplicht

**Dit betekent voor u:** Vóór en tijdens het contract laat de leverancier zien welke toeleveranciers hij gebruikt. Uw beveiligingseisen gelden ook voor hen, en die keten neemt u mee in uw risicoanalyse.

Voorafgaand aan en tijdens de looptijd is ketentransparantie over toeleveranciers verplicht; beveiligingseisen werken door in de supply chain en de beveiliging van toeleveringsketens is expliciet onderdeel van de risicoanalyse.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.21.02 t/m 5.21.05 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-OS-08 — Extra governance op changes, incidenten en noodwijzigingen

**Dit betekent voor u:** Voor wijzigingen, incidenten, noodwijzigingen en de afhankelijkheden in het dagelijkse beheer heeft u extra afspraken over wie beslist en wie controleert.

Extra governance op changes, incidenten, noodwijzigingen en beheersing van operationele afhankelijkheden is ingericht.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-4 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-09 — Service delivery chain aantoonbaar inzichtelijk

**Dit betekent voor u:** U ziet aantoonbaar wie de dienst levert, met onderaannemers, support en beheer: waar, onder welk recht, met welke toegang, wat u mag controleren en wat zij melden.

Voor kritieke leveranciers, onderaannemers, supportpartijen, softwareleveranciers en beheerketenpartijen is de service delivery chain aantoonbaar inzichtelijk, inclusief locatie, jurisdictie, toegangspaden, afhankelijkheden, auditrechten en meldplichten bij materiële wijzigingen.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-5 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-OS-10 — Wijzigingen eigendom, zeggenschap en control plane gemeld

**Dit betekent voor u:** Verandert er iets in eigendom, zeggenschap, financiering, onderaannemers, support, besturing, sancties of toepasselijk recht, dan hoort u dat vooraf of meteen, en beoordeelt u de gevolgen.

Wijzigingen in eigendom, zeggenschap, financiering, onderaanneming, supportmodel, control plane, sanctiepositie of toepasselijk recht worden vooraf of onverwijld gemeld en beoordeeld op soevereiniteitsimpact.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doelen SOV-1, SOV-2 en SOV-5 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-OS-11 — Security operations onder voldoende organisatie/EU-regie

**Dit betekent voor u:** Beveiligingsbeheer, zoals logging, bewaking, kwetsbaarheden, updates en incidentonderzoek, staat aantoonbaar onder voldoende regie van u of de EU, en u kunt bij logs en bewijs.

Security operations, logging, monitoring, kwetsbaarhedenbeheer, patching, incidentonderzoek en compliancebewijs zijn aantoonbaar ingericht onder voldoende organisatie- of EU-regie, inclusief toegang tot relevante logdata, detecties, auditsporen, kwetsbaarheidsinformatie en verantwoordingsinformatie.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-7 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-12 — Volledige service delivery chain vanuit Europees grondgebied

**Dit betekent voor u:** De hele dienst die u afneemt, met datacenters, besturing en personeel met beheerrechten, zit in Europa en wordt vanuit Europa beheerd.

De volledige service delivery chain, inclusief datacenters, operational control plane en privileged personnel, is gelokaliseerd en wordt beheerd vanuit Europees grondgebied.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §2 III · geldt vanaf SEAL-3
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE P03 (Control-plane binnen EU; alleen PaaS/IaaS) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Control-plane valt onder EU-jurisdictie.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier. · Deze eis geldt als uw bestuur extra autonomie heeft gevraagd. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-OS-16 — Forensische ondersteuning contractueel geregeld

**Dit betekent voor u:** In het contract staat welke loggegevens, hulp en onderzoeksmogelijkheden u krijgt bij een incident of een forensisch onderzoek.

Bij incidenten, security-events en forensisch onderzoek is contractueel en operationeel geborgd welke loggegevens, ondersteuning en onderzoeksmogelijkheden beschikbaar zijn voor de opdrachtgever.

- Soort eis: organisatiespecifiek
- Bron: Organisatie-specifieke aanscherping · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als de leverancier de dienst voor u beheert. Het antwoord is ja, dus hij geldt hier. · Deze eis geldt als uw bestuur extra autonomie heeft gevraagd. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-OS-18 — Beveiligingseisen toegepast bij verwerving en onderhoud

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: de beveiligingseisen uit uw risicoanalyse gelden bij aanschaf, ontwikkeling, wijziging en onderhoud van uw systemen, ook bij kwetsbaarheden.

Beveiligingseisen uit de risicoanalyse worden toegepast bij verwerving, ontwikkeling, wijziging en onderhoud van netwerk- en informatiesystemen, inclusief omgang met kwetsbaarheden.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · secure acquisition, development en maintenance (Cbw art. 21 lid 3e; Cbb art. 11) · wettelijke ondergrens/versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-OS-22 — Ketenafspraken over escalatie en herstelondersteuning

**Dit betekent voor u:** Met de leverancier en ketenpartners ligt vast hoe u elkaar bij een verstoring informeert, wie bereikbaar is en hoe u samen herstelt.

Met leveranciers en relevante ketenpartijen zijn afspraken vastgelegd over escalatie, informatievoorziening, meldroutes, beschikbaarheid van sleutelrollen, ondersteuning bij verstoring en samenwerking bij herstel.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · ketenafhankelijkheid · geldt vanaf SEAL-3
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G28 (Verplichte informatievoorziening bij verstoringen) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Gemeente wordt tijdig geïnformeerd bij incidenten en verstoringen.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als het proces kritiek is, of als de dienst gekoppeld is aan landelijke voorzieningen of ketenpartners. De antwoorden zijn ja en nee, dus hij geldt hier.

#### SVB-C-OS-01 — Public cloud Profiel C: aantoonbaar of alternatieve plaatsing

**Dit betekent voor u:** Public cloud past alleen als u aantoonbaar genoeg scheiding, regie, toegangsbeheer, logging, sleutelregie, exit en continuïteit krijgt. Anders kiest u een andere plek, zoals aparte hosting.

Voor Profiel C-componenten wordt public cloud alleen passend geacht wanneer de vereiste mate van scheiding, operationele regie, toegangsbeheersing, logging, sleutelregie, exit-vermogen, continuïteit en beperking van externe afhankelijkheden aantoonbaar kan worden gerealiseerd. Waar dat niet aantoonbaar kan worden gemaakt, is alternatieve plaatsing nodig: gescheiden hosting, colocatie, managed private cloud, soevereine cloudvariant of hybride patroon.

- Soort eis: referentie
- Bron: ABRO · 5.1.1 · referentiepunt / mogelijke contractuele ondergrens · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-02 — Beheer op afstand maximaal beperkt en volledig herleidbaar

**Dit betekent voor u:** Beheer en onderhoud op afstand door de leverancier of zijn toeleveranciers zijn zo veel mogelijk beperkt, alleen volgens een vaste procedure toegestaan, en u kunt alles terugzien.

Beheer op afstand, onderhoud en toegang door leveranciers of toeleveranciers zijn maximaal beperkt, alleen procedureel toegestaan en volledig herleidbaar.

- Soort eis: referentie
- Bron: ABRO · samenstel van eisen · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-03 — Leveranciers en afhankelijkheden volledig zichtbaar per te beschermen belang

**Dit betekent voor u:** U ziet alle leveranciers, onderaannemers en afhankelijkheden, en per partij waar die bij kan en welke eisen u contractueel aan haar heeft doorgegeven.

Leveranciers, onderaannemers en operationele afhankelijkheden zijn volledig zichtbaar; per betrokken partij is inzichtelijk tot welke te beschermen belangen toegang bestaat en welke eisen contractueel zijn doorgelegd.

- Soort eis: referentie
- Bron: ABRO · samenstel van eisen · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-04 — Eigendom en zeggenschap meldplichtig bij wijzigingen

**Dit betekent voor u:** De leverancier meldt eigendom, zeggenschap, bestuur en geplande wijzigingen daarin, en u beoordeelt ze. Samenwerking met buitenlandse bedrijven of overheden moet hij ook melden.

Eigendom, zeggenschap, bestuursstructuur en voorgenomen wijzigingen daarin worden expliciet gemeld en beoordeeld; samenwerking met buitenlandse bedrijven of overheden is meldplichtig.

- Soort eis: referentie
- Bron: ABRO · samenstel van eisen · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-05 — Speciale bevoegdheden kwartaalbeoordeling, externe toegang strikt tijdelijk

**Dit betekent voor u:** Speciale bevoegdheden bekijkt u minstens elk kwartaal opnieuw. Externe leveranciers krijgen alleen toegang tot uw netwerk na een risicoafweging, tijdelijk en onder voorwaarden.

Speciale bevoegdheden worden minimaal ieder kwartaal beoordeeld; externe leveranciers krijgen alleen strikt risicogestuurd, tijdelijk en voorwaardelijk netwerktoegang.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.02.01 / 8.05.01 · selectieve verzwaring · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-06 — Wettelijke CSIRT-meldingen en CVD-procedure ingericht

**Dit betekent voor u:** Uw werkwijze voor incidenten regelt ook de wettelijke meldingen aan het incidententeam (CSIRT), en u heeft een procedure voor kwetsbaarheden die anderen bij u melden (CVD).

Voor kritieke voorzieningen omvat de incidentprocedure expliciet wettelijke CSIRT-meldingen, verwerking van meldingen in risicobehandeling en een ingerichte CVD-procedure (Coordinated Vulnerability Disclosure).

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.24.07 / 5.24.08 · selectieve verzwaring · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-07 — Bestuurlijke besluitplicht bij change of control kritieke categorie

**Dit betekent voor u:** Bij een overname, fusie, verkoop of grote wijziging in eigendom, zeggenschap of afhankelijkheden besluit uw bestuur: volstaan extra maatregelen, of is verhuizen of vertrekken nodig?

Voor change of control, fusies, verkoop of significante wijzigingen in eigendom, zeggenschap of operationele afhankelijkheden geldt bestuurlijke besluitplicht. Daarbij wordt expliciet beoordeeld of aanvullende maatregelen volstaan of dat herplaatsing of exit nodig is.

- Soort eis: referentie
- Bron: DigiD/change-of-control · aanvullend · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-08 — Kritieke beheer- en supporttaken onder zwaardere organisatie/EU-regie

**Dit betekent voor u:** Kritiek beheer en support staan aantoonbaar onder zwaardere regie van u of de EU, en u toetst regelmatig of dat ook bij een verstoring werkt.

Kritieke beheer- en supporttaken staan aantoonbaar onder zwaardere organisatie- of EU-regie en worden periodiek getoetst op uitvoerbaarheid bij verstoring.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-4 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-09 — Security operations Profiel C onder maximale of gescheiden organisatie/EU-regie

**Dit betekent voor u:** Beveiligingsbeheer van kritieke onderdelen, ook forensisch onderzoek, staat onder maximale of gescheiden regie van u of de EU. U kunt zelf, of via een goedgekeurde partij, bij logs en bewijs.

Voor kritieke Profiel C-componenten staan security operations, logging, monitoring, kwetsbaarhedenbeheer, patching, incidentonderzoek, forensische toegang en compliancebewijs onder maximale of selectief gescheiden organisatie- of EU-regie. De de organisatie beschikt, of kan via een geaccepteerde partij beschikken, over zelfstandige toegang tot relevante logdata, detecties, auditsporen, kwetsbaarheidsinformatie en verantwoordingsinformatie.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-7 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-10 — Jurisdiction & Governance als knock-outcriterium

**Dit betekent voor u:** Harde eis: moederbedrijf in Europa (EU, EER of EFTA), leverancier Europees en niet beslissend in handen van buiten de EU. Anders valt hij voor u af.

Jurisdiction & Governance wordt als knock-outcriterium toegepast: ultimate parent in EU/EEA/EFTA, juridisch gevestigd in Europa en vrij van decisive non-EU control; wie hier niet aan voldoet, valt uit de tender.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §2 I / §5 step 1 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-11 — Vitale dienstverlening alleen onder strikte voorwaarden uitbesteed

**Dit betekent voor u:** Vitale dienstverlening besteedt u alleen onder voorwaarden uit, en de overheid blijft verantwoordelijk voor het resultaat.

Vitale dienstverlening kan alleen onder voorwaarden worden uitbesteed; resultaatverantwoordelijkheid voor vitale diensten blijft binnen de overheid.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 2.1 / 2.2 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-12 — Geschiktheidstest en risicoanalyse bij overname leverancier

**Dit betekent voor u:** Stopt het contract, dan regelt u uitdrukkelijk dat de dienst doorloopt. Wordt uw leverancier overgenomen, dan beoordeelt u opnieuw of hij geschikt is en wat de risico's zijn.

Bij beëindiging wordt continuïteit expliciet geborgd; bij overnames van gecontracteerde leveranciers volgt opnieuw een geschiktheidstest en risicoanalyse.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 6.1 / 6.2 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-13 — Forensische toegang onafhankelijk van leveranciersmedewerking geborgd

**Dit betekent voor u:** Bij kritieke voorzieningen kunt u aantoonbaar incidenten en logbestanden onderzoeken, ook forensisch, zonder alleen af te hangen van de bereidheid of standaardwerkwijze van de leverancier.

Voor kritieke voorzieningen is aantoonbaar geborgd dat incidentonderzoek, forensische analyse en toegang tot relevante logging niet uitsluitend afhankelijk zijn van de bereidheid of standaardprocessen van de leverancier.

- Soort eis: organisatiespecifiek
- Bron: Organisatie-specifieke aanscherping · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-14 — Dreigingsinformatie kroonjuwelen leidt tot versnelde besluitvorming

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: krijgt u gerichte waarschuwingen over uw kroonjuwelen of vertrouwensvoorzieningen, dan beoordeelt en besluit u versneld, en past u maatregelen aantoonbaar aan.

Gerichte attenderingen, beveiligingsadviezen en dreigingsinformatie voor kroonjuwelen en trust anchors leiden tot versnelde beoordeling, expliciete besluitvorming en aantoonbare aanpassing van maatregelen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · gerichte dreigingsinformatie en versnelde opvolging (Cbb art. 17) · wettelijke ondergrens/maximaal · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-15 — Expliciete beoordeling leveranciers met onaanvaardbare risico's

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: voor kritieke onderdelen beoordeelt u of een leverancier onaanvaardbare risico's meebrengt, en werkt u zo nodig naar vervanging, uitsluiting of alternatief.

Voor kritieke componenten wordt expliciet beoordeeld of producten of diensten van specifieke leveranciers onaanvaardbare risico's meebrengen; waar nodig wordt toegewerkt naar vervanging, uitsluiting of een alternatief pad.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · leveranciers met nationale-veiligheidsrisico's (Cbb art. 18) · selectieve verzwaring · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-16 — Langdurige uitvalscenario's uitgewerkt voor kroonjuwelen

**Dit betekent voor u:** Voor uw kroonjuwelen heeft u scenario's uitgewerkt voor langdurige uitval, sabotage, uitval van de keten of leveranciers, verlies van beheer en verstoring van inloggen of toegang tot gegevens.

Voor kroonjuwelen, vertrouwensvoorzieningen en voorzieningen met disproportionele maatschappelijke of continuïteitsimpact zijn scenario's uitgewerkt voor langdurige onbeschikbaarheid, sabotage, ketenuitval, verlies van beheercontrole, verstoring van identity/toegang, datatoegang of uitval van kritieke leveranciers.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · crisisbestendigheid · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-17 — Kritieke afhankelijkheden niet volledig bij één onbeheersbare partij

**Dit betekent voor u:** Kritiek beheer, support, bewaking, logging, inloggen, beheerrechten en herstel liggen zonder uitdrukkelijk besluit van u niet allemaal bij één partij, platform of rechtsgebied waar u geen grip op heeft.

Kritieke operationele afhankelijkheden in beheerketen, support, monitoring, logging, identity, privileged access en herstelprocessen mogen niet zonder expliciet besluit volledig samenvallen bij één onbeheersbare leverancier, jurisdictie, platform of beheerketen.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · ketenafhankelijkheid · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-18 — Crisisbestendige regie- en escalatieafspraken voor geselecteerde voorzieningen

**Dit betekent voor u:** Voor geselecteerde voorzieningen heeft u afspraken die ook in een crisis werken: voorrang bij support, herstelinformatie, escalatie naar het bestuur, noodwijzigingen, overdracht en meldingen.

Voor geselecteerde voorzieningen zijn crisisbestendige regie- en escalatieafspraken ingericht, inclusief prioritaire ondersteuning, toegang tot configuratie- en herstelinformatie, bestuurlijke escalatie, noodwijzigingen, overdracht en melding waar dat juridisch of bestuurlijk vereist is.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · escalatie en melding · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-OS-19 — Periodieke rapportage crisisbestendigheid Profiel C

**Dit betekent voor u:** U rapporteert regelmatig hoe crisisbestendig deze voorzieningen zijn: open afhankelijkheden, testresultaten, overgebleven risico's, uitzonderingen en verbeteringen.

Voor Profiel C-voorzieningen wordt periodiek gerapporteerd over de actuele staat van crisisbestendigheid, openstaande afhankelijkheden, testresultaten, restrisico's, uitzonderingen en verbetermaatregelen.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · aantoonbaarheid · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

### Technologisch (24)

#### SVB-A-TS-01 — Exit-strategie vastgelegd in contract

**Dit betekent voor u:** Voordat u tekent, beoordeelt u of u niet te afhankelijk wordt van de leverancier, en het contract bevat een uitgewerkt plan om over te stappen.

Voorafgaand aan contractering wordt beoordeeld of leveranciersafhankelijkheid beheersbaar is; een expliciet uitgewerkte exit-strategie is vast onderdeel van het contract.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.20.06 · geldt vanaf SEAL-2
- Sluit aan op: GIBIT 2025, Artikelen · artikel 29.1 (Exit-plan) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Op eerste verzoek van een van de Partijen zullen Partijen een Exit-plan opstellen, dan wel een bestaand Exit-plan bijwerken.

- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G09 (Contractueel vastgelegde exit- en migratievoorwaarden) — volledig  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Exit en migratie zijn vooraf contractueel geregeld inclusief ondersteuning door leverancier.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst.

#### SVB-A-TS-02 — Back-up en herstelbeleid ingericht

**Dit betekent voor u:** Van uw gegevens zijn back-ups op een aparte plek, met afspraken over aanvaardbaar verlies en stilstand, en minstens jaarlijks een test van het terugzetten.

Back-upbeleid, expliciete RPO/RTO-afweging, gescheiden back-uplocatie en minimaal jaarlijkse hersteltest zijn verplicht ingericht.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.13.01 t/m 8.13.04 · geldt vanaf SEAL-2
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G34 (Scheiding van back-up- en productieomgeving) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Back-upomgeving is gescheiden van productieomgeving.

- Sluit aan op: GIBIT 2025, Artikelen · artikel 32.5 (Informatiebeveiliging) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Indien Partijen overeenkomen dat Leverancier periodieke back-ups maakt, zal hij deze back-ups zodanig maken dat de Data bij een calamiteit met minimaal dataverlies kunnen worden hersteld.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-A-TS-06 — Gebruik van standaarden en interoperabiliteit geborgd

**Dit betekent voor u:** Bij de keuze hoe u de dienst afneemt, telt mee of hij standaarden volgt en of u hem later naar een ander kunt overzetten.

Gebruik van standaarden en interoperabiliteit wordt in sourcing geborgd; de mate van overdraagbaarheid van diensten wordt expliciet meegenomen in de keuze van de sourcing-leveringsvorm.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 2.2 / 2.6 · geldt vanaf SEAL-2
- Sluit aan op: GIBIT 2025, Artikelen · artikel 8.1 (Interoperabiliteitseisen, normen en standaarden) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>

  > Tot het Overeengekomen gebruik behoort dat de ICT Prestatie voldoet aan de in de Overeenkomst (nader) gespecificeerde Interoperabiliteitseisen, normen en standaarden, zoals de Gemeentelijke ICT-kwaliteitsnormen of internationaal erkende standaarden.

- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G06 (Gebruik van open standaarden) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Systemen maken gebruik van open standaarden zodat migratie en interoperabiliteit mogelijk blijven.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Geldt voor elke aankoop op dit niveau, wat u ook antwoordt over de dienst.

#### SVB-A-TS-09 — Toegangsbeleid en assetbeheer vastgelegd

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: uw beleid regelt wie fysiek en digitaal bij uw systemen kan en hoe belangrijke onderdelen worden beheerd; dat wordt aantoonbaar toegepast.

Logische en fysieke toegang en het beheer van kritieke assets zijn beleidsmatig vastgelegd en aantoonbaar toegepast.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · Toegangsbeleid en assetbeheer (Cbw art. 21 lid 3i; Cbb art. 15 en 16) · wettelijke ondergrens · geldt vanaf SEAL-2
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel A). · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-TS-01 — Opdrachtspecifieke architectuur beschikbaar

**Dit betekent voor u:** Bij grote afhankelijkheid, gevoelige gegevens of grote gevolgen bij uitval heeft u een actuele beschrijving van de opbouw van deze dienst: locaties, onderdelen, beheerketens en onderaannemers.

Voor Profiel B-voorzieningen met verhoogde afhankelijkheid, gegevensgevoeligheid of continuïteitsimpact is een actuele opdrachtspecifieke architectuur beschikbaar. Deze bevat ten minste de relevante locaties van verwerking, opslag, transport, beheeractiviteiten, gebruikte infrastructuur- en systeemcomponenten, toegewezen IT-functies, beheerketens en materiële subverwerkers.

- Soort eis: referentie
- Bron: ABRO · 5.3.1 · referentiepunt / versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-TS-02 — Leverancier ondersteunt exit- en retransitiestrategie

**Dit betekent voor u:** De leverancier helpt u als u wilt vertrekken: met actuele documentatie, overdraagbare gegevens en instellingen, medewerking, testbare afspraken en inzicht in wat vertrek kan hinderen.

Voor Profiel B-voorzieningen ondersteunt de leverancier de exit- en retransitiestrategie van de organisatie met actuele documentatie, overdraagbare configuratie- en datainformatie, redelijke medewerking, testbare overdrachtsafspraken en inzicht in afhankelijkheden die exit kunnen belemmeren.

- Soort eis: referentie
- Bron: ABRO · 5.5.3 · referentiepunt / versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-TS-04 — Hoog-risico kwetsbaarheden versneld gemitigeerd

**Dit betekent voor u:** Ernstige kwetsbaarheden worden met voorrang opgelost. Uw systemen aan internet worden regelmatig en bij elke nieuwe versie getest; een onoplosbaar ernstig probleem betekent: niet live.

Hoog-risico kwetsbaarheden worden versneld gemitigeerd; internetfacing systemen worden periodiek en release-gebonden getest, en bij niet-mitigeerbare high-risk bevindingen mag geen productiegang plaatsvinden.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 8.08.01 t/m 8.08.05 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-TS-07 — Open standaarden en open-source ter beperking lock-in

**Dit betekent voor u:** De dienst is gebouwd op open standaarden en vooral op open-sourcesoftware, zodat u minder vastzit aan één leverancier en later kunt overstappen.

Diensten worden gebouwd op open standaarden en overwegend open-source software om vendor lock-in te beperken, interoperabiliteit te borgen en operationele reversibility mogelijk te maken.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §2 II · geldt vanaf SEAL-3
- Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G06 (Gebruik van open standaarden) — gedeeltelijk  
  <https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>

  > Systemen maken gebruik van open standaarden zodat migratie en interoperabiliteit mogelijk blijven.

- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Deze eis geldt als uw bestuur extra autonomie heeft gevraagd. Het antwoord is ja, dus hij geldt hier.

#### SVB-B-TS-09 — Lock-in actief beperkt via portabiliteit en overdraagbaarheid

**Dit betekent voor u:** U beperkt actief dat u vastzit aan één leverancier: de dienst werkt samen met andere systemen en is over te dragen, en een overstap is beheerst.

Lock-in wordt actief beperkt via interoperabiliteit, overdraagbaarheid, beheersing van huidige en toekomstige retransitierisico's en maatregelen om continuïteit tijdens overdracht te waarborgen.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 3.4 / 4.1 / 4.2 / 4.3 / 5.2 · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort.

#### SVB-B-TS-10 — MFA en beveiligde communicatie op beheer- en supportkanalen

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: waar passend inloggen in meer stappen (MFA), doorlopende controle van wie ingelogd is en beveiligde communicatie op beheer-, support- en crisiskanalen.

Waar passend worden multifactorauthenticatie, continue authenticatie en beveiligde communicatie toegepast op beheer-, support- en crisiscommunicatiekanalen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · MFA en beveiligde communicatie waar passend (Cbw art. 21 lid 3j) · wettelijke ondergrens/versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-B-TS-11 — Herstel- en continuïteitsmaatregelen aantoonbaar verbeterd

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: voor kritieke diensten zijn herstel en doorwerken zo geregeld dat u verstoring, herstel en afhankelijkheid van leveranciers aantoonbaar beter beheerst.

Voor kritieke diensten zijn herstel- en continuïteitsmaatregelen zodanig ingericht dat verstoring, herstel en afhankelijkheid van leveranciers aantoonbaar beter beheersbaar zijn.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · continuïteit en herstel voor kritieke diensten (Cbw art. 21 lid 3c; Cbb art. 9) · wettelijke ondergrens/versterkt · geldt vanaf SEAL-3
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel B). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · De leverancier beheert de dienst, dus dit vraagt u van de leverancier.

#### SVB-C-TS-01 — Aantoonbare leveranciersondersteuning exit, architectuurtransparantie en toetsing

**Dit betekent voor u:** De leverancier helpt aantoonbaar bij exit, controles en het toetsen van wijzigingen. U heeft actuele informatie over opbouw, beheer, locaties en onderaannemers, en wijzigingen worden vooraf beoordeeld.

Voor Profiel C-componenten levert de leverancier aantoonbare ondersteuning voor exit, compliance-onderzoeken, architectuurtransparantie en toetsing van relevante wijzigingen. De de organisatie beschikt over actuele en toetsbare informatie over architectuur, beheerketen, locaties, subverwerkers, kritieke systeemcomponenten, control-plane-afhankelijkheden, logging, sleutelbeheer, continuïteitsvoorzieningen en exit-afhankelijkheden. Wijzigingen worden vooraf beoordeeld op soevereiniteitsimpact en restrisico.

- Soort eis: referentie
- Bron: ABRO · 5.5.3 / 5.3.1 / 5.5.1 · referentiepunt / Profiel C · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-02 — Exit kroonjuwelen verbonden met hersteldoelen en getoetst herstelvermogen

**Dit betekent voor u:** Voor uw kroonjuwelen staat exit niet alleen in het contract: er zijn duidelijke hersteldoelen, back-ups op een aparte plek, en u test regelmatig of herstel lukt.

Voor kroonjuwelen is exit niet alleen contractueel benoemd, maar verbonden met expliciete hersteldoelen, gescheiden back-upopslag en periodiek getoetst herstelvermogen.

- Soort eis: baseline
- Bron: Baseline Informatiebeveiliging Overheid 2 (BIO2) · 5.20.06 / 8.13.02 t/m 8.13.04 · selectieve verzwaring · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-03 — Portabiliteit-by-design; leveranciersafhankelijkheden op expliciet besluit

**Dit betekent voor u:** Het onderdeel is vanaf het ontwerp over te zetten naar een andere aanbieder; afhankelijkheid van één leverancier mag alleen na een uitdrukkelijk besluit van u.

Portabiliteit-by-design is uitgangspunt voor de betreffende component; leveranciersspecifieke afhankelijkheden zijn alleen toegestaan op basis van expliciet besluit.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-6 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-04 — Aantoonbaar alternatief landingpad, second source of gescheiden voorziening

**Dit betekent voor u:** Waar nodig om bij een verstoring te kunnen blijven werken, heeft u aantoonbaar een alternatief klaar: een tweede aanbieder, een terugvaloptie of een aparte voorziening.

Er bestaat een aantoonbaar alternatief landingpad, second source, fallback of gescheiden/hybride voorziening waar dat nodig is om handelingsvermogen bij verstoring te borgen.

- Soort eis: referentie
- Bron: European Cloud Sovereignty Framework (EU) · doel SOV-6 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-05 — Sovereign prison niet geaccepteerd voor kritieke digitale voorzieningen

**Dit betekent voor u:** U accepteert geen 'gouden kooi' (sovereign prison): gegevens in de EU op gesloten, buitenlandse kerntechniek waar u niet van af kunt, is voor kritieke voorzieningen een ongewenst risico.

Voor kritieke digitale voorzieningen wordt een 'sovereign prison' niet geaccepteerd: EU-opslag op gesloten, propriëtaire buitenlandse kerntechnologie zonder reversibility is expliciet een onwenselijk risicopatroon.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §1 / §2 II · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-06 — Minimumniveaus soevereiniteit als technische specificaties in aanbesteding

**Dit betekent voor u:** Bij strategische aanbestedingen zet u minimumniveaus voor technische, operationele en gegevenssoevereiniteit direct in de uitvraag, als technische eis en als beoordelingscriterium.

Voor strategische aanbestedingen worden minimumniveaus voor technische, operationele en data-soevereiniteit rechtstreeks in de uitvraag gezet als technische specificaties en scoringscriteria.

- Soort eis: referentie
- Bron: EuroStack · Buy European Framework §5 step 2 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-07 — Exit-plannen periodiek getest

**Dit betekent voor u:** U test uw vertrekplan (exitplan) regelmatig, en past het aan op wat de test laat zien.

Exit-plannen worden periodiek getest; bevindingen leiden tot een bijgewerkte versie van het exit-plan.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · 6.3 · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-08 — Dubbele dijkbewaking bij overdracht dienstverlening

**Dit betekent voor u:** Bij overdracht van uw dienst blijft de oude partij nog even naast de nieuwe betrokken ('dubbele dijkbewaking'), zodat kennis en kunde niet meteen wegvallen.

Bij overdracht van dienstverlening wordt 'dubbele dijkbewaking' geborgd, zodat kennis en kundigheid niet direct wegvallen na decharge van de latende partij.

- Soort eis: referentie
- Bron: Rijksbrede Handreiking IT-sourcing · fase 6, activiteit 2 / dubbele dijkbewaking · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-09 — Aanvullende organisatie-eisen bij hoge bestuurlijke impactanalyse

**Dit betekent voor u:** Vraagt de bestuurlijke impactanalyse erom, dan kan uw organisatie extra eisen stellen, zoals zwaardere scheiding of een nationaal alternatief. Dat is een bestuurlijke keuze, geen hoger niveau.

Waar de bestuurlijke impactanalyse daartoe aanleiding geeft, kunnen binnen Profiel C aanvullende organisatie-specifieke eisen worden gesteld, zoals zwaardere logische of fysieke scheiding, separate vertrouwensvoorzieningen, een nationaal alternatief pad of aanvullende crisisdoordraai-eisen. Deze aanscherpingen zijn het gevolg van expliciete bestuurlijke keuzes en vormen geen 'SEAL-5', maar extra SVB-eisen binnen het maximale profiel.

- Soort eis: organisatiespecifiek
- Bron: Organisatie-specifieke aanscherping · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-10 — Noodvoorzieningen en crisiscommunicatie voor trust anchors ingericht

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: voor vertrouwensvoorzieningen en kroonjuwelen heeft u noodvoorzieningen, crisiscommunicatie en herstel geregeld, voor als het gewone beheer of de leverancier uitvalt.

Voor trust anchors en kroonjuwelen zijn noodvoorzieningen, crisiscommunicatie en herstelvoorzieningen expliciet ingericht voor doordraai bij verstoring van primaire beheer- of leverancierskanalen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · continuïteit, noodvoorzieningen en crisiscommunicatie (Cbw art. 21 lid 3c en j; Cbb art. 9) · wettelijke ondergrens/maximaal · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-11 — Kritieke beheerrollen en privileged access gescheiden en zwaarder gemonitord

**Dit betekent voor u:** Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: u wijst kritieke beheerrollen, beheerrechten en noodtoegang aan, scheidt en bewaakt ze strenger; kan scheiden niet, dan onderbouwt en compenseert u.

Kritieke beheerrollen, privileged access en noodtoegang zijn expliciet aangewezen, zoveel mogelijk gescheiden en zwaarder gemonitord; waar volledige scheiding niet mogelijk is, wordt dit onderbouwd en voorzien van compenserende maatregelen.

- Soort eis: wettelijk (wettelijke eis, valt niet weg door scope)
- Bron: Cyberbeveiligingswet (Cbw/Cbb) · scheiding van kritieke rollen en toegangen (Cbw art. 21 lid 3i en j; Cbb art. 6, 14 en 15) · wettelijke ondergrens/maximaal · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Wettelijke eis: hij valt nooit weg door uw antwoorden over de dienst. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-12 — Aantoonbaar uitvoerbaar uitwijk- en doorstartpad voor kritieke componenten

**Dit betekent voor u:** Een vertrekplan op papier is niet genoeg: valt de gewone keten uit, dan kunt u aantoonbaar uitwijken of doorstarten, om de dienst te herstellen of over te brengen.

Voor kritieke componenten volstaat een papieren exitplan niet; er is een aantoonbaar uitvoerbaar uitwijk-, doorstart- of alternatief handelingspad waarmee de de organisatie de dienstverlening kan herstellen, tijdelijk gecontroleerd kan voortzetten of naar een alternatief kan overbrengen wanneer de reguliere keten niet beschikbaar is.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · herstel/uitwijk/doorstart · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

#### SVB-C-TS-13 — Hersteldata kroonjuwelen niet volledig afhankelijk van één leverancier

**Dit betekent voor u:** Herstelgegevens, instellingen, documentatie, sleutels en beheerinformatie van uw kroonjuwelen zijn zo geregeld dat herstel niet helemaal afhangt van één leverancier of beheerketen.

Voor kroonjuwelen en vertrouwensvoorzieningen zijn hersteldata, configuratie, documentatie, exportmogelijkheden, sleutelmaterialen en beheerinformatie zodanig geborgd dat herstel of doorstart niet volledig afhankelijk is van de beschikbaarheid of medewerking van één kritieke leverancier of beheerketen.

- Soort eis: anticiperend
- Bron: Wet weerbaarheid kritieke entiteiten (Wwke/CER) · herstel/uitwijk/doorstart · geldt vanaf SEAL-4
- Spoor: Hoort bij niveau SEAL-4 (SVB-profiel C). · Nog niet nagelopen of deze eis bij uw antwoorden over de dienst past; hij staat erin omdat hij bij SEAL-4 hoort. · Nog niet vastgelegd wie dit regelt; voorlopig vraagt u het van de leverancier.

## Weggelaten, en waarom

Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Dat heeft twee verschillende redenen, dus ze staan hieronder apart.

### Door het niveau (0)

Geen. Op SEAL-4 valt geen enkele eis af op het niveau.

### Door uw aankoop (0)

Geen. Er is geen eis die wegvalt door wat u koopt.

## Controleren

Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.

Geen.

## Wat u zelf regelt

De leverancier draait of beheert de dienst, maar deze eisen gaan over uw eigen organisatie: uw risicoanalyse, uw processen, uw afspraken. Een leverancier kan ze niet voor u waarmaken, dus ze horen op uw eigen lijst en niet in het bestek.

- **SVB-A-DS-04 — Inzicht in verwerkte gegevenscategorieën**  
  Dit betekent voor u: U weet welke soorten gegevens de dienst verwerkt, ook de gegevens over gebruik en beheer die iets gevoeligs kunnen verraden.  
  Dit is iets wat u als organisatie zelf inricht.  
  SOV-doel: SOV-3 (uit het SVB-label, volgens het EU Cloud Sovereignty Framework)
- **SVB-A-DS-07 — BIA en PIA als onderdeel risicoanalyse**  
  Dit betekent voor u: Voordat u inkoopt, onderzoekt u de gevolgen voor uw werk (BIA) en voor de privacy (PIA), en laat u een scan van de informatiebeveiliging maken.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-A-DS-08 — Monitoring opslag overheidsdata door externe leveranciers**  
  Dit betekent voor u: U houdt in de gaten hoe externe leveranciers overheidsgegevens opslaan en verwerken, en u bekijkt dat regelmatig opnieuw.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-A-DS-09 — Risicoanalyse, classificatie en cryptografie vastgesteld**  
  Dit betekent voor u: Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: uit een schriftelijke risicoanalyse volgt welke beveiliging, indeling naar gevoeligheid en versleuteling uw gegevens nodig hebben, en dat wordt aantoonbaar toegepast.  
  Dit is een wettelijke eis die over uw eigen organisatie gaat; u kunt hem niet bij de leverancier neerleggen.
- **SVB-A-OS-07 — Sourcing-leveringsvorm sluit aan op regieorganisatie**  
  Dit betekent voor u: De manier waarop u de dienst afneemt past bij hoe u de regie organiseert, en u houdt rekening met de gevolgen voor de hele overheidsketen.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-A-OS-08 — Financiële status leveranciers periodiek gecontroleerd**  
  Dit betekent voor u: U controleert regelmatig of uw leveranciers financieel gezond zijn en hoe onafhankelijk u van hen blijft.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-A-OS-10 — Dreigingsinformatie beoordeeld en gedocumenteerd**  
  Dit betekent voor u: Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: waarschuwingen en beveiligingsadviezen worden beoordeeld, en wat u daarmee doet en welke maatregelen u aanpast, wordt opgeschreven.  
  Dit is een wettelijke eis die over uw eigen organisatie gaat; u kunt hem niet bij de leverancier neerleggen.
- **SVB-A-TS-03 — Kritieke koppelingen en platformafhankelijkheden in kaart**  
  Dit betekent voor u: U heeft een overzicht van de belangrijke koppelingen, van de platforms waar de dienst van afhangt en van de kennis die nodig is om hem te gebruiken.  
  Dit is iets wat u als organisatie zelf inricht.  
  Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G03 (Inzicht in ketenafhankelijkheden) — gedeeltelijk (<https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>)  
  Citaat: “Leverancier verschaft volledig inzicht in onderliggende infrastructuur, subverwerkers en afhankelijkheden.”  
  SOV-doel: SOV-6 (uit het SVB-label, volgens het EU Cloud Sovereignty Framework)
- **SVB-A-TS-04 — Minimaal exitplan aanwezig**  
  Dit betekent voor u: Er ligt een plan, al is het eenvoudig, voor hoe u de dienst afbouwt als het contract volgens plan afloopt.  
  Dit is iets wat u als organisatie zelf inricht.  
  Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G09 (Contractueel vastgelegde exit- en migratievoorwaarden) — volledig (<https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>)  
  Citaat: “Exit en migratie zijn vooraf contractueel geregeld inclusief ondersteuning door leverancier.”  
  Sluit aan op: GIBIT 2025, Artikelen · artikel 29.1 (Exit-plan) — volledig (<https://vng.nl/sites/default/files/2026-03/gibit-2025-artikelen.pdf>)  
  Citaat: “Op eerste verzoek van een van de Partijen zullen Partijen een Exit-plan opstellen, dan wel een bestaand Exit-plan bijwerken.”  
  SOV-doel: SOV-6 (uit het SVB-label, volgens het EU Cloud Sovereignty Framework)
- **SVB-A-TS-05 — Leveranciersspecifieke afhankelijkheden zichtbaar gemaakt**  
  Dit betekent voor u: Bij ontwerp en keuze maakt u zichtbaar waar u onnodig vastzit aan één leverancier, ook als dat op dit niveau nog niet wordt beperkt.  
  Dit is iets wat u als organisatie zelf inricht.  
  Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G10 (Vendor-agnostische architectuur) — gedeeltelijk (<https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>)  
  Citaat: “Oplossing is ontworpen zonder afhankelijkheid van specifieke leverancierscomponenten.”  
  SOV-doel: SOV-6 (uit het SVB-label, volgens het EU Cloud Sovereignty Framework)
- **SVB-A-TS-07 — Formeel exit-plan en uitwijkmogelijkheden bij uitbesteding**  
  Dit betekent voor u: U besteedt pas uit als er een formeel vertrekplan, een uitwijkmogelijkheid en een risicoanalyse liggen, en de dienst blijft beschikbaar tijdens de invoering.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-A-TS-08 — Bedrijfscontinuïteitsbeleid en herstelafspraken vastgesteld**  
  Dit betekent voor u: Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: u heeft een vastgesteld, opgeschreven beleid voor doorwerken bij uitval, met afspraken over back-up en herstel, en volgt het aantoonbaar.  
  Dit is een wettelijke eis die over uw eigen organisatie gaat; u kunt hem niet bij de leverancier neerleggen.
- **SVB-B-OS-01 — Risicoanalyse inclusief statelijke dreigingen**  
  Dit betekent voor u: U maakt een risicoanalyse van het gebruik van de clouddienst, ook voor dreigingen vanuit andere staten, en baseert daarop uw maatregelen en beveiligingsplan.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-06 — Jaarlijkse leveranciersbeoordeling op IB-eisen**  
  Dit betekent voor u: De eigenaar van het proces beoordeelt elk jaar of uw leveranciers aan de beveiligingseisen voldoen, laat risico's verkleinen en houdt een actueel overzicht van leveranciers en contracten bij.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-07 — Netwerktoegang externe leveranciers risicogestuurd en tijdelijk**  
  Dit betekent voor u: Een externe leverancier krijgt alleen toegang tot uw netwerk na een afweging van de risico's, onder duidelijke voorwaarden en voor een beperkte tijd. U legt die rechten vast.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-13 — Operationele soevereiniteitseisen in inkoopcriteria**  
  Dit betekent voor u: Bij strategische inkoop neemt u eisen op over hoeveel grip u houdt op het dagelijkse beheer, zodat die meetellen bij de keuze van de leverancier.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-14 — Leveranciersconcentratie en financiële gezondheid bewaakt**  
  Dit betekent voor u: U houdt in de gaten of u te veel van één leverancier afhangt en of leveranciers financieel gezond zijn, en u beoordeelt opnieuw bij grote of onverwachte veranderingen.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-15 — Dreigingsanalyse statelijke actoren expliciet betrokken**  
  Dit betekent voor u: Uw risicoanalyse houdt uitdrukkelijk rekening met aanvallen door andere staten en andere geavanceerde dreigingen, voor zover die bij deze dienst passen.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-17 — Toeleveranciersbeveiliging aantoonbaar beoordeeld**  
  Dit betekent voor u: Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: u heeft aantoonbaar beoordeeld hoe afhankelijkheid, toegang, kwetsbaarheden en contractafspraken van uw directe leveranciers uw beveiliging raken.  
  Dit is een wettelijke eis die over uw eigen organisatie gaat; u kunt hem niet bij de leverancier neerleggen.
- **SVB-B-OS-19 — Doeltreffendheid maatregelen periodiek geëvalueerd**  
  Dit betekent voor u: Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt: u bekijkt regelmatig of uw beveiligingsmaatregelen werken, en past ze aan waar risico's, incidenten of ervaring daarom vragen.  
  Dit is een wettelijke eis die over uw eigen organisatie gaat; u kunt hem niet bij de leverancier neerleggen.
- **SVB-B-OS-20 — Ernstige verstoringen geïdentificeerd voor continuïteitskritieke voorzieningen**  
  Dit betekent voor u: U gaat na welke ernstige verstoringen de dienst echt kunnen raken, bijvoorbeeld in de leveranciersketen, de verbindingen, de toegang of het herstel.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-OS-21 — Verstoringsscenario's vertaald naar herstel- en escalatieprocedures**  
  Dit betekent voor u: Voor kritieke of gevoelige diensten heeft u uitvoerbare plannen voor herstel, escalatie en communicatie, en u oefent die, bijvoorbeeld in een oefening aan tafel.  
  Dit is iets wat u als organisatie zelf inricht.  
  Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G27 (Periodieke tests van herstel- en uitwijkscenario’s) — gedeeltelijk (<https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>)  
  Citaat: “Herstel- en uitwijkprocedures worden periodiek getest en gevalideerd.”
- **SVB-B-TS-03 — CSP-beleid voor clouddienstenselectie en -beëindiging**  
  Dit betekent voor u: U heeft beleid voor het kiezen, beoordelen, beheren en beëindigen van clouddiensten, en herziet dat minstens eens per drie jaar en bij grote leverancierswijzigingen.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-TS-05 — Aanvullende governance bij change of control**  
  Dit betekent voor u: In contract en afspraken overweegt u extra maatregelen voor als de leverancier van eigenaar of zeggenschap wisselt, en wat dat betekent voor vertrouwelijkheid, veiligheid en privacy (AVG).  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-TS-06 — Concreet alternatief landingpad voor kritieke onderdelen**  
  Dit betekent voor u: Voor de belangrijkste onderdelen heeft u een concreet alternatief klaar: een andere plek, of een uitgewerkte route om daarheen te verhuizen.  
  Dit is iets wat u als organisatie zelf inricht.  
  Sluit aan op: VNG, Handreiking Eisen aan gemeentelijke Cloudvoorzieningen · PvE G20 (Verplicht migratieplan) — gedeeltelijk (<https://vng.nl/sites/default/files/2026-07/handreiking-cloud-voor-gemeenten.pdf>)  
  Citaat: “Er is een toetsbaar en uitvoerbaar migratieplan beschikbaar.”  
  SOV-doel: SOV-6 (uit het SVB-label, volgens het EU Cloud Sovereignty Framework)
- **SVB-B-TS-08 — Modulaire sourcing en multi-leverancier-aanpak**  
  Dit betekent voor u: U koopt waar het kan in losse delen in, bij meerdere leveranciers en technieken, zodat u minder afhankelijk bent en per deel (kavel) kunt wisselen zonder grote gevolgen.  
  Dit is iets wat u als organisatie zelf inricht.
- **SVB-B-TS-12 — Herstel- en doorstartcomponenten benoemd voor continuïteitskritieke voorzieningen**  
  Dit betekent voor u: U weet welke onderdelen, gegevens, instellingen en documentatie nodig zijn om de dienst na een verstoring op tijd te herstellen of elders te laten draaien.  
  Dit is iets wat u als organisatie zelf inricht.

## Begrippen

De woorden die in dit document voorkomen, in gewone taal. Achter elke uitleg staat waar hij vandaan komt.

- **SEAL-niveau**  
  SEAL staat voor Sovereignty Effectiveness Assurance Level, een schaal van het Europese Cloud Sovereignty Framework. Hij loopt van SEAL-0 (dienst, technologie of beheer volledig in handen van niet-EU-partijen) via SEAL-1 (EU-recht geldt formeel, maar is in de praktijk maar beperkt af te dwingen), SEAL-2 (EU-recht geldt en is afdwingbaar, maar er blijven wezenlijke niet-EU-afhankelijkheden) en SEAL-3 (betekenisvolle EU-invloed, met hooguit marginale niet-EU-zeggenschap) naar SEAL-4 (technologie en operatie volledig onder EU-controle, alleen EU-recht). Hoe hoger het niveau, hoe meer u van een leverancier vraagt en hoe kleiner de groep aanbieders die eraan kan voldoen.  
  Bron: EU Cloud Sovereignty Framework, versie 1.2.1 (oktober 2025)
- **Profiel A, B en C**  
  De SVB verdeelt voorzieningen in drie profielen. Profiel A (basis) betekent dat reguliere borging toereikend is. Profiel B (versterkt) betekent dat er meer nodig is vanwege hogere gegevensgevoeligheid, continuïteitsimpact, burgerimpact, afhankelijkheid of benodigde aantoonbaarheid. Profiel C (maximaal of selectief gescheiden) is bedoeld voor een kleine groep voorzieningen met zeer hoge kritikaliteit, een vertrouwensfunctie of groot afhankelijkheidsrisico. Het profiel bepaalt het minimaal vereiste borgingsniveau; het is nadrukkelijk geen scoremodel.  
  Bron: resources/svb/Handreiking_Soevereiniteitsprofielen.pdf (hoofdstuk 1, de drie opsommingstekens over Profiel A, B en C)
- **Waarom een A-eis ook op SEAL-3 meetelt**  
  De profielen stapelen: profiel B bevat de relevante A-maatregelen, profiel C die van A en B. De SVB koppelt de profielen indicatief aan SEAL: A ongeveer SEAL-2, B ongeveer SEAL-3, C selectief richting SEAL-4. Een eis met profiel A verdwijnt dus niet zodra u hoger gaat zitten; hij blijft als basis gelden, en er komen B-eisen bovenop. Daarom staan er in een SEAL-3-bestek zowel A- als B-eisen.  
  Bron: resources/svb/README.md (kop 'How it fits together', de regel over indicatieve koppeling en stapelen)
- **Soort eis: wettelijk**  
  De eis komt uit een wettelijke lijn en vormt de juridische ondergrens: een niveau waar profiel A, B of C niet onder mag zakken. Zo'n eis valt daarom niet weg doordat uw aankoop kleiner of eenvoudiger is.  
  Bron: resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf (par. 2.1, 'Wettelijke lijn', en de tabel 'Functie van bronnen')
- **Soort eis: baseline**  
  De eis komt uit een normatieve baseline: een bron die een breed toepasbare basisset van maatregelen concreet maakt, zoals BIO2. Die blijft ook in hogere profielen als basis gelden.  
  Bron: resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf (par. 2.1, 'Normatieve baseline', en de tabel 'Functie van bronnen')
- **Soort eis: referentie**  
  De eis komt uit een referentie- en ordeningskader, zoals het EU Cloud Sovereignty Framework. Zo'n kader helpt vooral om te duiden hoeveel borging, toetsing en verantwoording nodig is; het wordt niet als volledige maatregelenset overgenomen.  
  Bron: resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf (par. 2.1, 'Referentie- en ordeningskader', en par. 2.3)
- **Soort eis: anticiperend**  
  De eis loopt vooruit op regelgeving die nog niet (volledig) van toepassing is, of die pas geldt na aanwijzing. De SVB neemt zulke eisen op om vroeg inzicht te geven in wat eraan komt, niet als vaststaande verplichting. In de handreiking staan ze cursief.  
  Bron: resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf (par. 2.1, toepassingsduiding Cbw/Cbb en Wwke/CER (de noot over cursief = anticiperend))
- **Soort eis: organisatiespecifiek**  
  Een eigen aanvullende normlaag: een eis die de organisatie zelf nodig vindt bovenop de externe bronnen. Alleen gebruiken waar u die extra eisen bewust wilt stellen.  
  Bron: resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf (par. 2.1, 'Organisatiespecifieke aanscherping')
- **B en I: beschikbaarheid en integriteit**  
  In de classificatietoets worden beschikbaarheid (B) en integriteit (I) per vraag gescoord op een schaal van 1 tot 5. De eindscore is de hoogste score van alle vragen; er wordt nooit opgeteld of gemiddeld. 'Weet ik niet' betekent: uitzoeken, niet gokken. Het SEAL-niveau volgt niet automatisch uit deze scores.  
  Bron: data/toets.yaml (de kop van het bestand, 'Key rules from the questionnaire')
- **V: vertrouwelijkheid**  
  Vertrouwelijkheid heeft geen cijfers maar drie standen: Openbaar, Vertrouwelijk en Geheim. Beslisregels in de toets bepalen welke stand geldt. B, I en V blijven losse classificaties; een hoge V maakt B of I niet hoger.  
  Bron: data/toets.yaml (de kop van het bestand, 'Key rules from the questionnaire')
- **Bestek**  
  De eisen die meegaan in de aanbesteding: wat u van de leverancier vraagt. In dit document staan ze onder 'Eisen die van toepassing zijn'.  
  Bron: submissions/JSHICT/regels/ (eigen woord van dit team; geen definitie in de externe bronnen gevonden)
- **Actielijst**  
  Eisen die over uw eigen organisatie gaan en die een leverancier niet voor u kan waarmaken, zoals uw eigen risicoanalyse of uw eigen incidentproces. Ze horen niet in het bestek, maar op uw eigen lijst.  
  Bron: submissions/JSHICT/regels/voorwaarden.yaml (het veld doelgroep per eis; eigen woord van dit team, geen definitie in de externe bronnen gevonden)
- **Controleren**  
  Eisen waarvan nog niet vaststaat of ze gelden, omdat een vraag over uw aankoop nog niet beantwoord is. Zolang dat zo is blijven ze staan: 'weet ik niet' betekent uitzoeken, niet weglaten. Beantwoordt u de vraag, dan gaat de eis naar het bestek of valt hij weg.  
  Bron: data/toets.yaml ('Weet ik niet / onbekend means: find out, do not guess'; de indeling zelf is van dit team)
- **Weggelaten**  
  Eisen uit de bibliotheek die niet in uw bestek komen. Dat kan twee redenen hebben: ze horen bij een hoger SEAL-niveau dan u gekozen hebt, of ze gaan niet over deze aankoop (bijvoorbeeld cloud-eisen als u geen clouddienst koopt). Bij elke eis staat welke van de twee het is.  
  Bron: submissions/JSHICT/regels/ (eigen woord van dit team; geen definitie in de externe bronnen gevonden)

## Bronnen

Bij elke eis staat een bronregel: eerst de bron, dan de plek in die bron en vanaf welk niveau de eis geldt. Dit zijn de bronnen die in dit document voorkomen.

- **BIO2** — Baseline Informatiebeveiliging Overheid 2 (BIO2)  
  Normatieve baseline. Concretiseert brede basismaatregelen en blijft in hogere profielen als basis gelden.  
  <https://www.bio-overheid.nl>
- **EU** — European Cloud Sovereignty Framework (SEAL levels)  
  Referentie- en ordeningskader: het EU Cloud Sovereignty Framework, met de soevereiniteitsdoelen SOV-1 tot SOV-8 en de SEAL-niveaus. Niet zelfstandig te lezen als volledige maatregelenset.  
  <https://commission.europa.eu/document/download/09579818-64a6-4dd5-9577-446ab6219113_en?filename=Cloud-Sovereignty-Framework.pdf>
- **Cbw/Cbb** — Cyberbeveiligingswet (Cbw, Dutch implementation of NIS2)  
  Wettelijke lijn, anticiperend toegepast. De Cyberbeveiligingswet en het Cyberbeveiligingsbesluit vormen, zodra van kracht, de juridische ondergrens waar geen profiel onder mag zakken.  
  <https://www.eerstekamer.nl/wetsvoorstel/36764_cyberbeveiligingswet>  
  Let op: Van het Cyberbeveiligingsbesluit (Cbb) is geen aparte link vastgelegd; de link hiernaast gaat over de Cyberbeveiligingswet.
- **Cbw** — Cyberbeveiligingswet (Cbw, Dutch implementation of NIS2)  
  Wettelijke lijn: de Cyberbeveiligingswet, de Nederlandse uitwerking van NIS2.  
  <https://www.eerstekamer.nl/wetsvoorstel/36764_cyberbeveiligingswet>
- **Wwke/CER** — Wet weerbaarheid kritieke entiteiten (Wwke, Dutch implementation of the EU CER directive)  
  Aanpalend wettelijk weerbaarheidskader, anticiperend. Selectief toepassen bij hoge kritikaliteit, maatschappelijke impact of ketenafhankelijkheid; niet als generieke baseline.  
  <https://zoek.officielebekendmakingen.nl/kst-36765-3.html>
- **ABRO** — geen volledige naam vastgelegd  
  Selectieve aanvullende bron: de Algemene Beveiligingseisen voor Rijksoverheidsopdrachten, bedoeld voor opdrachten waarbij nationale veiligheid of te beschermen belangen spelen. Alleen toepassen waar die context daarom vraagt, niet generiek.  
  Van deze bron is in dit project geen vaste link vastgelegd.
- **EuroStack** — geen volledige naam vastgelegd  
  Strategisch verzwarend referentiekader. Niet als basislijn gebruiken, maar als bron voor zwaardere eisen waar bestuurlijk extra autonomie wordt verlangd.  
  Van deze bron is in dit project geen vaste link vastgelegd.
- **Rijksbrede Handreiking IT-sourcing** — Rijksbrede handreiking IT-sourcing (BZK)  
  Uitvoerings- en sourcingreferentie: aanknopingspunten voor sourcing, exit, retransitie en leveranciersafhankelijkheid.  
  <https://www.digitaleoverheid.nl/wp-content/uploads/sites/8/2026/02/85096-BZK-Rijksbrede-Handreiking-IT-sourcing-TG.pdf>
- **DigiD/change-of-control** — geen volledige naam vastgelegd  
  Selectieve aanvullende bron. Alleen toepassen waar eigendom, zeggenschap, ketentoegang of een wisseling van zeggenschap materieel risico opleveren.  
  Van deze bron is in dit project geen vaste link vastgelegd.
- **Organisatie-specifieke aanscherping** — Handreiking Maatregelen- en bewijsvoering Digitale Soevereiniteit (SVB, hackathonversie)  
  Eigen aanvullende normlaag van de SVB bovenop de externe bronnen. Alleen gebruiken waar u die extra eisen bewust wilt stellen.  
  <https://github.com/govtechnl/onegov3-inkooptafel/blob/main/resources/svb/Handreiking_Maatregelen_en_bewijsvoering.pdf>
- **AVG** — Algemene verordening gegevensbescherming (AVG / GDPR)  
  Wettelijke lijn: de Algemene verordening gegevensbescherming. Geldt zodra er persoonsgegevens worden verwerkt.  
  <https://eur-lex.europa.eu/eli/reg/2016/679/oj>

## Bijlage: technische onderbouwing

Dezelfde redenering als hierboven, in de korte vorm waarin de regels haar vastleggen. Voor wie de uitkomst wil nalopen in de regelbestanden.

- Niveau: `eigen keuze SEAL-4 (indicatief SEAL-3); profiel B -> SEAL-3; regel 'kritiek proces'`
- Profiel: `proceskritikaliteit kritiek · B onbekend · I onbekend · V geheim`
- Profielregel: `proceskritikaliteit kritiek: gevolg bij 72 uur uitval ernstig en geen noodoplossing`
- Profielregel: `V geheim: bepaald door V3`
- Antwoorden uit de classificatietoets (herkomst: data/toets.yaml): `gevolg_72u = ernstig`, `noodoplossing = nee`, `V1 = nee`, `V2 = nee`, `V3 = ja`, `V4 = nee`, `V5 = ja`, `V6 = ja`, `V7 = nee`, `V8 = nee`
- `leverancier_beheert_dienst = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `cloud = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `persoonsgegevens = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `gevoelige_gegevens = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `ai = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `ketenkoppeling = nee` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `extra_eisen_bestuur = ja` (herkomst: antwoord op de vragenboom, regels/vlaggen.yaml)
- `kritiek_proces = ja` (herkomst: Niet gevraagd, maar afgeleid uit de classificatietoets. Het proces is kritiek: de gevolgen van 72 uur uitval zijn ernstig, en er is geen noodoplossing)

---

Bibliotheek: data/svb-maatregelen.yaml + submissions/JSHICT/regels/extra-eisen.yaml.
Gegenereerd: met uitkomsten/maak.py, zonder datum zodat hetzelfde draaien hetzelfde oplevert.
Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.
