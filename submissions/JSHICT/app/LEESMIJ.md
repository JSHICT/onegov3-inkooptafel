# Het scherm openen

```bash
cd submissions/JSHICT/app
python -m http.server 8000
```

Open daarna <http://localhost:8000/static/>.

Niet rechtstreeks het HTML-bestand openen: het scherm haalt de voorbeelddata op met `fetch`,
en dat werkt alleen via een server.

## Wat hier staat

| Pad | Wat |
|---|---|
| `static/index.html` | De pagina |
| `static/stijl.css` | De vormgeving: oker = jij vult in, blauw = regel bepaalt, paars = model stelt voor. Onderaan het printblok |
| `static/app.js` | Bouwt de vragen, laadt een voorbeeldbestand, toont het, en vergelijkt twee uitkomsten |
| `static/export.js` | Eén functie die een uitkomst als Markdown opschrijft. Werkt ook in Node |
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

## Als de motor er is

De motor geeft dezelfde vorm terug als deze bestanden (`docs/MOTOR-EN-AI.md`, paragraaf 4).
Dan hoeft in `static/app.js` alleen `laadVoorbeeld()` vervangen te worden door een aanroep van
`POST /api/uitkomst`. De vragenlijst staat in twee arrays bovenin datzelfde bestand
(`VRAGEN_TOETS` en `SCOPEVLAGGEN`); die worden vervangen zodra de vlaggen uit
`submissions/JSHICT/regels/vlaggen.yaml` definitief zijn.
