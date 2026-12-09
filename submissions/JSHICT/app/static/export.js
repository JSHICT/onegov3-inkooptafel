/* Inkooptafel — de uitkomst als Markdown.
 *
 * Eén pure functie: uitkomst (de vorm die motor/uitkomst.py teruggeeft) in, tekst uit.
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
   * regels/begrippen.yaml en reist mee in de uitkomst zelf, onder 'naslag'. Dat geldt voor
   * de uitkomst uit de server en voor de JSON-bestanden in uitkomsten/, dus het scherm en
   * de documenten laten hetzelfde zien. Werkt het scherm zonder server, dan is er geen
   * naslag en blijven die twee paragrafen gewoon weg; de rest van het document is dan
   * ongewijzigd. */
  function naslagVan(data) {
    return data.naslag || {};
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

  // De laagste SEAL-stap waarop een eis geldt. SVB-profiel A hoort bij SEAL-2, B bij SEAL-3
  // en C bij SEAL-4 (indicatieve koppeling uit de SVB-handreiking).
  const VANAF = { A: 'SEAL-2', B: 'SEAL-3', C: 'SEAL-4' };

  function opsomming(woorden) {
    if (woorden.length < 2) return woorden.join('');
    return woorden.slice(0, -1).join(', ') + ' en ' + woorden[woorden.length - 1];
  }

  /* De bron van een eis, leesbaar. In de bibliotheek staat een kort label, zoals
   * 'EU | SOV-3 / SOV-6 | SEAL-2 basis': de bron, de plek in de bron en de zwaarte. Dit maakt
   * er 'European Cloud Sovereignty Framework (EU)', 'doelen SOV-3 en SOV-6' en 'geldt vanaf
   * SEAL-2' van. De volle naam en de link komen uit de naslag van de uitkomst. Alleen de
   * weergave verandert; de data niet. Eén plek, zodat scherm en document hetzelfde zeggen. */
  function bronLeesbaar(item, data) {
    const bron = item.bron || {};
    const vanaf = VANAF[item.profiel_svb] || null;
    const stukken = String(bron.label || '').split('|').map(function (s) { return s.trim(); })
      .filter(Boolean);
    if (!stukken.length) {
      return { naam: bron.naam || bron.id || 'onbekend', url: bron.url || null, rest: [],
        doelenGenoemd: false, vanaf: vanaf };
    }
    const kort = stukken[0];
    const bekend = (naslagVan(data || {}).bronnen || []).filter(function (b) { return b.label === kort; })[0];
    let naam = kort;
    if (bekend && bekend.naam && !/^geen volledige naam/.test(bekend.naam) && kort.length <= 10) {
      // 'Cyberbeveiligingswet (Cbw, Dutch implementation of NIS2)' -> 'Cyberbeveiligingswet (Cbw/Cbb)'
      naam = bekend.naam.split(' (')[0].trim() + ' (' + kort + ')';
    }
    const rest = [];
    let doelenGenoemd = false;
    stukken.slice(1).forEach(function (stuk) {
      const doelen = stuk.match(/SOV-\d+/g);
      if (doelen && /^SOV-\d+(\s*\/\s*SOV-\d+)*$/.test(stuk)) {
        rest.push((doelen.length > 1 ? 'doelen ' : 'doel ') + opsomming(doelen));
        doelenGenoemd = true;
      } else if (/^(SEAL-[\d/]+\s+)?(basis|versterkt|maximaal)$/.test(stuk) && vanaf) {
        // 'SEAL-2 basis', 'versterkt': dat is het profiel (A basis, B versterkt, C maximaal),
        // en dat staat verderop al als 'geldt vanaf SEAL-…'. Niet twee keer zeggen.
      } else {
        rest.push(stuk);
      }
    });
    return { naam: naam, url: bekend ? bekend.url : null, rest: rest, doelenGenoemd: doelenGenoemd,
      vanaf: vanaf };
  }

  // Wat één aanroep van het model kostte, in gewone eenheden: '3,1 s · 0,41 Wh · 0,052 g CO₂e'.
  // Geen meting: een lege tekst, en dan laat de aanroeper de regel weg.
  function impactZin(impact) {
    if (!impact) return '';
    const nl = (x, cijfers) => Number(x).toLocaleString('nl-NL', { maximumSignificantDigits: cijfers });
    const delen = [];
    const tijd = (ms) => (ms < 1000 ? Math.round(ms) + ' ms'
      : (ms / 1000).toLocaleString('nl-NL', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' s');
    // duur: hoe lang de aanroep duurde; rekentijd: hoe lang het model zelf rekende.
    if (typeof impact.duur_ms === 'number' && impact.duur_ms >= 1) delen.push(tijd(impact.duur_ms));
    if (typeof impact.rekentijd_ms === 'number') delen.push('rekentijd ' + tijd(impact.rekentijd_ms));
    if (typeof impact.energie_wh === 'number') delen.push(nl(impact.energie_wh, 2) + ' Wh');
    if (typeof impact.co2_gram === 'number') delen.push(nl(impact.co2_gram, 2) + ' g CO₂e');
    if (delen.length && impact.bron) delen.push('bron: ' + impact.bron);
    return delen.join(' · ');
  }

  function bronRegel(item, data) {
    if (!item.bron) return 'Bron: onbekend';
    const b = bronLeesbaar(item, data);
    return 'Bron: ' + [b.naam].concat(b.rest, b.vanaf ? ['geldt vanaf ' + b.vanaf] : []).join(' · ');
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

  /* De kruisverwijzing van een eis (regels/kruisverwijzing.yaml, door de motor bij de eis
   * gezet): op welk artikel van GIBIT 2025 of welke eis uit de VNG-handreiking hij aansluit,
   * met het citaat, en welke SOV-doelen in het SVB-label staan. Eén plek voor de woorden,
   * zodat het scherm en het document hetzelfde zeggen. Geen kruisverwijzing: null, en dan
   * toont niemand iets (geen lege kop, geen 'geen koppeling'). */
  function kortDocument(document) {
    // 'GIBIT 2025, Artikelen (VNG Realisatie, 12 februari 2026)' -> 'GIBIT 2025, Artikelen'
    return String(document || '').split('(')[0].trim().replace(/,\s*$/, '');
  }

  function sovHerkomst(herkomst) {
    if (!herkomst) return '';
    if (/^source_label/.test(herkomst)) return 'uit het SVB-label, volgens het EU Cloud Sovereignty Framework';
    return herkomst;
  }

  function kruisverwijzingVan(item) {
    const kv = item && item.kruisverwijzing;
    if (!kv) return null;
    const koppelingen = (kv.koppelingen || []).map((k) => ({
      tekst: 'Sluit aan op: ' + kortDocument(k.document) + ' · ' + k.plaats +
        (k.dekking ? ' — ' + k.dekking : ''),
      document: k.document,
      citaat: k.citaat,
      url: k.url,
      dekking: k.dekking
    }));
    const sov = (kv.sov || []).length
      ? 'SOV-doel: ' + kv.sov.join(', ') + (kv.sov_herkomst ? ' (' + sovHerkomst(kv.sov_herkomst) + ')' : '')
      : null;
    if (!koppelingen.length && !sov) return null;
    return { koppelingen: koppelingen, sov: sov };
  }

  // Voor de korte lijsten (weggelaten, controleren, actielijst): ingesprongen regels.
  function kruisverwijzingKort(item) {
    const kv = kruisverwijzingVan(item);
    if (!kv) return [];
    const uit = [];
    kv.koppelingen.forEach((k) => {
      uit.push('  ' + k.tekst + (k.url ? ' (<' + k.url + '>)' : '') + '  ');
      uit.push('  Citaat: “' + k.citaat + '”  ');
    });
    if (kv.sov) uit.push('  ' + kv.sov + '  ');
    return uit;
  }

  // Een Markdown-regel mag niet eindigen op de twee spaties van een harde regelbreuk als er
  // niets meer volgt.
  function zonderHardeBreuk(regels) {
    if (regels.length) regels[regels.length - 1] = regels[regels.length - 1].replace(/\s+$/, '');
    return regels;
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

  // Eén eis in een korte lijst: titel, reden, eventuele extra regels en de kruisverwijzing.
  function kortItem(r, item, reden, extra) {
    r.push('- **' + item.id + ' — ' + item.titel + '**  ');
    const betekent = item.betekent_voor_u ? ['  ' + BETEKENT + ' ' + item.betekent_voor_u + '  '] : [];
    r.push.apply(r, zonderHardeBreuk(betekent.concat(['  ' + reden + '  '], extra || [], kruisverwijzingKort(item))));
  }

  /* Wat een eis voor de inkoper betekent, in gewone taal: het veld 'betekent_voor_u' dat de
   * regels bij een eis kunnen zetten. Staat direct onder de titel van de eis. Heeft een eis
   * het veld niet, dan staat er niets en verandert het document niet. */
  const BETEKENT = 'Dit betekent voor u:';

  /* Het IBD-proces (blok 'ibd' in de uitkomst, alleen als de inkoper er een koos), als regels
   * Markdown: een kop, de regels, en als laatste regel de bron met de naamsvermelding. De
   * afdrukversie (afdruk.js) gebruikt dezelfde regels. Geen blok: geen regels. */
  function ibdRegels(ibd) {
    if (!ibd || !ibd.bron) return [];
    const b = ibd.bron;
    const r = ['## Proces volgens de IBD (ter informatie)', ''];
    const p = ibd.proces;
    if (p) {
      r.push('- **Proces:** ' + p.nr + '. ' + p.proces + ' (' + p.domein + ')');
      r.push('- **Scores van de IBD:** B ' + p.B.score + ', I ' + p.I.score + ', V ' + p.V.score +
        ', RPO ' + p.RPO.score + ', RTO ' + p.RTO.score + ' (1 zeer laag tot 5 zeer hoog)');
      r.push('- **Uitval (RTO):** ' + p.RTO.tekst);
      if (ibd.melding) r.push('- ' + ibd.melding);
    } else {
      r.push('- **Proces:** staat niet in de lijst van de IBD.');
    }
    r.push('- Het niveau verandert hier niet door. Alleen als uw gemeente het proces formeel als kritiek ' +
      'heeft aangewezen, en u dat in de toets invult, telt het mee.');
    r.push('');
    r.push('Bron: ' + b.uitgever + ', "' + b.naam + '", versie ' + b.versie + '. ' + b.uitleg +
      ' Naamsvermelding: "' + b.naamsvermelding + '", licentie ' + b.licentie + ' (' + b.licentie_url + ').');
    r.push('');
    return r;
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
    // Koos de inkoper zelf een lager niveau dan de toets aangeeft, dan staat de waarschuwing
    // van de motor bovenaan, vóór al het andere. De tekst komt uit regels/niveau.yaml.
    if (niveau.waarschuwing) {
      r.push('> **Let op:** ' + niveau.waarschuwing);
      r.push('');
    }
    r.push('## Hoe het niveau tot stand kwam');
    r.push('');
    r.push(niveau.redenering || 'Nog in te vullen.');
    const profiel = data.profiel || {};
    // Geen 'Profiel: proceskritikaliteit kern, beschikbaarheid 3, …' meer: de motor levert
    // de redenen als gewone zinnen (profiel.redenen). De korte technische vorm staat in de
    // bijlage onderaan.
    const redenen = profiel.redenen || [];
    if (redenen.length) {
      r.push('');
      r.push('Wat de classificatietoets over uw aankoop zegt:');
      r.push('');
      redenen.forEach((reden) => r.push('- ' + leesbareReden(reden)));
      r.push('');
      r.push('Bij beschikbaarheid en integriteit telt de hoogste score van alle vragen; er wordt ' +
        'niet opgeteld of gemiddeld. Vertrouwelijkheid heeft drie standen: openbaar, ' +
        'vertrouwelijk of geheim. Achterin, onder Begrippen, staat waar die toets staat.');
    }
    r.push('');
    // Het IBD-proces: alleen als de inkoper er een koos. Ter informatie; het niveau verandert niet.
    ibdRegels(data.ibd).forEach((regel) => r.push(regel));
    // De DACC-indicatie: een eigen voorstel van het team, informatief. Het niveau hierboven
    // komt uit de SVB-profielen en verandert er niet door.
    const dacc = data.dacc;
    if (dacc) {
      const regelsNiveau = niveau.indicatief || niveau.seal || 'onbekend';
      r.push('## DACC-indicatie (eigen voorstel, informatief)');
      r.push('');
      r.push('- K (kritikaliteit van het proces): ' + (dacc.uitleg_k || dacc.k || 'niet te bepalen'));
      r.push('- D (classificatie van de gegevens): ' + (dacc.uitleg_d || dacc.d || 'niet te bepalen'));
      r.push('- Indicatie: ' + (dacc.seal
        ? dacc.k + ' en ' + dacc.d + ' geven ' + dacc.seal + '. Het niveau uit de regels is ' + regelsNiveau + '.'
        : 'niet te bepalen. Het niveau uit de regels is ' + regelsNiveau + '.'));
      r.push('- Verschil: ' + (dacc.verschil || (dacc.seal ? 'geen.' : 'niet te bepalen.')));
      r.push('');
      r.push('Dit is een ' + (dacc.status || 'eigen voorstel') + '. Het team heeft de klassen en de tabel ' +
        'zelf bedacht, omdat de definities van het DACC niet beschikbaar zijn. De indicatie beslist niets: ' +
        'het niveau komt uit de SVB-profielen.');
      r.push('');
    }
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
        if (eis.betekent_voor_u) {
          r.push('**' + BETEKENT + '** ' + eis.betekent_voor_u);
          r.push('');
        }
        r.push(eis.tekst || '');
        r.push('');
        // 'Type' was verwarrend: in de bibliotheek is het veld type bij elke eis 'eis'.
        // Dit is de normatieve status, dus wat voor soort eis het is.
        r.push('- Soort eis: ' + (eis.status || 'onbekend') +
          (eis.status === 'wettelijk' ? ' (wettelijke eis, valt niet weg door scope)' : ''));
        r.push('- ' + bronRegel(eis, data));
        const sovInBron = bronLeesbaar(eis, data).doelenGenoemd;
        const kv = kruisverwijzingVan(eis);
        if (kv) {
          kv.koppelingen.forEach((k) => {
            r.push('- ' + k.tekst + (k.url ? '  ' : ''));
            if (k.url) r.push('  <' + k.url + '>');
            r.push('');
            r.push('  > ' + k.citaat);
            r.push('');
          });
          // Staan de SOV-doelen al in de bronregel, dan hoeven ze er niet nog eens onder.
          if (kv.sov && !sovInBron) r.push('- ' + kv.sov);
        }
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
    doorNiveau.forEach((w) => kortItem(r, w, w.reden || ''));
    if (doorNiveau.length) r.push('');

    r.push('### Door uw aankoop (' + doorScope.length + ')');
    r.push('');
    r.push(doorScope.length
      ? 'Deze ' + doorScope.length + ' eisen gaan niet over wat u koopt: ze gaan bijvoorbeeld ' +
        'over cloud, AI of bijzondere gegevens die hier niet aan de orde zijn. Per eis staat ' +
        'welk antwoord hem laat wegvallen.'
      : 'Geen. Er is geen eis die wegvalt door wat u koopt.');
    r.push('');
    doorScope.forEach((w) => kortItem(r, w, w.reden || ''));
    if (doorScope.length) r.push('');

    if (rest.length) {
      r.push('### Anders weggelaten (' + rest.length + ')');
      r.push('');
      rest.forEach((w) => kortItem(r, w, (w.reden || '') + (w.soort ? ' _(' + w.soort + ')_' : '')));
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
      const extra = [];
      (c.open_vragen || []).forEach((vlag) => {
        const v = vragen[vlag];
        if (v && v.vraag) {
          extra.push('  Openstaande vraag: *' + v.vraag + '*  ');
          if (open.indexOf(vlag) === -1) open.push(vlag);
        }
      });
      kortItem(r, c, c.reden || '', extra);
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
    actielijst.forEach((a) => kortItem(r, a, a.reden || ''));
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
      r.push('Bij elke eis staat een bronregel: eerst de bron, dan de plek in die bron en ' +
        'vanaf welk niveau de eis geldt. Dit zijn de bronnen die in dit document voorkomen.');
      r.push('');
      bronnen.forEach((b) => {
        r.push('- **' + b.label + '** — ' + (b.naam || 'onbekend') + '  ');
        r.push('  ' + (b.functie || '') + '  ');
        if (b.url) r.push('  <' + b.url + '>' + (b.let_op ? '  ' : ''));
        else r.push('  Van deze bron is in dit project geen vaste link vastgelegd.' +
          (b.let_op ? '  ' : ''));
        if (b.let_op) r.push('  Let op: ' + b.let_op);
      });
      r.push('');
    }

    // De technische vorm, voor wie de regels wil nalopen. Op het scherm staat dit niet; in het
    // document wel, maar achteraan, zodat de tekst erboven gewone taal blijft.
    const tech = [];
    if (niveau.redenering_technisch) tech.push('- Niveau: `' + niveau.redenering_technisch + '`');
    if (profiel.proceskritikaliteit) {
      const waarde = (x) => (x === null || x === undefined || x === '' ? 'onbekend' : x);
      tech.push('- Profiel: `proceskritikaliteit ' + profiel.proceskritikaliteit + ' · B ' +
        waarde(profiel.B) + ' · I ' + waarde(profiel.I) + ' · V ' + waarde(profiel.V) + '`');
    }
    (profiel.redenen_technisch || []).forEach((regel) => tech.push('- Profielregel: `' + regel + '`'));
    // Antwoorden die de inkoper overnam uit een voorstel van het model. Het scherm geeft dit
    // mee (veld 'voorstel'); de motor weet er niets van en rekent er niet anders door.
    const voorstel = data.voorstel || null;
    const overgenomenIds = (voorstel && voorstel.overgenomen) || [];
    const viaVoorstel = (id) => (overgenomenIds.indexOf(id) >= 0 ? ' (voorgesteld door het model, overgenomen)' : '');
    const antwoorden = data.antwoorden || {};
    const toets = Object.keys(antwoorden);
    if (toets.length) {
      tech.push('- Antwoorden uit de classificatietoets (herkomst: data/toets.yaml): ' +
        toets.map((k) => '`' + k + ' = ' + antwoorden[k] + '`' + viaVoorstel(k)).join(', '));
    }
    const scopeHerkomst = data.scope_herkomst || {};
    const scopeWaarde = (x) => (x === true ? 'ja' : x === false ? 'nee' : 'weet ik niet');
    Object.keys(data.scope || {}).forEach((vlag) => {
      const herkomst = scopeHerkomst[vlag];
      tech.push('- `' + vlag + ' = ' + scopeWaarde(data.scope[vlag]) + '` (herkomst: ' +
        (herkomst === 'antwoord' || !herkomst
          ? 'antwoord op de vragenboom, regels/vlaggen.yaml'
          : herkomst.replace(/\.$/, '')) + ')' + viaVoorstel(vlag));
    });
    if (voorstel && (voorstel.aantal || overgenomenIds.length)) {
      const impact = impactZin(voorstel.impact);
      tech.push('- Voorstellen van het model: ' + voorstel.aantal +
        (voorstel.aantal === 1 ? ' voorstel' : ' voorstellen') + ' uit één aanroep' +
        (voorstel.model ? ' van `' + voorstel.model + '`' : '') +
        (voorstel.aanbieder ? ' via ' + voorstel.aanbieder : '') +
        (impact ? ' · ' + impact : '') + '. Overgenomen: ' + overgenomenIds.length +
        '. Een voorstel telt pas mee nadat de inkoper het heeft overgenomen.');
    }
    if (tech.length) {
      r.push('## Bijlage: technische onderbouwing');
      r.push('');
      r.push('Dezelfde redenering als hierboven, in de korte vorm waarin de regels haar vastleggen. ' +
        'Voor wie de uitkomst wil nalopen in de regelbestanden.');
      r.push('');
      tech.forEach((regel) => r.push(regel));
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

  const api = {
    maakMarkdown: maakMarkdown,
    DIMENSIES: DIMENSIES,
    dimensiesVan: dimensiesVan,
    kruisverwijzingVan: kruisverwijzingVan,
    bronLeesbaar: bronLeesbaar,
    impactZin: impactZin,
    ibdRegels: ibdRegels,
    VANAF: VANAF
  };

  global.Export = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
