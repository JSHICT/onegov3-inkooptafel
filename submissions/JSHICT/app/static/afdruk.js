/* Inkooptafel — het document voor afdrukken en bewaren als pdf.
 *
 * Dit is geen afdruk van het scherm. Het is een eigen document dat uit de uitkomst van de motor
 * wordt opgebouwd: een voorpagina en zeven genummerde hoofdstukken, met tabellen. Het beslist
 * niets en verzint niets: elke zin en elk getal komt uit de uitkomst. De opmaak staat in
 * afdruk.css (alleen voor papier).
 *
 * Gebruik: Afdruk.bouw(uitkomst, { vragen, voorstel, datum }) geeft één element terug.
 *   vragen   [{ vraag, antwoord, viaVoorstel }]  de vragen van het scherm met het antwoord
 *   voorstel wat voorstelVoorExport() geeft, of null
 *   datum    een Date; standaard vandaag
 *
 * Nodig vooraf: export.js (de bron en de aansluiting van een eis in gewone woorden).
 */

'use strict';

(function (global) {
  function el(naam, klas, tekst) {
    const e = document.createElement(naam);
    if (klas) e.className = klas;
    if (tekst !== undefined && tekst !== null) e.textContent = String(tekst);
    return e;
  }

  function meervoud(n, een, meer) {
    return n + ' ' + (n === 1 ? een : meer);
  }

  function datumVoluit(datum) {
    return datum.toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric' });
  }

  // Lange samengestelde woorden in een titel ('Incidentafhandelingsproces') passen niet in een
  // smalle kolom. De browser breekt Nederlands niet overal zelf af; daarom zetten we in woorden
  // van 20 letters of meer een zacht afbreekpunt vóór een bekend woorddeel. Er verandert geen
  // letter: het teken is onzichtbaar tot de regel daar breekt, en dan staat er een streepje.
  const WOORDDELEN = ['verantwoordelijk', 'afhankelijk', 'continuïteit', 'afhandeling', 'ondersteuning',
    'transparantie', 'beveiliging', 'maatregel', 'voorziening', 'strategie', 'controle', 'criteria',
    'beheer', 'beleid', 'proces', 'scenario', 'afspraken', 'informatie', 'concentratie'];
  function afbreekbaar(tekst) {
    return String(tekst).split(/(\s+)/).map((woord) => {
      if (woord.length < 20) return woord;
      let uit = woord;
      WOORDDELEN.forEach((deel) => {
        const plek = uit.toLowerCase().indexOf(deel, 4);
        if (plek > 3 && uit[plek - 1] !== '\u00ad' && uit[plek - 1] !== '-') {
          uit = uit.slice(0, plek) + '\u00ad' + uit.slice(plek);
        }
      });
      return uit;
    }).join('');
  }

  // De samenvatting op de voorpagina: vaste zinnen met de getallen en het niveau uit de uitkomst.
  function samenvatting(data) {
    const t = data.tellers || {};
    const n = data.niveau || {};
    const a = data.aanschaf || {};
    const zinnen = [];
    if (n.herkomst === 'eigen keuze') {
      zinnen.push(`Voor ${a.kort || 'deze aankoop'} geldt niveau ${n.seal}. Dat niveau heeft u zelf gekozen; ` +
        `de regels komen uit op ${n.indicatief}.`);
    } else {
      zinnen.push(`${a.kort || 'Deze aankoop'} komt volgens de regels uit op niveau ${n.seal || 'onbekend'}.`);
    }
    zinnen.push(`Van de ${t.bibliotheek} eisen in de bibliotheek neemt u er ${t.eisen} op in het bestek.`);
    zinnen.push(`${meervoud(t.actielijst, 'eis regelt', 'eisen regelt')} u zelf, binnen uw eigen organisatie.`);
    if (t.controleren) {
      zinnen.push(`${meervoud(t.controleren, 'eis moet', 'eisen moet')} u nog controleren, omdat een antwoord nog ontbreekt.`);
    }
    zinnen.push(`${meervoud(t.weggelaten, 'eis is', 'eisen zijn')} weggelaten; in hoofdstuk 6 staat bij elke groep waarom.`);
    return zinnen;
  }

  // Bron en aansluiting van één eis, als korte regels voor de laatste kolom.
  function bronRegels(item, data) {
    const regels = [];
    const bron = global.Export.bronLeesbaar(item, data);
    if (bron && bron.naam) regels.push([bron.naam].concat(bron.rest || []).join(' · '));
    const kv = global.Export.kruisverwijzingVan(item);
    if (kv) {
      kv.koppelingen.forEach((k) => regels.push(k.tekst));
    }
    return regels;
  }

  function eisenTabel(items, data, derde) {
    const tabel = el('table', 'afdruk-tabel');
    const kop = el('thead');
    const rij = el('tr');
    ['Eis', 'Titel', 'Dit betekent voor u', derde.kop].forEach((naam) => {
      const th = el('th', null, naam);
      th.scope = 'col';
      rij.append(th);
    });
    kop.append(rij);
    const lijf = el('tbody');
    items.forEach((item) => {
      const tr = el('tr');
      const nummer = el('td', 'afdruk-nummer', item.id);
      const titel = el('td', 'afdruk-titel', afbreekbaar(item.titel));
      if (item.status === 'wettelijk') titel.append(el('span', 'afdruk-merk', 'Wettelijk'));
      const betekent = el('td', null, item.betekent_voor_u || item.tekst || '');
      const laatste = el('td', 'afdruk-bron');
      derde.regels(item).forEach((regel) => laatste.append(el('p', null, regel)));
      tr.append(nummer, titel, betekent, laatste);
      lijf.append(tr);
    });
    tabel.append(kop, lijf);
    return tabel;
  }

  // Een hoofdstuk: de kop en de eerste alinea blijven bij elkaar en bij wat volgt.
  function hoofdstuk(nummer, titel, inleiding) {
    const sectie = el('section', 'afdruk-hoofdstuk');
    const kop = el('div', 'afdruk-kop');
    const h = el('h2');
    h.append(el('span', 'afdruk-hoofdstuknummer', nummer), document.createTextNode(' ' + titel));
    kop.append(h);
    if (inleiding) kop.append(el('p', 'afdruk-inleiding', inleiding));
    sectie.append(kop);
    return sectie;
  }

  function letOp(tekst) {
    const blok = el('p', 'afdruk-letop');
    blok.append(el('strong', null, 'Let op: '), document.createTextNode(tekst));
    return blok;
  }

  // Het logo boven aan de voorpagina, klein. De maat staat in sovra.css (.afdruk-merk).
  function merk() {
    const logo = document.createElement('img');
    logo.className = 'afdruk-merk';
    logo.src = 'merk/sovra-navy.png';
    logo.alt = 'SOVRA';
    return logo;
  }

  function voorpagina(data, datum) {
    const t = data.tellers || {};
    const n = data.niveau || {};
    const a = data.aanschaf || {};
    const meta = data.meta || {};
    const pagina = el('section', 'afdruk-voorpagina');
    pagina.append(merk());
    pagina.append(el('p', 'afdruk-soort', 'Advies voor de inkooptafel'));
    pagina.append(el('h1', null, 'Eisen voor digitale autonomie'));
    pagina.append(el('p', 'afdruk-aankoop', a.kort || data.naam || 'Aankoop'));
    const gegevens = el('dl', 'afdruk-gegevens');
    [['Organisatie', a.organisatie || 'nog in te vullen'], ['Datum', datumVoluit(datum)]].forEach(([naam, waarde]) => {
      gegevens.append(el('dt', null, naam), el('dd', null, waarde));
    });
    pagina.append(gegevens);

    const niveau = el('div', 'afdruk-niveau');
    niveau.append(el('p', 'afdruk-niveau-label', 'Soevereiniteitsniveau'),
      el('p', 'afdruk-niveau-waarde', n.seal || 'nog niet bepaald'),
      el('p', 'afdruk-niveau-herkomst', n.herkomst === 'eigen keuze'
        ? `Eigen keuze. De regels komen uit op ${n.indicatief}.`
        : 'Volgens de regels, uit de SVB-profielen.'));
    pagina.append(niveau);

    const aantallen = el('dl', 'afdruk-aantallen');
    [[t.eisen, 'in het bestek'], [t.actielijst, 'zelf regelen'], [t.controleren, 'nog controleren'],
      [t.weggelaten, 'weggelaten']].forEach(([getal, naam]) => {
      const vak = el('div');
      vak.append(el('dd', null, getal), el('dt', null, naam));
      aantallen.append(vak);
    });
    pagina.append(aantallen);

    pagina.append(el('h2', 'afdruk-samenvatting-kop', 'Samenvatting'));
    pagina.append(el('p', 'afdruk-samenvatting', samenvatting(data).join(' ')));
    if (n.waarschuwing) pagina.append(letOp(n.waarschuwing));

    const voet = el('div', 'afdruk-colofon');
    // De regels hebben geen versienummer. Staat er later een in de uitkomst, dan komt het hier.
    const versie = meta.regels_versie || meta.versie;
    voet.append(el('p', null, 'Gemaakt met SOVRA · ' +
      (versie ? 'regels versie ' + versie : 'regels en bibliotheek van ' + t.bibliotheek + ' eisen, stand van ' + datumVoluit(datum))));
    if (meta.let_op) voet.append(el('p', null, meta.let_op));
    pagina.append(voet);
    return pagina;
  }

  function hoofdstukAankoop(data, vragen) {
    const a = data.aanschaf || {};
    const h = hoofdstuk('1', 'Uw aankoop en uw antwoorden');
    h.append(el('h3', null, 'Wat u aanschaft'));
    h.append(el('p', null, a.omschrijving || 'Nog niet ingevuld.'));
    h.append(el('h3', null, 'Uw antwoorden'));
    const tabel = el('table', 'afdruk-tabel afdruk-antwoorden');
    const kop = el('thead');
    const rij = el('tr');
    ['Vraag', 'Antwoord'].forEach((naam) => { const th = el('th', null, naam); th.scope = 'col'; rij.append(th); });
    kop.append(rij);
    const lijf = el('tbody');
    let viaModel = 0;
    (vragen || []).forEach((v) => {
      const tr = el('tr');
      const antwoord = el('td', v.antwoord ? null : 'afdruk-open', v.antwoord || 'Nog niet beantwoord');
      if (v.viaVoorstel) { antwoord.append(el('sup', null, '*')); viaModel++; }
      tr.append(el('td', null, v.vraag), antwoord);
      lijf.append(tr);
    });
    tabel.append(kop, lijf);
    h.append(tabel);
    if (viaModel) {
      h.append(el('p', 'afdruk-noot', '* Dit antwoord is voorgesteld door het taalmodel en door u overgenomen. Zie hoofdstuk 7.'));
    }
    const redenen = (data.profiel && data.profiel.redenen) || [];
    if (redenen.length) {
      h.append(el('h3', null, 'Wat de classificatietoets over uw aankoop zegt'));
      const lijst = el('ul');
      redenen.forEach((r) => lijst.append(el('li', null, r)));
      h.append(lijst);
    }
    return h;
  }

  function hoofdstukNiveau(data) {
    const n = data.niveau || {};
    const d = data.dacc;
    const h = hoofdstuk('2', 'Het niveau en waarom');
    if (n.waarschuwing) h.append(letOp(n.waarschuwing));
    h.append(el('p', null, n.redenering || 'Het niveau is nog niet bepaald.'));
    // Het IBD-proces (als de inkoper er een koos), met de naamsvermelding. Dezelfde zinnen als in
    // de Markdown (ibdRegels in export.js): een kop, de regels, en de bron klein eronder.
    const ibd = global.Export.ibdRegels(data.ibd).filter((r) => r);
    if (ibd.length) {
      h.append(el('h3', null, ibd[0].replace(/^#+\s*/, '')));
      const lijst = el('ul');
      ibd.slice(1, -1).forEach((r) => lijst.append(el('li', null, r.replace(/^- /, '').replace(/\*\*/g, ''))));
      h.append(lijst);
      h.append(el('p', 'afdruk-noot', ibd[ibd.length - 1]));
    }
    if (d) {
      const status = String(d.status || 'eigen voorstel');
      h.append(el('h3', null, 'DACC-indicatie (' + status.split(',')[0] + ', informatief)'));
      h.append(el('p', null, d.seal
        ? `${d.k} en ${d.d} geven ${d.seal}. Het niveau uit de regels is ${n.indicatief || n.seal}.`
        : 'De DACC-indicatie is voor deze aankoop niet te bepalen.'));
      if (d.verschil) h.append(el('p', null, d.verschil));
      const lijst = el('ul');
      [['Kritikaliteit van het proces (K)', d.uitleg_k], ['Classificatie van de gegevens (D)', d.uitleg_d]].forEach(([naam, uitleg]) => {
        if (!uitleg) return;
        const li = el('li');
        li.append(el('strong', null, naam + ': '), document.createTextNode(uitleg));
        lijst.append(li);
      });
      h.append(lijst);
      h.append(el('p', 'afdruk-noot', `Dit is een ${status}. Het team heeft de klassen en de tabel zelf bedacht, omdat de ` +
        'definities van het DACC niet beschikbaar zijn. De indicatie beslist niets: het niveau komt uit de SVB-profielen.'));
    }
    return h;
  }

  function hoofdstukLijst(nummer, titel, inleiding, items, data, derde) {
    const h = hoofdstuk(nummer, `${titel} (${items.length})`, inleiding);
    if (items.length) h.append(eisenTabel(items, data, derde));
    else h.append(el('p', null, 'Geen.'));
    return h;
  }

  // Weggelaten: per reden één groepje, met alleen nummer en titel. Zo blijft het kort.
  function hoofdstukWeggelaten(data) {
    const items = data.weggelaten || [];
    const h = hoofdstuk('6', `Weggelaten en waarom (${items.length})`,
      'Deze eisen staan niet in het bestek. Ze staan hier per reden bij elkaar, zodat u kunt nagaan of de reden klopt.');
    if (!items.length) { h.append(el('p', null, 'Geen.')); return h; }
    const groepen = [
      ['Door uw eigen, lagere niveau', (i) => i.door_lager_niveau],
      ['Door het niveau', (i) => !i.door_lager_niveau && i.soort === 'niveau'],
      ['Door uw antwoorden over de aankoop', (i) => !i.door_lager_niveau && i.soort !== 'niveau']
    ];
    groepen.forEach(([naam, hoort]) => {
      const vanGroep = items.filter(hoort);
      if (!vanGroep.length) return;
      h.append(el('h3', null, `${naam} (${vanGroep.length})`));
      const perReden = new Map();
      vanGroep.forEach((i) => {
        const reden = i.reden || 'Geen reden vastgelegd.';
        if (!perReden.has(reden)) perReden.set(reden, []);
        perReden.get(reden).push(i);
      });
      perReden.forEach((lijst, reden) => {
        const blok = el('div', 'afdruk-reden');
        blok.append(el('p', 'afdruk-reden-tekst', reden));
        const ul = el('ul', 'afdruk-kort' + (lijst.length > 6 ? ' afdruk-kolommen' : ''));
        lijst.forEach((i) => {
          const li = el('li');
          li.append(el('span', 'afdruk-nummer', i.id), el('span', null, afbreekbaar(i.titel)));
          ul.append(li);
        });
        blok.append(ul);
        h.append(blok);
      });
    });
    return h;
  }

  function hoofdstukBronnen(data, voorstel) {
    const meta = data.meta || {};
    const h = hoofdstuk('7', 'Bronnen en verantwoording');
    h.append(el('h3', null, 'Waar de eisen vandaan komen'));
    h.append(el('p', null, 'De eisen komen uit de maatregelenbibliotheek van de SVB en uit de wet. Welke eisen bij uw ' +
      'aankoop horen, bepalen leesbare regels op basis van uw antwoorden. Bij elke eis staat in de tabel de bron.'));
    const bronnen = ((data.naslag && data.naslag.bronnen) || []).filter((b) => b.naam && !/^geen volledige naam/.test(b.naam));
    if (bronnen.length) {
      const lijst = el('ul', 'afdruk-bronnen');
      const gezien = new Set();
      bronnen.forEach((b) => {
        if (gezien.has(b.naam)) return;
        gezien.add(b.naam);
        const li = el('li');
        li.append(el('strong', null, b.naam));
        if (b.url) li.append(el('span', 'afdruk-url', b.url));
        lijst.append(li);
      });
      h.append(lijst);
    }
    const slot = el('div', 'afdruk-bijeen');
    slot.append(el('h3', null, 'De rol van het taalmodel'));
    slot.append(el('p', null, 'Het model legt uit en stelt voor, de regels beslissen. Een voorstel van het model telt pas mee ' +
      'nadat u het zelf heeft overgenomen. De eisen en het niveau komen altijd uit de regels.'));
    const over = (voorstel && voorstel.overgenomen) || [];
    if (voorstel && (over.length || voorstel.aantal)) {
      const model = [voorstel.model, voorstel.aanbieder ? 'via ' + voorstel.aanbieder : null].filter(Boolean).join(' ');
      slot.append(el('p', null, `Het model${model ? ' (' + model + ')' : ''} deed ${meervoud(voorstel.aantal || 0, 'voorstel', 'voorstellen')}. ` +
        `Daarvan heeft u er ${over.length} overgenomen` + (over.length ? '; die antwoorden hebben een sterretje in hoofdstuk 1.' : '.')));
      const impact = voorstel.impact ? global.Export.impactZin(voorstel.impact) : '';
      if (impact) slot.append(el('p', null, 'Verbruik van die aanroep: ' + impact));
    } else {
      slot.append(el('p', null, 'Voor dit document zijn geen voorstellen van het model overgenomen.'));
    }
    if (meta.let_op) slot.append(el('p', 'afdruk-noot', meta.let_op));
    h.append(slot);
    return h;
  }

  function bouw(data, opties) {
    const o = opties || {};
    const datum = o.datum || new Date();
    const a = data.aanschaf || {};
    const doc = el('article', 'afdruk');
    doc.lang = 'nl';
    doc.dataset.voet = `SOVRA · ${a.kort || 'aankoop'} · ${datumVoluit(datum)}`;
    doc.append(voorpagina(data, datum));
    doc.append(hoofdstukAankoop(data, o.vragen));
    doc.append(hoofdstukNiveau(data));
    doc.append(hoofdstukLijst('3', 'Eisen voor het bestek',
      'Deze eisen neemt u op in het bestek. De leverancier moet eraan voldoen.',
      data.eisen || [], data, { kop: 'Bron en aansluiting', regels: (i) => bronRegels(i, data) }));
    doc.append(hoofdstukLijst('4', 'Zelf regelen',
      'Deze eisen gaan over uw eigen organisatie. Ze horen niet in het bestek, maar wel op uw eigen lijst.',
      data.actielijst || [], data, { kop: 'Bron en aansluiting', regels: (i) => bronRegels(i, data) }));
    doc.append(hoofdstukLijst('5', 'Nog controleren',
      'Van deze eisen is nog niet zeker of ze gelden, omdat een antwoord ontbreekt. Tot dat bekend is, blijven ze staan.',
      data.controleren || [], data, { kop: 'Waarom controleren', regels: (i) => [i.reden || ''].filter(Boolean) }));
    doc.append(hoofdstukWeggelaten(data));
    doc.append(hoofdstukBronnen(data, o.voorstel));
    return doc;
  }

  // De voettekst van elke pagina. Chrome zet tekst in de paginamarge alleen via @page-regels, en
  // die kunnen geen tekst uit het document lezen: daarom een eigen stijlblok met de tekst erin.
  function voetStijl(tekst) {
    const veilig = String(tekst).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/[\r\n]+/g, ' ');
    const stijl = document.createElement('style');
    stijl.id = 'afdruk-voet';
    stijl.media = 'print';
    stijl.textContent = '@page { @bottom-left { content: "' + veilig + '"; } }';
    return stijl;
  }

  /* ---------- de vragenlijst voor leveranciers ----------
   * Zelfde stijl, ander document: een voorpagina met de inleiding, en daarna één tabel met de
   * eisen 'in het bestek' (titel en eistekst) en drie lege kolommen om in te vullen. De lijst komt van de server
   * (/api/vragenlijst); hier wordt niets gekozen of berekend. De tabel staat op liggend papier,
   * zodat er ruimte is om te schrijven. */
  function bouwVragenlijst(lijst, opties) {
    const o = opties || {};
    const a = lijst.aankoop || {};
    const datum = o.datum || (lijst.datum ? new Date(lijst.datum) : new Date());
    const naam = o.naam || a.naam || 'Aankoop';
    const rijen = lijst.rijen || [];
    const keuzes = (lijst.invulwaarden || ['ja', 'deels', 'nee']).join(' / ');
    const doc = el('article', 'afdruk afdruk-vragenlijst');
    doc.lang = 'nl';
    doc.dataset.voet = `Vragenlijst voor leveranciers · ${naam} · ${datumVoluit(datum)}`;

    const pagina = el('section', 'afdruk-voorpagina');
    pagina.append(merk());
    pagina.append(el('p', 'afdruk-soort', 'Uitvraag aan leveranciers'));
    pagina.append(el('h1', null, 'Vragenlijst voor leveranciers'));
    pagina.append(el('p', 'afdruk-aankoop', naam));
    const gegevens = el('dl', 'afdruk-gegevens');
    [['Organisatie', a.organisatie || 'nog in te vullen'], ['Datum', datumVoluit(datum)],
      ['Aantal eisen', String(rijen.length)]].forEach(([kop, waarde]) => {
      gegevens.append(el('dt', null, kop), el('dd', null, waarde));
    });
    pagina.append(gegevens);
    const niveau = el('div', 'afdruk-niveau');
    niveau.append(el('p', 'afdruk-niveau-label', 'Soevereiniteitsniveau'),
      el('p', 'afdruk-niveau-waarde', lijst.niveau || 'nog niet bepaald'));
    pagina.append(niveau);
    pagina.append(el('h2', 'afdruk-samenvatting-kop', 'Wat wij vragen en hoe u antwoordt'));
    pagina.append(el('p', 'afdruk-samenvatting', lijst.inleiding || ''));
    const slotVoor = el('p', 'afdruk-terug');
    slotVoor.append(el('strong', null, 'Vul het bijgeleverde bestand in en stuur het terug.'),
      document.createTextNode(' Deze afdruk is om te lezen; uw antwoorden lezen wij uit het bestand.'));
    pagina.append(slotVoor);
    const colofon = el('div', 'afdruk-colofon');
    colofon.append(el('p', null, 'Gemaakt met SOVRA. In deze lijst staan alleen de eisen voor het bestek.'));
    pagina.append(colofon);
    doc.append(pagina);

    const sectie = el('section', 'afdruk-hoofdstuk afdruk-vl-lijst');
    const kop = el('div', 'afdruk-kop');
    kop.append(el('h2', null, `Eisen (${rijen.length})`));
    kop.append(el('p', 'afdruk-inleiding', `Vul per eis in: voldoet (${keuzes}), een toelichting en het bewijs.`));
    sectie.append(kop);
    const tabel = el('table', 'afdruk-tabel afdruk-vl');
    const thead = el('thead');
    const kopRij = el('tr');
    ['Eis', 'Wat wij vragen', 'Wettelijk', 'Voldoet', 'Toelichting', 'Bewijs'].forEach((t) => {
      const th = el('th', null, t);
      th.scope = 'col';
      kopRij.append(th);
    });
    thead.append(kopRij);
    const lijf = el('tbody');
    rijen.forEach((r) => {
      const tr = el('tr');
      const vraag = el('td');
      vraag.append(el('p', 'afdruk-titel', afbreekbaar(r.titel || '')));
      // Alleen de eistekst. De zin 'Dit betekent voor u' is voor de inkoper geschreven ('u' is
      // daar de inkoper) en hoort dus niet in een document voor de leverancier.
      vraag.append(el('p', null, r.eistekst || ''));
      const voldoet = el('td', 'afdruk-invul');
      voldoet.append(el('span', 'afdruk-keuze', keuzes));
      tr.append(el('td', 'afdruk-nummer', r.eis), vraag, el('td', null, r.wettelijk ? 'Ja' : 'Nee'),
        voldoet, el('td', 'afdruk-invul'), el('td', 'afdruk-invul'));
      lijf.append(tr);
    });
    tabel.append(thead, lijf);
    sectie.append(tabel);
    const slot = el('p', 'afdruk-terug afdruk-bijeen');
    slot.append(el('strong', null, 'Vul het bijgeleverde bestand in en stuur het terug.'));
    sectie.append(slot);
    doc.append(sectie);
    return doc;
  }

  global.Afdruk = { bouw: bouw, bouwVragenlijst: bouwVragenlijst, voetStijl: voetStijl, samenvatting: samenvatting };
})(window);
