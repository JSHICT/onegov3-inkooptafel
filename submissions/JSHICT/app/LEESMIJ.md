# Het scherm openen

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
bereikbaar en er gaat niets naar internet.

| Adres | Wat |
|---|---|
| `POST /api/uitkomst` | Invoer als JSON (zie hieronder) → de uitkomst van de motor. Foute invoer geeft 400 met een Nederlandse zin in `fout` |
| `GET /api/testaankopen` | De acht testaankopen uit `cases/` (naam, titel, bestand) |
| `GET /api/testaankopen/<naam>` | De invoer van die testaankoop |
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

- **Testaankoop** (keuzelijst bovenin): kies een van de acht aankopen; het scherm laadt de
  invoer en laat de motor rekenen.
- **Elke wijziging** van een antwoord gaat meteen naar `POST /api/uitkomst`. De vragen onder
  'Over de dienst' komen uit het veld `vragen` van de uitkomst, dus uit de vragenboom in
  `regels/vlaggen.yaml`. Het scherm beslist zelf niet welke vraag zichtbaar is.
- **Niveau**: kiest u een ander SEAL-niveau, dan is een reden verplicht. Zonder reden rekent de
  motor niet en toont het scherm zijn foutzin.
- **Vergelijk met…**: links en rechts een testaankoop (of 'wat nu op het scherm staat'). Een
  verschil is een eis die links blijft staan (bestek, actielijst of controleren) en rechts is
  weggelaten, met de reden uit de rechter uitkomst.
- **Draait de server niet**, dan toont het scherm bovenin hoe u hem start, en laat het de twee
  voorbeeldbestanden zien (alleen lezen). De strook 'Voorbeelddata' verschijnt alleen als
  `meta.voorbeeld` true is, dus nooit bij een echte uitkomst.

Adressen voor controle: `?case=ggd-forensisch`, `?open=controleren`,
`?weergave=vergelijk&a=bag-purmerend-seal3&b=ggd-forensisch`, `?export=md`.

*Wat hieronder staat, beschrijft de eerste versie met voorbeelddata. Het geldt nog voor de
voorbeeldbestanden in `voorbeeld/`.*

## Alleen de voorbeeldbestanden bekijken

```bash
cd submissions/JSHICT/app
python -m http.server 8000
```

Open daarna <http://localhost:8000/static/>. Niet rechtstreeks het HTML-bestand openen: het
scherm haalt de data op met `fetch`, en dat werkt alleen via een server.

## Wat hier staat

| Pad | Wat |
|---|---|
| `static/index.html` | De pagina |
| `static/stijl.css` | De vormgeving: oker = jij vult in, blauw = regel bepaalt, paars = model stelt voor. Onderaan het printblok |
| `static/app.js` | Bouwt de vragen, laadt een voorbeeldbestand, toont het, en vergelijkt twee uitkomsten |
| `static/export.js` | Eén functie die een uitkomst als Markdown opschrijft. Werkt ook in Node; `uitkomsten/maak.py` gebruikt hem voor de acht documenten in `../uitkomsten/` |
| `voorbeeld/uitkomst-klein.json` | Voorbeeld 1: roosterpakket, gemeente Purmerend, SEAL-3 |
| `voorbeeld/uitkomst-gevoelig.json` | Voorbeeld 2: forensische applicatie, GGD, SEAL-4 |
| `voorbeeld/maak-voorbeelden.py` | Maakt die twee bestanden uit `data/svb-maatregelen.yaml` |

Geen bouwstap, geen framework, geen CDN. Lettertypen worden lokaal gezocht (Fraunces, Inter,
JetBrains Mono) en vallen anders terug op systeemletters; er gaat niets naar internet.

## Wat je ermee kunt

- **De eisenset lezen.** De lijst 'Van toepassing' staat per dimensie (Data, Operationeel,
  Technologisch) in een inklapbaar blok met een teller, en per blok de regel hoeveel eisen naar
  het bestek gaan en hoeveel naar de actielijst. Daaronder Weggelaten, Controleren en
  'Wat u zelf regelt', elk met de reden per eis.
- **Twee inkopen vergelijken.** Knop *Vergelijk met…*. Bovenaan de tellers van allebei,
  daaronder alleen de verschillen: wat links wel en rechts niet staat, en omgekeerd, met de
  reden die in het andere bestand staat.
- **Exporteren.** Knop *Exporteren*: een Markdown-bestand downloaden, of de printversie
  (Ctrl+P) voor een pdf. De printversie laat de knoppen, de vragenkolom en het paarse blok weg
  en klapt alles open.

## Wat het scherm wel en niet doet

Het **rekent niets uit**. Het toont een voorbeeldbestand, en de knop bovenin wisselt tussen de
twee voorbeelden. Ook het vergelijkscherm rekent niets: het zet twee lijsten met eis-ID's naast
elkaar en toont de redenen die al in de bestanden staan.

De eis-ID's, titels, teksten en bronlabels komen echt uit `data/svb-maatregelen.yaml`. De
vragen komen uit `data/toets.yaml` en de vijf scopevlaggen uit
`tooling/examples/scope-example.yaml`.

Wat nog **voorlopig** is, en daarom ook in `meta.waarschuwing` van beide JSON-bestanden staat:

- welke scopevlag welke eis raakt (plaatshouders in `voorbeeld/maak-voorbeelden.py`;
  de echte regels staan in `submissions/JSHICT/regels`);
- welke eisen de opdrachtgever zelf regelt (de actielijst), want dat staat niet in de bibliotheek.

Het paarse blok is een nepvoorbeeld. `Overnemen` en `Aanpassen` doen niets behalve een melding
tonen. Er wordt geen taalmodel aangeroepen en er staat geen sleutel in deze map.

## Handige adressen

| Adres | Wat het doet |
|---|---|
| `?voorbeeld=gevoelig` | Opent meteen het tweede voorbeeld |
| `?open=weggelaten` | Klapt die lijst meteen uit (ook `controleren`, `actielijst`) |
| `?weergave=vergelijk` | Opent het vergelijkscherm |
| `?export=md` | Zet de Markdown-uitvoer zichtbaar in de pagina, om te controleren |

## De voorbeelden opnieuw maken

```bash
cd submissions/JSHICT/app/voorbeeld
python maak-voorbeelden.py
```

Vereist PyYAML (zit in de omgeving van `tooling/`).

## De export buiten de browser controleren

```bash
node -e "const a=require('./static/export.js');const d=require('./voorbeeld/uitkomst-klein.json');process.stdout.write(a.maakMarkdown(d))"
```

Dezelfde functie als achter de knop, zodat je de tekst kunt nakijken zonder te downloaden.

## De motor is aangesloten

Zie bovenaan. `SCOPEVLAGGEN` is uit `static/app.js` verdwenen: die vragen komen nu uit de
motor. `VRAGEN_TOETS` bevat alleen nog de toetsvragen die het scherm toont; andere antwoorden
uit een testaankoop (B1, I1 en dergelijke) gaan ongewijzigd mee naar de motor.
