# Herkomst van de bestanden in deze map

Deze map bevat CSS van derden, onveranderd overgenomen. Opgehaald met `npm pack` op
9 december 2026 en daarna met de hand gekopieerd; er staat geen `node_modules` in de repo en
er wordt niets van internet geladen.

| Map | npm-pakket | Versie | Licentie | Wat we ervan gebruiken |
|---|---|---|---|---|
| `utrecht-component-library-css/` | `@utrecht/component-library-css` | 9.0.17 | EUPL-1.2 | `dist/index.css` → `index.css`: de NL Design System-componenten (button, form-field, radio, heading, paragraph, page-header, badge, alert) |
| `nl-design-system-unstable-voorbeeld-design-tokens/` | `@nl-design-system-unstable/voorbeeld-design-tokens` | 16.0.0 | EUPL-1.2 | `dist/theme.css` → `theme.css`: het voorbeeldthema, de design tokens onder `.voorbeeld-theme` |

Van beide pakketten staat het licentiebestand ernaast als `LICENSE.md` (EUPL-1.2, de tekst van
de Europese Unie).

## Waarom deze twee

De componenten van NL Design System zijn er in meerdere smaken. De Utrecht-bibliotheek is de
variant die gewone HTML met klassenamen verwacht, zonder bouwstap en zonder framework; dat is
precies wat dit project gebruikt. Het voorbeeldthema levert de design tokens waar die
componenten om vragen. Beide staan onder de EUPL-1.2, dezelfde familie open licenties die de
hackathon vraagt, en ze zijn verenigbaar met de Apache-2.0 van onze eigen code zolang we ze
onveranderd laten.

## Wat we niet gebruiken

Geen Rijkshuisstijl, geen Rijkslogo, geen logo of naam van een echte gemeente. Geen CDN en geen
lettertypen van internet: het themabestand vraagt om Noto Sans, Noto Serif en Noto Sans Mono en
valt terug op de systeemletters als die er niet zijn.

## Niet aanpassen

De bestanden in deze map blijven zoals ze zijn, zodat ze bij te werken zijn met een nieuwe
`npm pack`. Onze eigen aanpassingen staan in `static/thema-nlds.css`, en de opmaak van de twee
stijlvarianten in `static/variant.css`.

## Welke NLDS-onderdelen indeling C gebruikt

Indeling C is het hoofdscherm geworden: `static/index.html`, met de opmaak in
`static/variant-c.css` en het gedrag in `static/variant-c.js`. Het laadt de twee bestanden
hierboven en daarnaast alleen `static/variant-c.css` (niet `thema-nlds.css`, want dat heeft een
donkere stand en het hoofdscherm is altijd licht). De kleuren gaan via de design tokens naar de componenten.

| Onderdeel op het scherm | NLDS-component (klasse uit de Utrecht-bibliotheek) |
|---|---|
| Knoppen: Volgende vraag, Vergelijk met…, Exporteren, Sluiten, de paarse uitlegknop | Button: `utrecht-button`, met `--primary-action`, `--secondary-action` en `--subtle` |
| Vraag overslaan, Waarom dit niveau?, de eis-nummers in de uitleg | Link Button: `utrecht-link-button` |
| De vraag met keuzerondjes | Fieldset met legenda (`utrecht-form-fieldset`), Form Field (`utrecht-form-field--radio`), Radio Button (`utrecht-radio-button`), Form Label (`utrecht-form-label`) |
| Tekstveld en zoekveld | Textbox: `utrecht-textbox`, met een zichtbaar label (`utrecht-form-label`) en de toelichting als `utrecht-form-field-description` |
| Keuzelijsten: testaankoop, dimensie, andere aankoop | Select: `utrecht-select` |
| Vorige · 1 2 3 · Volgende onder de lijst | Pagination: `utrecht-pagination`, met `__relative-link` en `__page-link` (hier op knoppen, omdat bladeren geen nieuwe pagina laadt) |
| Het zijpaneel met een eis, de niveau-uitleg, de modeluitleg en de vergelijking | Drawer: `utrecht-drawer--inline-end` op een `dialog` |
| Het SEAL-niveau in de contextbalk, 'Wettelijk', de lijst waar een eis in staat | Data Badge: `utrecht-data-badge` |
| 'Naar de inhoud' voor toetsenbordgebruikers | Skip Link: `utrecht-skip-link` |
| Links naar een bron (in de bronregel van een eis en bij de schaal) | Link: `utrecht-link` |
| Lettertype, tekstkleur en achtergrond van de pagina | Document: `utrecht-document` |

Zelf gebouwd, omdat NLDS er geen vaste component voor heeft of omdat het bij ons ontwerp hoort
(alles in `static/variant-c.css`):

- **Tabbladen** (In het bestek, Zelf regelen, Controleren, Weggelaten). Tabs heeft bij NLDS de
  status 'Community' en zit niet in de Utrecht-CSS. Eigen opmaak, met het gewone toetsenbordpatroon
  voor tabbladen (pijltjes, Home, End).
- **De drie getallen met de balk** (REGEL BEPAALT), de **contextbalk** en de **kopbalk**.
- **De compacte vraagregels** met vinkje, antwoord en 'Wijzigen'.
- **De regels in de eisenlijst** (vaste hoogte, openen het zijpaneel) en het **exportmenu**.
- **De drie materiaallabels**: oker 'jij vult in', blauw 'regel bepaalt', paars 'model legt uit'.

Gevolgde richtlijnen van nldesignsystem.nl: een zichtbaar label bij elk veld (een placeholder
vervangt het label niet), de vraag als legenda van de groep keuzerondjes, echte `button`-elementen,
een zichtbare focusrand, klikvlakken van minstens 44 bij 44 pixels (ook de paginanummers; bij
een link in een lopende regel is het klikvlak 44 hoog, de tekst zelf niet), en niets dat alleen
met kleur wordt gezegd.

## Iconen

Voor `static/index.html` en `static/variant-c.js` geldt hetzelfde als hieronder; daar komen
een kruisje (sluiten) en een pijl naar links bij.


De iconen in `static/variant-a.html`, `static/variant-b.html` en `static/variant.js` (document,
zoeken, filter, help, doel, tekstballon, potlood, vinkje, pijlen, downloaden, afdrukken,
vergelijken) zijn zelf getekend als inline SVG: een paar lijnen en cirkels op een raster van
24 bij 24. Ze komen niet uit een iconenset en vallen onder dezelfde licentie als de rest van
onze code. Er wordt niets van internet geladen.
