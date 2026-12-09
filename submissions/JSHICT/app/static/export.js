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

  /* De uitleg achterin (begrippen, bronnen, de zinnen boven de actielijst) staat in
   * regels/begrippen.yaml. uitkomsten/maak.py zet hem in het JSON-bestand, dus daar reist
   * hij mee. Het scherm krijgt zijn uitkomst van de server en heeft hem dan niet; daarom
   * haalt deze code hem in de browser één keer op uit static/naslag.json, dat maak.py
   * ernaast schrijft. Lukt dat niet, dan blijven de twee paragrafen gewoon weg en is de
   * rest van het document ongewijzigd. In Node gebeurt dit niet: daar zit hij in de data. */
  let naslagVooraf = null;
  if (typeof window !== 'undefined' && typeof window.fetch === 'function') {
    window.fetch('naslag.json')
      .then((a) => (a.ok ? a.json() : null))
      .then((j) => { naslagVooraf = j; })
      .catch(() => { naslagVooraf = null; });
  }

  function naslagVan(data) {
    return data.naslag || naslagVooraf || {};
  }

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
    if (!item.bron) return 'Bron: onbekend';
    const label = item.bron.label || item.bron.id || 'onbekend';
    return 'Bron: ' + label;
  }

  /* 'B 3: bepaald door B1, B3, B4' zegt een inkoper niets: B is een letter, 3 van hoeveel,
   * en B1 is een vraagnummer dat nergens in het document staat. Dit maakt er een zin van.
   * Past het patroon niet, dan blijft de tekst staan zoals hij is. */
  function leesbareReden(reden) {
    let uit = String(reden)
      .replace(/^B (\d)\b/, 'Beschikbaarheid $1 op een schaal van 1 tot 5')
      .replace(/^I (\d)\b/, 'Integriteit $1 op een schaal van 1 tot 5')
      .replace(/^V (\S+)/, 'Vertrouwelijkheid $1');
    uit = uit.replace(/bepaald door ([A-Z]\d[^:]*)$/, function (heel, codes) {
      const woord = codes.indexOf(',') === -1 ? 'vraag' : 'de vragen';
      return 'bepaald door ' + woord + ' ' + codes + ' in de classificatietoets';
    });
    return uit;
  }

  /* De zin boven de actielijst hangt af van wat er over de aankoop bekend is. De zinnen
   * staan in regels/begrippen.yaml en reizen mee in de uitkomst (data.naslag); hier wordt
   * alleen de eerste gekozen waarvan alle voorwaarden kloppen. */
  function actielijstZin(data) {
    const standaard = 'Deze eisen gaan over uw eigen organisatie, niet over de leverancier. ' +
      'Ze horen niet in het bestek, maar wel op uw actielijst.';
    const zinnen = naslagVan(data).actielijst_zinnen || [];
    const scope = data.scope || {};
    for (let i = 0; i < zinnen.length; i++) {
      const wanneer = zinnen[i].wanneer || {};
      const klopt = Object.keys(wanneer).every((vlag) => scope[vlag] === wanneer[vlag]);
      if (klopt) return zinnen[i].zin;
    }
    return standaard;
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
      r.push('Beschikbaarheid en integriteit komen uit de classificatietoets ' +
        '(data/toets.yaml); de hoogste score van alle vragen telt. Vertrouwelijkheid heeft ' +
        'drie standen: openbaar, vertrouwelijk of geheim.');
      (profiel.redenen || []).forEach((reden) => r.push('- ' + leesbareReden(reden)));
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
      'Per eis staat eronder waar hij vandaan komt en waarom hij op uw aankoop past. ' +
      'Wat de woorden en de afkortingen betekenen, staat achterin onder Begrippen en Bronnen.');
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
    r.push('Deze eisen staan wel in de bibliotheek, maar niet in uw bestek. Dat heeft twee ' +
      'verschillende redenen, dus ze staan hieronder apart.');
    r.push('');
    const weggelaten = data.weggelaten || [];
    const doorNiveau = weggelaten.filter((w) => w.soort === 'niveau');
    const doorScope = weggelaten.filter((w) => w.soort === 'scope');
    const rest = weggelaten.filter((w) => w.soort !== 'niveau' && w.soort !== 'scope');
    const seal = niveau.seal || 'het gekozen niveau';

    r.push('### Door het niveau (' + doorNiveau.length + ')');
    r.push('');
    r.push(doorNiveau.length
      ? 'Deze ' + doorNiveau.length + ' eisen horen bij een hoger niveau dan ' + seal +
        '. Kiest u later een hoger niveau, dan komen ze alsnog in beeld.'
      : 'Geen. Op ' + seal + ' valt geen enkele eis af op het niveau.');
    r.push('');
    doorNiveau.forEach((w) => {
      r.push('- **' + w.id + ' — ' + w.titel + '**  ');
      r.push('  ' + (w.reden || ''));
    });
    if (doorNiveau.length) r.push('');

    r.push('### Door uw aankoop (' + doorScope.length + ')');
    r.push('');
    r.push(doorScope.length
      ? 'Deze ' + doorScope.length + ' eisen gaan niet over wat u koopt: ze gaan bijvoorbeeld ' +
        'over cloud, AI of bijzondere gegevens die hier niet aan de orde zijn. Per eis staat ' +
        'welk antwoord hem laat wegvallen.'
      : 'Geen. Er is geen eis die wegvalt door wat u koopt.');
    r.push('');
    doorScope.forEach((w) => {
      r.push('- **' + w.id + ' — ' + w.titel + '**  ');
      r.push('  ' + (w.reden || ''));
    });
    if (doorScope.length) r.push('');

    if (rest.length) {
      r.push('### Anders weggelaten (' + rest.length + ')');
      r.push('');
      rest.forEach((w) => {
        r.push('- **' + w.id + ' — ' + w.titel + '**  ');
        r.push('  ' + (w.reden || '') + (w.soort ? ' _(' + w.soort + ')_' : ''));
      });
      r.push('');
    }

    r.push('## Controleren');
    r.push('');
    r.push('Hier is een vraag nog niet beantwoord. Zolang dat zo is, blijft de eis staan. ' +
      'Beantwoord de vraag en reken opnieuw; dan gaat hij naar het bestek of valt hij weg.');
    r.push('');
    const controleren = data.controleren || [];
    if (!controleren.length) r.push('Geen.');
    // De vraagtekst zelf erbij, zodat de lezer weet wat hij moet uitzoeken.
    const vragen = {};
    (data.vragen || []).forEach((v) => { if (v.vlag) vragen[v.vlag] = v; });
    const open = [];
    controleren.forEach((c) => {
      r.push('- **' + c.id + ' — ' + c.titel + '**  ');
      r.push('  ' + (c.reden || '') + ((c.open_vragen || []).length ? '  ' : ''));
      (c.open_vragen || []).forEach((vlag) => {
        const v = vragen[vlag];
        if (v && v.vraag) {
          r.push('  Openstaande vraag: *' + v.vraag + '*');
          if (open.indexOf(vlag) === -1) open.push(vlag);
        }
      });
    });
    r.push('');
    if (open.length) {
      r.push(open.length === 1
        ? 'Het gaat om één vraag; die bepaalt ' + controleren.length + ' eisen:'
        : 'Het gaat om ' + open.length + ' vragen, samen goed voor ' + controleren.length +
          ' eisen:');
      r.push('');
      open.forEach((vlag) => {
        const v = vragen[vlag];
        r.push('- **' + v.vraag + '**  ');
        if (v.uitleg) r.push('  ' + v.uitleg);
      });
      r.push('');
    }

    r.push('## Wat u zelf regelt');
    r.push('');
    r.push(actielijstZin(data));
    r.push('');
    const actielijst = data.actielijst || [];
    if (!actielijst.length) r.push('Geen.');
    actielijst.forEach((a) => {
      r.push('- **' + a.id + ' — ' + a.titel + '**  ');
      r.push('  ' + (a.reden || ''));
    });
    r.push('');

    const naslag = naslagVan(data);
    const begrippen = naslag.begrippen || [];
    if (begrippen.length) {
      r.push('## Begrippen');
      r.push('');
      r.push('De woorden die in dit document voorkomen, in gewone taal. Achter elke uitleg ' +
        'staat waar hij vandaan komt.');
      r.push('');
      begrippen.forEach((b) => {
        r.push('- **' + b.term + '**  ');
        r.push('  ' + b.uitleg + (b.bron ? '  ' : ''));
        if (b.bron) r.push('  Bron: ' + b.bron);
      });
      r.push('');
    }

    // Alleen de bronnen die in dit document echt voorkomen; de legenda bevat ze allemaal.
    const gebruikt = {};
    ['eisen', 'weggelaten', 'controleren', 'actielijst'].forEach((lijst) => {
      (data[lijst] || []).forEach((eis) => {
        const label = ((eis.bron || {}).label || '').split('|')[0].trim();
        if (label) gebruikt[label] = true;
      });
    });
    const bronnen = (naslag.bronnen || []).filter((b) => gebruikt[b.label]);
    if (bronnen.length) {
      r.push('## Bronnen');
      r.push('');
      r.push('Bij elke eis staat een bronregel, zoals `BIO2 | 8.03.01 / 8.03.02 | basis`. ' +
        'Het eerste woord is de bron. Dit zijn de bronnen die in dit document voorkomen.');
      r.push('');
      bronnen.forEach((b) => {
        r.push('- **' + b.label + '** — ' + (b.naam || 'onbekend') + '  ');
        r.push('  ' + (b.functie || '') + '  ');
        if (b.url) r.push('  <' + b.url + '>' + (b.let_op ? '  ' : ''));
        else r.push('  Dit label staat niet in `data/sources.yaml`; er is dus geen vaste link.' +
          (b.let_op ? '  ' : ''));
        if (b.let_op) r.push('  Let op: ' + b.let_op);
      });
      r.push('');
    }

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
