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

## Iconen

De iconen in `static/variant-a.html`, `static/variant-b.html` en `static/variant.js` (document,
zoeken, filter, help, doel, tekstballon, potlood, vinkje, pijlen, downloaden, afdrukken,
vergelijken) zijn zelf getekend als inline SVG: een paar lijnen en cirkels op een raster van
24 bij 24. Ze komen niet uit een iconenset en vallen onder dezelfde licentie als de rest van
onze code. Er wordt niets van internet geladen.
