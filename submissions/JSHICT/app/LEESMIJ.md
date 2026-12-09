# SOVRA: het scherm openen

Vanuit `submissions/JSHICT`:

```bash
python app/server.py
```

Open daarna <http://127.0.0.1:8000/>. Is poort 8000 bezet: `python app/server.py --port 8010`.

**Liever eerst lezen dan klikken?** De acht testaankopen zijn al een keer doorgerekend en als
eisendocument opgeschreven in [`../uitkomsten/`](../uitkomsten/LEESMIJ.md): per aankoop een `.md`
om te lezen en een `.json` om na te rekenen, met een overzichtstabel en de verschillen tussen twee
bijna gelijke aankopen. Die documenten worden gemaakt met `python uitkomsten/maak.py`, door
dezelfde `export.js` als achter de knop Exporteren hieronder.

De server gebruikt alleen de standaardbibliotheek van Python (plus PyYAML en jsonschema, die de
motor al nodig heeft). Hij luistert alleen op 127.0.0.1; niets is van buiten deze computer
bereikbaar. Er gaat alleen iets naar internet als u op een knop klikt voor uitschrijven, voor
voorstellen of voor een uitleg, en er een GREENPT-sleutel is ingesteld (zie hieronder).

| Adres | Wat |
|---|---|
| `POST /api/uitkomst` | Invoer als JSON (zie hieronder) → de uitkomst van de motor. Foute invoer geeft 400 met een Nederlandse zin in `fout` |
| `GET /api/testaankopen` | De acht testaankopen uit `cases/` (naam, titel, bestand) |
| `GET /api/testaankopen/<naam>` | De invoer van die testaankoop |
| `GET /api/uitleg` | Wat er naar GreenPT gaat, en of het nepmodel aan staat |
| `POST /api/uitleg` | Een uitkomst → de uitleg in gewone taal, of een melding (geen sleutel, controle mislukt). Verandert de uitkomst niet |
| `GET /api/voorstel` | Wat er naar GreenPT gaat bij een voorstel, of het nepmodel aan staat, en `vragen`: de vragen waar een voorstel voor kan komen |
| `POST /api/voorstel` | `{"omschrijving", "al_beantwoord"}` → voorstellen voor antwoorden, elk met reden en citaat, plus de impact (energie, CO₂). Verandert niets: alleen wat de inkoper overneemt, gaat naar `/api/uitkomst`. Met `aanroep_id`, en elk voorstel heeft een `id` |
| `POST /api/uitschrijven` | `{"tekst"}` (hooguit 1000 tekens) → een uitgeschreven omschrijving voor vraag 1, met wat ontbreekt als open vraag tussen [haken]. Naar GreenPT gaat alleen die tekst. Noemt de uitkomst buiten de haken iets als AI, medische gegevens, cloud of een koppeling dat niet in de tekst stond, dan weigert de server hem (`status: geweigerd`). Verandert niets: pas "Gebruik deze tekst" zet hem in vraag 1. Zonder sleutel: het nepmodel (een vast sjabloon, er gaat niets weg) |
| `POST /api/voorstel/keuze` | `{"voorstel_id", "actie", "eind_waarde"}` → legt vast wat de inkoper met een voorstel deed, in de lokale logboek-database. Zie *Wat de inkoper met een voorstel deed* |
| `GET /api/vragenlijst?…`, `POST /api/vragenlijst` | De vragenlijst voor leveranciers: alleen de eisen in het bestek. Zie *Leveranciers: vragenlijst en vergelijken* |
| `POST /api/vragenlijst.csv` | Dezelfde lijst als CSV-bestand om in te vullen |
| `POST /api/aanvraag`, `GET /api/aanvragen`, `GET /api/aanvraag/<id>` | Een aanvraag opslaan en terugzien |
| `POST /api/aanvraag/<id>/leverancier` | Het ingevulde bestand van een leverancier uploaden |
| `GET /api/aanvraag/<id>/vergelijking` | De leveranciers naast elkaar: alleen tellen, geen AI, geen score |
| `/static/`, `/voorbeeld/` | Het scherm en de voorbeeldbestanden |

**Invoer van `POST /api/uitkomst`**: één JSON-object, dezelfde vorm als een bestand in `cases/`
(`GET /api/testaankopen/<naam>` geeft er een terug, handig als voorbeeld).

| Veld | Wat |
|---|---|
| `antwoorden` | De antwoorden op de classificatietoets, plat: `oordeel` (kritiek, kern, ondersteunend of onbekend), `formeel_kritiek`, `gevolg_72u`, `noodoplossing`, de B- en I-vragen (`B1` … `I7`) en de V-vragen (`V1` … `V8`, `ja`/`nee`/`weet-ik-niet`). De vragen en waarden staan in `data/toets.yaml` |
| `scope` | Per vlag uit `regels/vlaggen.yaml` `true`, `false` of `null` (weet ik niet), bijvoorbeeld `cloud`, `persoonsgegevens`, `ai` |
| `niveau_keuze` | Een eigen niveau (`SEAL-1` … `SEAL-4`) in plaats van het indicatieve |
| `niveau_reden` | Verplicht bij `niveau_keuze`: waarom u afwijkt. Zonder reden rekent de motor niet (400) |
| `naam`, `aanschaf`, `toelichting` | Alleen voor de weergave |

Alle velden mogen ontbreken: wat niet beantwoord is, telt als onbekend en komt in de uitkomst als
"laat dit uitzoeken" of onder *controleren*. Een veld dat niet in deze tabel staat, geeft een 400.

## Hoe het scherm nu werkt

Het scherm is `static/index.html` (met `variant-c.css` en `variant-c.js`). Alles staat op één
scherm, zonder dat de pagina scrolt: links de vragen, rechts het resultaat. Het scherm beslist
zelf niets; het stuurt de antwoorden naar de motor en toont wat terugkomt.

- **Testaankoop** (keuzelijst bovenin): kies een van de acht aankopen. Het scherm laadt de
  invoer en laat de motor rekenen.
- **Vragen** (links): één vraag tegelijk staat open en groot; beantwoorde vragen worden korte
  regels die u opnieuw kunt openen. Elk antwoord gaat meteen naar `POST /api/uitkomst`. Welke
  vragen over de dienst er zijn, komt uit het veld `vragen` van de uitkomst, dus uit de
  vragenboom in `regels/vlaggen.yaml`.
- **Resultaat** (rechts): het niveau met *Wat betekent dit niveau?* (de schaal uit
  `regels/begrippen.yaml`) en *Waarom dit niveau?*, de tellers, en vier tabbladen: eisen voor het
  bestek, actielijst, controleren en weggelaten. Zoeken, filteren op dimensie en bladeren
  gebeurt alleen in de lijst van de motor; de tellers blijven die van de motor.
- **Een eis** opent in een zijpaneel: de tekst, 'Dit betekent voor u', waarom hij er staat (het
  spoor), de bron en de aansluiting op GIBIT of de VNG-handreiking.
- **Vergelijk met…**: kies een andere testaankoop. Het zijpaneel toont welke eisen in de ene
  wel meetellen en in de andere zijn weggelaten, met de reden.
- **Exporteren**: download als Markdown (`export.js`), of afdrukken en bewaren als pdf.
- **Uitleg in gewone taal…**: het blok met GreenPT, zie hieronder.
- **Draait de server niet**, dan zegt het scherm hoe u hem start (`python app/server.py`).
- **Een eigen niveau kiezen** (`niveau_keuze` met verplichte reden) kan via de API en in het
  vorige scherm, nog niet in dit scherm. Kiest de inkoper een lager niveau dan de toets, dan
  zet de motor een waarschuwing in `niveau.waarschuwing` (anders `null`; de tekst staat in
  `regels/niveau.yaml`); toon die bovenaan, en in Weggelaten heeft een eis die alleen daardoor
  wegvalt `door_lager_niveau: true`.
- **De DACC-indicatie** (`dacc` in de uitkomst, voor de export en het scherm): een EIGEN
  VOORSTEL van het team, niet afgestemd met het DACC. Zie hieronder.

## Het veld `dacc` in de uitkomst (eigen voorstel, informatief)

Naast het niveau uit de SVB-profielen rekent de motor een DACC-indicatie uit: kritikaliteit K1-K4
maal dataclassificatie D1-D4, naar een SEAL-niveau. De klassen en de matrix zijn door het team
bedacht (`regels/dacc.yaml`), want de echte DACC-definities zijn niet beschikbaar. Het veld
verandert niets aan het niveau of de selectie.

```json
"dacc": {"k": "K4", "d": "D3", "seal": "SEAL-4", "eigen_voorstel": true,
         "verschil": "De DACC-indicatie (eigen voorstel) komt uit op SEAL-4; de regels uit de SVB-profielen op SEAL-3. U kunt zelf een hoger niveau kiezen, met een reden.",
         "uitleg_k": "K4: Kritiek proces. ... (toets: kritiek)",
         "uitleg_d": "D3: Vertrouwelijke informatie met bijzondere persoonsgegevens, ... (toets: vertrouwelijk)",
         "status": "eigen voorstel, niet afgestemd met het DACC"}
```

- `k`, `d`, `seal`: de klassen en het niveau, of `null` als het niet te bepalen is. `uitleg_k` en
  `uitleg_d` beginnen dan met "Niet te bepalen:" en zeggen waarom (bijvoorbeeld: de toets komt uit
  op onbekend, of de B-vragen zijn niet ingevuld). Is `k` of `d` `null`, dan is `seal` `null`.
- `verschil`: `null` als de indicatie gelijk is aan het niveau uit de regels (of niet te bepalen),
  anders één zin voor de inkoper. Toon die als melding bij het niveau.
- `eigen_voorstel` is altijd `true`. Zet bij elke weergave dat dit een eigen voorstel is, niet de
  DACC-uitkomst.
- Het niveau waarmee vergeleken wordt, is `niveau.indicatief` (uit de regels), niet een eigen keuze
  van de inkoper.

Adressen voor controle: `?case=ggd-forensisch`, `?stap=3` (die vraag open), `?lijst=actielijst`
(dat tabblad), `?blad=2` (die pagina van de lijst), `?eis=SVB-B-DS-01` (die eis in het
zijpaneel).

`variant-c.*` is het hoofdscherm. Het vorige scherm en de proefindelingen A en B zijn verwijderd;
ze staan nog in de git-geschiedenis.

## De uitleg in gewone taal (het paarse blok)

Onder de eisenset staat het blok *Uitleg in gewone taal, via GreenPT*. Na een klik op de knop
gaat een beperkte samenvatting van de uitkomst naar GreenPT (`POST /api/uitleg`); het blok zegt
vooraf wat er wel en niet wordt verstuurd. Het model legt alleen uit: de eisenset komt uit de
regels en verandert niet door de uitleg. Gewone code controleert het antwoord; klopt het niet,
dan verschijnt de reden in plaats van de uitleg.

- **Zonder sleutel** wordt er niets verstuurd en zegt het blok dat er geen GreenPT-sleutel is.
- **Met `INKOOPTAFEL_NEPMODEL=1`** komt de uitleg uit vaste zinnen, en het blok zegt duidelijk
  dat het een nepmodel is.

Hoe de sleutel wordt gelezen en wat er gelogd wordt: zie de hoofd-README, sectie *GreenPT*.

## AI-plek A: voorstellen

De inkoper kan in eigen woorden beschrijven wat hij koopt. Na een klik leest een taalmodel (via
GreenPT) die tekst en stelt antwoorden voor op de vragen waar de tekst echt iets over zegt. Bij
elk voorstel staat een korte reden en een letterlijk citaat uit de tekst. **De inkoper beslist**:
hij neemt een voorstel over of past het aan. Pas een overgenomen antwoord gaat naar de motor. Over
vragen waar de tekst niets over zegt, doet het model geen voorstel.

- **Wat er verstuurd wordt:** alleen de omschrijving (hooguit 2000 tekens) en de vragen die nog
  open staan, met de mogelijke antwoorden. Niet de antwoorden die u al gaf, niet de organisatie,
  niet de eisen. `GET /api/voorstel` geeft die zin, zodat het scherm hem vóór de klik toont.
- **Controle (gewone code):** alleen bekende vragen, alleen "ja" of "nee", het citaat moet
  letterlijk in de omschrijving staan, en een vraag die al beantwoord is krijgt geen voorstel. Een
  fout voorstel gaat weg, met de reden in `weggegooid`.
- **Impact:** GreenPT stuurt bij elk antwoord mee hoeveel energie en CO₂ de aanroep kostte. De
  server rekent dat om naar Wh en gram (`impact.energie_wh`, `impact.co2_gram`). In de test met de
  acht testaankopen was dat samen 0,38 Wh en 0,031 gram CO₂ (`docs/VOORSTELTEST.md`, buiten de repo).
- **Zonder sleutel** wordt er niets verstuurd (`status: geen_sleutel`). **Met
  `INKOOPTAFEL_NEPMODEL=1`** komen de voorstellen uit vaste zoekwoorden, met `[Nepmodel]` voor de
  reden en voorbeeldwaarden voor de impact.

Voorbeeld van een antwoord (nepmodel):

```json
{"status": "ok", "melding": null, "model": "nepmodel (geen taalmodel, vaste zoekwoorden)",
 "aanbieder": "GreenPT", "nepmodel": true, "verstuurd": "Naar GreenPT gaat alleen de omschrijving ...",
 "voorstellen": [{"vraag": "cloud", "waarde": "ja", "reden": "[Nepmodel] De dienst draait in de cloud.",
                  "citaat": "SaaS"}],
 "weggegooid": [],
 "impact": {"duur_ms": 1, "rekentijd_ms": 173, "tokens_in": 1500, "tokens_uit": 150,
            "energie_wh": 0.00072, "co2_gram": 0.000058, "bron": "nepmodel: voorbeeldwaarden, geen meting"}}
```

`vraag` is `V3` of `V5`, of een vraag uit de vragenboom (`cloud`, `ai`, ...). Welke precies,
staat in het veld `vragen` van `GET /api/voorstel` (`[{id, soort, vraag, waarden}]`): dezelfde lijst
die de controle gebruikt (`motor/voorstel/vragen.py`).
`waarde` is altijd `"ja"` of `"nee"`; voor de vragenboom zet het scherm dat om naar `true` of
`false` in de scope. In `al_beantwoord` telt `null`, `"weet ik niet"` of `"onbekend"` als nog open:
daar mag een voorstel komen.

### Wat de inkoper met een voorstel deed (`POST /api/voorstel/keuze`)

Het antwoord van `POST /api/voorstel` heeft `aanroep_id` (een getal, of `null` als er geen aanroep
was of de database niet werkte) en elk voorstel een `id`. Met dat `id` meldt het scherm wat de
inkoper deed:

```json
{"voorstel_id": 12, "actie": "aangepast", "eind_waarde": "nee"}
```

| `actie` | `eind_waarde` |
|---|---|
| `overgenomen` | mag weg; anders gelijk aan de waarde van het voorstel |
| `aangepast` | verplicht: een toegestane waarde van die vraag (`ja`/`nee`), anders dan het voorstel |
| `genegeerd` | `null`, of de waarde die de inkoper zelf koos |

Antwoord 200: `{keuze_id, voorstel_id, actie, eind_waarde, tijd}`. Foute invoer (onbekend
voorstel, onbekende actie, verkeerde waarde, een veld te veel) geeft 400 met een zin in `fout`.
Een inkoper die van gedachten verandert, stuurt gewoon een nieuwe keuze: de analyse telt de
laatste. Het scherm stuurt dit nog niet (latere opdracht).

### Wat er lokaal bewaard wordt, en hoe u het leegmaakt

Elke aanroep van een taalmodel (voorstel en uitleg) komt in twee lokale logboeken in
`logboek/`: de JSONL-bestanden (`voorstel-*.jsonl`, `greenpt-*.jsonl`) en de database
`inkooptafel.sqlite` (`motor/database.py`). Daarin staan: tijd, model, status, duur, tokens,
energie en CO₂, de voorstellen met reden en citaat, wat de controle weggooide en waarom, en wat de
inkoper met elk voorstel deed. Bij een voorstel staat ook de **omschrijving die de inkoper
typte**, want dat is wat naar het model ging. Typ daarom geen namen of persoonsgegevens in de
omschrijving.

- Het staat alleen op deze computer. Git negeert `logboek/*.jsonl` en `logboek/*.sqlite`; alleen
  de nep-voorbeeldregel `logboek/VOORBEELD.jsonl` staat in git.
- Overzicht zonder de omschrijvingen: `python -m motor.analyse` (of `--uit bestand.md`).
- Oude JSONL-logboeken inladen (dubbele regels worden overgeslagen):
  `python -m motor.database --importeer`.
- **Leegmaken:** stop de server en verwijder `logboek/inkooptafel.sqlite` en de
  `logboek/*.jsonl`-bestanden (behalve `VOORBEELD.jsonl`). Bij de volgende aanroep begint de tool
  met een lege database.
- Gaat er iets mis met de database, dan werkt de aanroep gewoon door. De fout staat dan in het
  terminalvenster, en het JSONL-logboek is wel geschreven.

## Twee vragen die erbij moeten: beschikbaarheid (voor worker 4)

Zonder vraag over beschikbaarheid komt elke nieuwe aankoop uit op SEAL-3 ("voorzichtig"), en blijft de
DACC-indicatie "niet te bepalen". De motor gebruikt de B-score uit de classificatietoets (de hoogste
van de beantwoorde B-vragen) voor de niveauregel "hoge beschikbaarheid" en voor DACC-kritikaliteit K.
Het scherm vraagt nu geen enkele B-vraag. Onderzoek en metingen: `docs/VRAGEN-GAT.md` (buiten de repo).

Twee vragen zijn genoeg, in de vorm die de motor al kent: plat in `antwoorden`, met de waarden uit
`data/toets.yaml` van de starter.

| id | Vraag op het scherm | Waarden (score) | Uitleg onder de vraag |
|---|---|---|---|
| `B3` | Hoe lang mag de dienst uitvallen voordat inwoners, bedrijven of ketenpartners er last van hebben? | `max-4-werkuren` (5), `8-werkuren` (4), `16-werkuren` (3), `40-werkuren` (2), `meer-dan-40-werkuren` (1) | Tel in werkuren. Hoe korter, hoe zwaarder de eisen aan de leverancier. |
| `B7` | Hoe snel moet de dienst na een storing weer werken, en hoeveel gegevens mogen er dan verloren zijn? | `minder-dan-4-uur` (5), `tot-8-uur` (4), `8-tot-24-uur` (3), `meer-dan-24-uur` (2), `meer-dan-een-week` (1) | Dit komt in het contract terug als hersteltijd en als het moment van de laatste reservekopie. |

- **Geen "weet ik niet"-knop.** De toets kent die bij B niet; `toets.py` weigert een andere waarde (400).
  Niet beantwoord = niet meesturen (dat doet `variant-c.js` al: alleen beantwoorde vragen gaan mee).
  Dan blijft het voorzichtig SEAL-3, en de redenering zegt nu in gewone woorden waarom.
- **Volgorde:** na `oordeel`, vóór `V5`: eerst het proces, dan de gegevens.
- **Eén zin erbij** (bij de B-vragen): "Heeft u de hele classificatietoets ingevuld? Neem dan de
  hoogste B-score over." Met twee van de zeven B-vragen kan de score lager uitkomen dan met de hele toets.

De regels voor `VRAGEN_TOETS` in `static/gedeeld.js`, na het blok van `oordeel` (worker 2 heeft
`gedeeld.js` niet aangepast). Het veld `uitleg` is nieuw; laat het weg als het scherm het niet toont.

```js
  {
    id: 'B3',
    vraag: 'Hoe lang mag de dienst uitvallen voordat inwoners, bedrijven of ketenpartners er last van hebben?',
    uitleg: 'Tel in werkuren. Hoe korter, hoe zwaarder de eisen aan de leverancier.',
    herkomst: 'toets.yaml · B3 (beschikbaarheid)',
    opties: [
      { waarde: 'max-4-werkuren', label: 'Hooguit 4 werkuren' },
      { waarde: '8-werkuren', label: '8 werkuren (een werkdag)' },
      { waarde: '16-werkuren', label: '16 werkuren (twee werkdagen)' },
      { waarde: '40-werkuren', label: '40 werkuren (een werkweek)' },
      { waarde: 'meer-dan-40-werkuren', label: 'Langer dan een werkweek' }
    ]
  },
  {
    id: 'B7',
    vraag: 'Hoe snel moet de dienst na een storing weer werken, en hoeveel gegevens mogen er dan verloren zijn?',
    uitleg: 'Dit komt in het contract terug als hersteltijd en als het moment van de laatste reservekopie.',
    herkomst: 'toets.yaml · B7 (beschikbaarheid)',
    opties: [
      { waarde: 'minder-dan-4-uur', label: 'Binnen 4 uur' },
      { waarde: 'tot-8-uur', label: 'Binnen 8 uur' },
      { waarde: '8-tot-24-uur', label: 'Binnen een dag' },
      { waarde: 'meer-dan-24-uur', label: 'Langer dan een dag' },
      { waarde: 'meer-dan-een-week', label: 'Langer dan een week' }
    ]
  },
```

**Samen met de achterkant, in één ronde.** `tests/test_voorstel.py` vergelijkt `VRAGEN_TOETS` met
`motor/voorstel/vragen.py`: elke toetsvraag op het scherm die geen V-vraag is, moet in
`NIET_VOORGESTELD` staan (het model doet daar geen voorstel: het is een oordeel, geen ja/nee). Wie B3
en B7 aan `gedeeld.js` toevoegt, zet in dezelfde commit:

```python
NIET_VOORGESTELD = ("gevolg_72u", "noodoplossing", "oordeel", "B3", "B7")
```

`TOETSVRAGEN_OP_HET_SCHERM` blijft `("V3", "V5")`. Bewust niet toegevoegd: de andere V-vragen (alleen
nodig om "openbaar" vast te stellen voor DACC, zes vragen), I1-I7 (veranderen niets) en
`formeel_kritiek` (het oordeel van de proceseigenaar wint al).

## Leveranciers: vragenlijst en vergelijken

De inkoper maakt uit de uitkomst een vragenlijst voor leveranciers. Elke leverancier vult per eis in:
voldoet (ja, deels of nee), een toelichting en het bewijs. De inkoper slaat de aanvraag op, uploadt
de ingevulde bestanden en ziet de leveranciers naast elkaar.

**Geen AI en geen score.** De tool telt alleen, met de vaste regels in `regels/vergelijken.yaml`.
Daar staan ook de inleiding, de telregels in één alinea en de foutzinnen, in B1-taal. Welke
leverancier past, beslist de mens (criterium M4). Code: `motor/leverancier.py`.

### Het contract

**1. De vragenlijst**

- `GET /api/vragenlijst?invoer=<JSON van de aankoop>` of `GET /api/vragenlijst?testaankoop=<naam>`,
  of `POST /api/vragenlijst` met dezelfde body als `/api/uitkomst`. Antwoord:

```json
{"aankoop": {"naam": "...", "organisatie": "...", "omschrijving": "..."},
 "niveau": "SEAL-2", "datum": "2026-12-09",
 "inleiding": "<B1: wat we kopen, het niveau, hoe u antwoordt>",
 "rijen": [{"eis": "SVB-A-DS-01", "titel": "...", "eistekst": "...", "betekent": "...",
            "wettelijk": false, "bron": "..."}],
 "niet_in_lijst": {"zelf_regelen": 12, "controleren": 0, "weggelaten": 85},
 "invulwaarden": ["ja", "deels", "nee"]}
```

  `rijen` bevat **alleen** de eisen in het bestek (`eisen` in de uitkomst), niet de actielijst, niet
  wat u moet controleren en niet wat is weggelaten. `wettelijk` is waar bij een eis met status
  wettelijk.
- `POST /api/vragenlijst.csv` (dezelfde body): `text/csv`, UTF-8 met BOM, scheidingsteken `;`.
  Kolommen `eis;titel;eistekst;wettelijk;voldoet;toelichting;bewijs`; de laatste drie zijn leeg.

**2. Een aanvraag opslaan** (in `logboek/inkooptafel.sqlite`, tabel `aanvraag`)

- `POST /api/aanvraag` met `{"naam", "organisatie", "invoer": <de body van /api/uitkomst>}` →
  `{"id": 1}`. `naam` is verplicht. De tool rekent de uitkomst één keer uit en bewaart de bestekeisen
  zoals ze toen waren: past iemand later de regels aan, dan gaat de vergelijking nog steeds over de
  lijst die de leveranciers kregen.
- `GET /api/aanvragen` → `[{id, naam, organisatie, niveau, tijd, aantal_leveranciers}]`, nieuwste eerst.
- `GET /api/aanvraag/<id>` → `{id, naam, organisatie, invoer, uitkomst_kort: {niveau, aantallen:
  {in_bestek, zelf_regelen, controleren, weggelaten}}, leveranciers: [{id, naam, tijd}]}`.

**3. Het antwoord van een leverancier** (tabel `leverancier_antwoord`)

- `POST /api/aanvraag/<id>/leverancier` met `{"naam": "<naam leverancier>", "csv": "<inhoud van het
  bestand als tekst>"}` → `{"id", "gelezen", "fouten": [{"regel", "reden"}]}`.
- Regels bij het inlezen:
  - een onbekende eis is een fout; die regel slaat de tool over;
  - `voldoet` moet ja, deels, nee of leeg zijn (hoofdletters maken niet uit); anders een fout;
  - een eis die twee keer staat: alleen de eerste telt;
  - een eis die ontbreekt, telt bij het vergelijken als 'niet beantwoord';
  - `;` en `,` mogen allebei (de kopregel bepaalt welke), en een BOM mag;
  - regels vóór de kopregel slaat de tool over (bijvoorbeeld 'FICTIEF voorbeeld').
- Geen kopregel met `eis` en `voldoet`, of geen enkele bruikbare regel: 400, en er wordt niets
  opgeslagen. Een bestand groter dan 1 MB: 400 ("Het bestand is te groot").

**4. Vergelijken**

- `GET /api/aanvraag/<id>/vergelijking` →

```json
{"leveranciers": [{"id": 1, "naam": "...",
                   "telling": {"aangetoond": 8, "ja_zonder_bewijs": 3, "deels": 3, "nee": 2,
                               "niet_beantwoord": 1, "totaal": 17},
                   "wettelijk_niet_aangetoond": ["SVB-A-OS-09"]}],
 "eisen": [{"eis": "...", "titel": "...", "wettelijk": true,
            "per_leverancier": {"1": {"status": "aangetoond", "toelichting": "...", "bewijs": "..."}}}],
 "regels": "<de telregels in één alinea>"}
```

- Status per eis: `aangetoond` = ja en bewijs ingevuld; `ja_zonder_bewijs`; `deels`; `nee`;
  `niet_beantwoord` = leeg of niet in het bestand. Een wettelijke eis die niet `aangetoond` is,
  staat in `wettelijk_niet_aangetoond`.

Fouten: foute invoer 400, een onbekende aanvraag 404, altijd met een zin in `fout`.

### De demo klaarzetten

```
python tools/demo_vergelijken.py
```

Dit slaat de BAG-testaankoop (SEAL-2) op als aanvraag 'BAG-applicatie Purmerend (demo)' en uploadt
twee **verzonnen** leveranciers uit `cases/leveranciers/`: Leverancier Noord (fictief, sterk) en
Leverancier Zuid (fictief, met gaten, en twee wettelijke eisen niet aangetoond). Daarna toont het de
telling. Draai je het nog een keer, dan maakt het geen tweede aanvraag; `--opnieuw` doet dat wel.
Daarna: `python app/server.py` en kies de aanvraag in het scherm.

Leegmaken: zoals bij de rest van de logboek-database (zie *Wat er lokaal bewaard wordt*). Let op: een
opgeslagen aanvraag bevat de invoer van de aankoop, en de antwoorden van leveranciers.

## Wat hier staat

| Pad | Wat |
|---|---|
| `server.py` | De lokale server: het scherm en de API hierboven |
| `../motor/database.py`, `../motor/analyse.py` | De lokale logboek-database en het overzicht daarvan (zie *Wat er lokaal bewaard wordt*) |
| `static/index.html`, `static/variant-c.js`, `static/variant-c.css` | Het scherm, in de stijl van NL Design System |
| `static/variant-c.html` | Stuurt alleen door naar `index.html`, zodat oude links blijven werken |
| `static/gedeeld.js` | Code die alle schermen delen: toetsvragen, de aanroep van de motor, hulpjes |
| `static/export.js` | Eén functie die een uitkomst als Markdown opschrijft. Werkt ook in Node; `uitkomsten/maak.py` gebruikt hem voor de acht documenten in `../uitkomsten/` |
| `static/afdruk.js`, `static/afdruk.css` | Het document voor afdrukken of bewaren als pdf: een voorpagina en zeven genummerde hoofdstukken met tabellen, opgebouwd uit de uitkomst (geen afdruk van het scherm). `afdruk.css` geldt alleen voor papier (A4) |
| `voorbeeld/uitkomst-klein.json`, `voorbeeld/uitkomst-gevoelig.json` | Twee vaste voorbeeldbestanden, alleen voor als de server niet draait (met de strook 'Voorbeelddata') |
| `voorbeeld/maak-voorbeelden.py` | Maakt die twee bestanden uit `data/svb-maatregelen.yaml` |
| `vendor/` | NL Design System-CSS onder EUPL-1.2, ongewijzigd; zie `vendor/HERKOMST.md` |

Geen bouwstap, geen framework, geen CDN. Lettertypen worden lokaal gezocht en vallen anders
terug op systeemletters.

## De export buiten de browser controleren

Vanuit `submissions/JSHICT/app`:

```bash
node -e "const a=require('./static/export.js');const d=require('./voorbeeld/uitkomst-klein.json');process.stdout.write(a.maakMarkdown(d))"
```

Dezelfde functie als achter de knop *Exporteren*, zodat je de tekst kunt nakijken zonder te
downloaden.
