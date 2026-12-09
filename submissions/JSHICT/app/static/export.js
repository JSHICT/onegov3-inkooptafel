/* Inkooptafel — de uitkomst als Markdown.
 *
 * Eén pure functie: uitkomst (de vorm uit docs/MOTOR-EN-AI.md, paragraaf 4) in, tekst uit.
 * Niets in deze functie beslist iets; ze schrijft alleen op wat de regels hebben bepaald.
 *
 * Werkt in de browser (window.Export) en in Node (module.exports), zodat dezelfde tekst
 * gecontroleerd kan worden zonder de knop in te drukken.
 */

(function (global) {
  'use strict';

  const DIMENSIES = [
    { id: 'data', label: 'Data' },
    { id: 'operationeel', label: 'Operationeel' },
    { id: 'technologisch', label: 'Technologisch' }
  ];

  function dimensiesVan(eisen) {
    const bekend = DIMENSIES.filter((d) => eisen.some((e) => e.dimensie === d.id));
    const overig = [];
    eisen.forEach((e) => {
      const id = e.dimensie || 'overig';
      if (!bekend.some((d) => d.id === id) && !overig.some((d) => d.id === id)) {
        overig.push({ id: id, label: id.charAt(0).toUpperCase() + id.slice(1) });
      }
    });
    return bekend.concat(overig);
  }

  function bronRegel(item) {
    if (!item.bron) return 'bron: onbekend';
    const label = item.bron.label || item.bron.id || 'onbekend';
    return 'bron: ' + label;
  }

  function maakMarkdown(data) {
    const r = [];
    const aanschaf = data.aanschaf || {};
    const niveau = data.niveau || {};
    const t = data.tellers || {};
    const meta = data.meta || {};

    if (meta.voorbeeld) {
      r.push('> **Voorbeelddata, nog niet berekend door de motor.**');
      if (meta.waarschuwing) {
        // De waarschuwing begint vaak met dezelfde zin; die staat hierboven al.
        const rest = meta.waarschuwing
          .replace(/^Voorbeelddata, nog niet berekend door de motor\.\s*/, '')
          .trim();
        if (rest) r.push('> ' + rest);
      }
      r.push('');
    }

    r.push('# Eisen voor digitale autonomie — ' + (aanschaf.kort || 'inkoop'));
    r.push('');
    r.push('- Aanschaf: ' + (aanschaf.omschrijving || 'nog in te vullen'));
    r.push('- Organisatie: ' + (aanschaf.organisatie || 'nog in te vullen'));
    r.push('- Niveau: ' + (niveau.seal || 'nog in te vullen') +
      ' (' + (niveau.herkomst || 'herkomst onbekend') + ')');
    r.push('');
    r.push('## Hoe het niveau tot stand kwam');
    r.push('');
    r.push(niveau.redenering || 'Nog in te vullen.');
    const profiel = data.profiel || {};
    if (profiel.proceskritikaliteit) {
      r.push('');
      // B en I zijn niet altijd bepaald; dan hoort er geen 'Bnull' te staan.
      const gegeven = (x) => x !== null && x !== undefined && x !== '';
      const scores = [];
      scores.push('beschikbaarheid ' + (gegeven(profiel.B) ? profiel.B : 'nog niet bepaald'));
      scores.push('integriteit ' + (gegeven(profiel.I) ? profiel.I : 'nog niet bepaald'));
      scores.push('vertrouwelijkheid ' + (gegeven(profiel.V) ? profiel.V : 'nog niet bepaald'));
      r.push('Profiel: proceskritikaliteit ' + profiel.proceskritikaliteit + ', ' +
        scores.join(', ') + '.');
      (profiel.redenen || []).forEach((reden) => r.push('- ' + reden));
    }
    r.push('');
    r.push('## Samenvatting');
    r.push('');
    r.push('| | Aantal |');
    r.push('|---|---|');
    r.push('| Van toepassing | ' + (t.eisen || 0) + ' |');
    r.push('| Weggelaten | ' + (t.weggelaten || 0) + ' |');
    r.push('| Te controleren | ' + (t.controleren || 0) + ' |');
    r.push('| Wat u zelf regelt | ' + (t.actielijst || 0) + ' |');
    r.push('| Bibliotheek | ' + (t.bibliotheek || 0) + ' |');
    r.push('');

    const eisen = data.eisen || [];
    r.push('## Eisen die van toepassing zijn');
    r.push('');
    r.push('Deze eisen gaan mee in het bestek: ze vragen iets van de leverancier. ' +
      'Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past.');
    r.push('');
    if (!eisen.length) {
      r.push('Geen.');
      r.push('');
    }
    dimensiesVan(eisen).forEach((dim) => {
      const vanDim = eisen.filter((e) => (e.dimensie || 'overig') === dim.id);
      if (!vanDim.length) return;
      r.push('### ' + dim.label + ' (' + vanDim.length + ')');
      r.push('');
      vanDim.forEach((eis) => {
        r.push('#### ' + eis.id + ' — ' + eis.titel);
        r.push('');
        r.push(eis.tekst || '');
        r.push('');
        // 'Type' was verwarrend: in de bibliotheek is het veld type bij elke eis 'eis'.
        // Dit is de normatieve status, dus wat voor soort eis het is.
        r.push('- Soort eis: ' + (eis.status || 'onbekend') +
          (eis.status === 'wettelijk' ? ' (wettelijke eis, valt niet weg door scope)' : ''));
        r.push('- ' + bronRegel(eis));
        if (eis.spoor && eis.spoor.length) r.push('- Spoor: ' + eis.spoor.join(' · '));
        r.push('');
      });
    });

    r.push('## Weggelaten, en waarom');
    r.push('');
    r.push('Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Achter elke reden ' +
      'staat waardoor hij wegvalt: door het SEAL-niveau, of doordat hij niet over deze ' +
      'aankoop gaat.');
    r.push('');
    const SOORT = {
      niveau: 'valt weg door het niveau',
      scope: 'gaat niet over deze aankoop'
    };
    const weggelaten = data.weggelaten || [];
    if (!weggelaten.length) r.push('Geen.');
    weggelaten.forEach((w) => {
      r.push('- **' + w.id + ' — ' + w.titel + '**  ');
      r.push('  ' + (w.reden || '') + (w.soort ? ' _(' + (SOORT[w.soort] || w.soort) + ')_' : ''));
    });
    r.push('');

    r.push('## Controleren');
    r.push('');
    r.push('Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. ' +
      'Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.');
    r.push('');
    const controleren = data.controleren || [];
    if (!controleren.length) r.push('Geen.');
    controleren.forEach((c) => {
      r.push('- **' + c.id + ' — ' + c.titel + '**  ');
      r.push('  ' + (c.reden || ''));
    });
    r.push('');

    r.push('## Wat u zelf regelt');
    r.push('');
    r.push('Deze eisen gaan over uw eigen organisatie, niet over de leverancier. Ze horen ' +
      'niet in het bestek, maar wel op uw actielijst.');
    r.push('');
    const actielijst = data.actielijst || [];
    if (!actielijst.length) r.push('Geen.');
    actielijst.forEach((a) => {
      r.push('- **' + a.id + ' — ' + a.titel + '**  ');
      r.push('  ' + (a.reden || ''));
    });
    r.push('');

    r.push('---');
    r.push('');
    r.push('Bibliotheek: ' + (meta.bibliotheek || 'onbekend') + '.');
    // Meestal een datum, maar een script kan er ook iets anders in zetten; dan leest
    // 'Gegenereerd op: gegenereerd met maak.py' krom.
    const wanneer = meta.gegenereerd_op || 'onbekend';
    r.push(/^\d{4}-\d{2}-\d{2}/.test(wanneer)
      ? 'Gegenereerd op: ' + wanneer + '.'
      : 'Gegenereerd: ' + wanneer + '.');
    r.push('Gemaakt met regels uit submissions/JSHICT/regels; geen eis is door een taalmodel gekozen.');
    r.push('');

    return r.join('\n');
  }

  const api = { maakMarkdown: maakMarkdown, DIMENSIES: DIMENSIES, dimensiesVan: dimensiesVan };

  global.Export = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
