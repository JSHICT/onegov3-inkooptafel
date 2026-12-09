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
| `static/stijl.css` | De vormgeving: oker = jij vult in, blauw = regel bepaalt, paars = model stelt voor |
| `static/app.js` | Bouwt de vragen, laadt een voorbeeldbestand en toont dat |
| `voorbeeld/uitkomst-klein.json` | Voorbeeld 1: roosterpakket, gemeente Purmerend, SEAL-3 |
| `voorbeeld/uitkomst-gevoelig.json` | Voorbeeld 2: forensische applicatie, GGD, SEAL-4 |
| `voorbeeld/maak-voorbeelden.py` | Maakt die twee bestanden uit `data/svb-maatregelen.yaml` |

Geen bouwstap, geen framework, geen CDN. Lettertypen worden lokaal gezocht (Fraunces, Inter,
JetBrains Mono) en vallen anders terug op systeemletters; er gaat niets naar internet.

## Wat het scherm wel en niet doet

Het **rekent niets uit**. Het toont een voorbeeldbestand, en de knop bovenin wisselt tussen de
twee voorbeelden. Zo zie je dat een andere aanschaf een andere set eisen geeft.

De eis-ID's, titels, teksten en bronlabels komen echt uit `data/svb-maatregelen.yaml`. De
vragen komen uit `data/toets.yaml` en de vijf scopevlaggen uit
`tooling/examples/scope-example.yaml`.

Wat nog **voorlopig** is, en daarom ook in `meta.waarschuwing` van beide JSON-bestanden staat:

- welke scopevlag welke eis raakt (plaatshouders in `voorbeeld/maak-voorbeelden.py`;
  de echte regels komen van worker 3, met tests);
- welke eisen de opdrachtgever zelf regelt (de actielijst), want dat staat niet in de bibliotheek.

Het paarse blok is een nepvoorbeeld. `Overnemen` en `Aanpassen` doen niets behalve een melding
tonen. Er wordt geen taalmodel aangeroepen en er staat geen sleutel in deze map.

## De voorbeelden opnieuw maken

```bash
cd submissions/JSHICT/app/voorbeeld
python maak-voorbeelden.py
```

Vereist PyYAML (zit in de omgeving van `tooling/`).

## Als de motor er is

De motor geeft dezelfde vorm terug als deze bestanden (`docs/MOTOR-EN-AI.md`, paragraaf 4).
Dan hoeft in `static/app.js` alleen `laadVoorbeeld()` vervangen te worden door een aanroep van
`POST /api/uitkomst`.
