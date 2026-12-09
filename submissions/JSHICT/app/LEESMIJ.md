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
bereikbaar. Er gaat alleen iets naar internet als u om een uitleg vraagt en er een
GREENPT-sleutel is ingesteld (zie hieronder, het paarse blok).

| Adres | Wat |
|---|---|
| `POST /api/uitkomst` | Invoer als JSON (zie hieronder) → de uitkomst van de motor. Foute invoer geeft 400 met een Nederlandse zin in `fout` |
| `GET /api/testaankopen` | De acht testaankopen uit `cases/` (naam, titel, bestand) |
| `GET /api/testaankopen/<naam>` | De invoer van die testaankoop |
| `GET /api/uitleg` | Wat er naar GreenPT gaat, en of het nepmodel aan staat |
| `POST /api/uitleg` | Een uitkomst → de uitleg in gewone taal, of een melding (geen sleutel, controle mislukt). Verandert de uitkomst niet |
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

## Wat hier staat

| Pad | Wat |
|---|---|
| `server.py` | De lokale server: het scherm en de API hierboven |
| `static/index.html`, `static/app.js`, `static/stijl.css` | Het scherm |
| `static/variant-a.html`, `static/variant-b.html`, `static/variant.js`, `static/variant.css`, `static/thema-nlds.css` | Dezelfde tool in twee andere indelingen, in de stijl van NL Design System (onderaan het scherm gelinkt) |
| `static/gedeeld.js` | Code die het scherm en de twee indelingen delen |
| `static/export.js` | Eén functie die een uitkomst als Markdown opschrijft. Werkt ook in Node; `uitkomsten/maak.py` gebruikt hem voor de acht documenten in `../uitkomsten/` |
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
