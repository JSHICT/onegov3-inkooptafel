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
  vorige scherm, nog niet in dit scherm.

Adressen voor controle: `?case=ggd-forensisch`, `?stap=3` (die vraag open), `?lijst=actielijst`
(dat tabblad), `?blad=2` (die pagina van de lijst), `?eis=SVB-B-DS-01` (die eis in het
zijpaneel).

**Het vorige scherm** staat nog in `static/scherm-oud.html` (met `app.js` en `stijl.css`), ter
vergelijking. Daar zitten ook de vaste voorbeeldbestanden voor als de server niet draait.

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
| `static/index.html`, `static/variant-c.js`, `static/variant-c.css` | Het scherm, in de stijl van NL Design System |
| `static/variant-c.html` | Stuurt alleen door naar `index.html`, zodat oude links blijven werken |
| `static/scherm-oud.html`, `static/app.js`, `static/stijl.css` | Het vorige scherm, ter vergelijking |
| `static/variant-a.html`, `static/variant-b.html`, `static/variant.js`, `static/variant.css`, `static/thema-nlds.css` | Twee proefversies van een indeling (A en B). Ze werken nog, maar worden nergens meer gelinkt |
| `static/gedeeld.js` | Code die alle schermen delen: toetsvragen, de aanroep van de motor, hulpjes |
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
