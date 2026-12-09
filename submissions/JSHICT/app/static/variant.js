/* Inkooptafel — de twee stijlvarianten (variant-a.html en variant-b.html).
 *
 * Net als app.js beslist dit bestand niets. Het houdt de invoer bij, stuurt die bij elk
 * antwoord naar de motor (POST /api/uitkomst) en toont wat terugkomt. Zoeken en filteren
 * gebeurt alleen in de lijst die de motor gaf: de tellers blijven die van de motor.
 *
 * Welke variant het is, staat op <body data-variant="a"> of "b". Variant A heeft drie
 * pagina's (Vragen, Resultaat, Dossier), variant B alles op één scherm.
 *
 * Nodig vooraf: export.js (Markdown) en gedeeld.js (toetsvragen, api, bereken, hulpjes).
 *
 * Adressen voor schermafdrukken en controle:
 *   ?case=ggd-forensisch     opent die testaankoop
 *   ?pagina=resultaat        (variant A) opent die pagina: vragen, resultaat of dossier
 *   ?stap=3                  opent die vraag (1 is de eerste)
 *   ?lijst=actielijst        opent dat tabblad: eisen, actielijst, controleren, weggelaten
 *   ?eis=SVB-B-DS-01         klapt die eis open, met 'Waarom' erbij
 */

'use strict';

const VARIANT = document.body.dataset.variant || 'a';
const $ = (sel) => document.querySelector(sel);

/* ---------- toestand ---------- */

let testaankopen = [];
let gekozen = null;            // naam van de testaankoop
let invoer = null;             // wat naar de motor gaat
let uitkomst = null;           // laatste uitkomst van de motor
let rekenTeller = 0;
let openStap = null;           // sleutel van de vraag die openstaat
let lijst = 'eisen';           // welk tabblad in het resultaat
let zoek = '';
let dimensie = '';
const openEisen = new Set();   // welke eisen zijn opengeklapt (blijft staan bij opnieuw rekenen)
const openWaarom = new Set();
const cache = {};              // naam -> uitkomst van een onveranderde testaankoop

/* ---------- kleine hulpjes ---------- */

function el(tag, klas, tekst) {
  const node = document.createElement(tag);
  if (klas) node.className = klas;
  if (tekst !== undefined && tekst !== null) node.textContent = tekst;
  return node;
}

// Zelf getekende lijniconen, 24 x 24, in de tekstkleur. Geen iconenset van buiten.
const ICONEN = {
  document: '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/><path d="M10 13h6M10 17h6"/>',
  pijl: '<path d="M6 9l6 6 6-6"/>',
  rechts: '<path d="M9 6l6 6-6 6"/>',
  zoek: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  filter: '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6"/><path d="M12 17.2v.3"/>',
  doel: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',
  ballon: '<path d="M4 5h16v11H10l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>',
  potlood: '<path d="M4 20l1-4L16 5l3 3L8 19z"/><path d="M14 7l3 3"/>',
  vink: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  download: '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 19h14"/>',
  print: '<path d="M7 9V4h10v5"/><rect x="4" y="9" width="16" height="7" rx="1"/><path d="M7 14h10v6H7z"/>',
  vergelijk: '<path d="M4 8h13M13 4l4 4-4 4"/><path d="M20 16H7M11 12l-4 4 4 4"/>'
};

function icoon(naam, klas) {
  const span = el('span', 'icoon-houder');
  span.innerHTML = '<svg class="icoon' + (klas ? ' ' + klas : '') + '" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
    'aria-hidden="true" focusable="false">' + ICONEN[naam] + '</svg>';
  return span.firstChild;
}

function knop(klas, tekst, opKlik, icoonNaam) {
  const b = el('button', klas);
  b.type = 'button';
  if (icoonNaam) b.append(icoon(icoonNaam));
  b.append(document.createTextNode(tekst));
  if (opKlik) b.addEventListener('click', opKlik);
  return b;
}

function melding(tekst, fout) {
  const doel = $('#melding');
  doel.textContent = tekst || '';
  doel.classList.toggle('verborgen', !tekst);
  doel.classList.toggle('fout', !!fout);
}

/* ---------- de vragen ---------- */

// Eén lijst met alle vragen die het scherm stelt, in deze volgorde: wat u aanschaft, de
// toetsvragen, en dan de vragen uit de vragenboom die de motor teruggaf (veld 'vragen').
function alleVragen() {
  const lijstVragen = [{
    sleutel: 'aanschaf',
    soort: 'tekst',
    vraag: 'Wat ga je aanschaffen?',
    herkomst: 'eigen omschrijving',
    waarde: (invoer.aanschaf && invoer.aanschaf.omschrijving) || ''
  }];
  VRAGEN_TOETS.forEach((v) => lijstVragen.push({
    sleutel: 'toets-' + v.id,
    soort: 'toets',
    id: v.id,
    vraag: v.vraag,
    herkomst: v.herkomst,
    opties: v.opties.map((o) => ({ sleutel: o.waarde, waarde: o.waarde, label: o.label })),
    beantwoord: v.id in (invoer.antwoorden || {}),
    gekozen: (invoer.antwoorden || {})[v.id]
  }));
  ((uitkomst && uitkomst.vragen) || []).forEach((v) => {
    const scope = invoer.scope || {};
    const beantwoord = v.vlag in scope;
    lijstVragen.push({
      sleutel: 'scope-' + v.vlag,
      soort: 'scope',
      vlag: v.vlag,
      vraag: v.vraag,
      uitleg: v.uitleg,
      herkomst: 'vragenboom' + (v.soort === 'vervolg' ? ' · vervolgvraag' : ''),
      opties: JA_NEE_WEET_NIET,
      beantwoord,
      gekozen: beantwoord ? (JA_NEE_WEET_NIET.find((o) => o.waarde === scope[v.vlag]) || JA_NEE_WEET_NIET[2]).sleutel : null
    });
  });
  lijstVragen.forEach((v) => {
    if (v.soort === 'tekst') {
      v.beantwoord = !!v.waarde;
      v.antwoord = v.waarde;
    } else {
      const optie = v.opties.find((o) => o.sleutel === v.gekozen);
      v.antwoord = v.beantwoord ? (optie ? optie.label : String(v.gekozen)) : '';
    }
  });
  return lijstVragen;
}

function eersteOpen(vragen) {
  const open = vragen.find((v) => !v.beantwoord);
  return open ? open.sleutel : null;
}

// Overslaan betekent: weet ik niet. De motor rekent dan voorzichtig (zwaarder niveau,
// of de eis gaat naar 'controleren').
// Wat overslaan doet, nagelopen in de motor. Bij een vraag uit de vragenboom blijft een
// eis die van het antwoord afhangt staan als 'controleren' (selectie.py, open_vragen). Bij
// een toetsvraag gaat er niets naar Controleren: zolang het antwoord ontbreekt, rekent de
// tool met het zwaardere niveau als het antwoord dat zou kunnen geven (niveau.yaml,
// bij_onbekend). Beslist een ander antwoord al, dan verandert er niets.
const OVERSLAAN = {
  scope: 'Overslaan telt als "weet ik niet". Wij zetten de eisen die daarvan afhangen bij Controleren.',
  toets: 'Overslaan telt als "weet ik niet". Kan het antwoord het niveau zwaarder maken, dan rekenen wij met het zwaardere niveau tot u het weet.'
};

function weetNiet(v) {
  if (v.soort === 'scope') return JA_NEE_WEET_NIET[2];
  return v.opties.find((o) => o.sleutel === 'weet-ik-niet' || o.sleutel === 'onbekend');
}

function kiesAntwoord(v, optie) {
  if (v.soort === 'toets') {
    invoer.antwoorden = Object.assign({}, invoer.antwoorden, { [v.id]: optie.sleutel });
  } else if (v.soort === 'scope') {
    invoer.scope = Object.assign({}, invoer.scope, { [v.vlag]: optie.waarde });
  }
  delete cache[gekozen];
  reken();
}

function naarVolgende(v) {
  const vragen = alleVragen();
  const hier = vragen.findIndex((x) => x.sleutel === v.sleutel);
  const daarna = vragen.slice(hier + 1).find((x) => !x.beantwoord) || vragen[hier + 1];
  openStap = daarna ? daarna.sleutel : null;
  bouwStappen();
  const kop = daarna ? document.getElementById('kop-' + daarna.sleutel) : null;
  if (kop) kop.focus();
  else if (VARIANT === 'a') toonPagina('resultaat', true);
}

function bouwStap(v, nr) {
  const li = el('li', 'stap');
  const isOpen = v.sleutel === openStap;
  li.classList.toggle('open', isOpen);
  li.classList.toggle('klaar', v.beantwoord && !isOpen);

  const kop = el('button', 'stap-kop');
  kop.type = 'button';
  kop.id = 'kop-' + v.sleutel;
  kop.setAttribute('aria-expanded', String(isOpen));
  kop.setAttribute('aria-controls', 'lijf-' + v.sleutel);
  const nummer = el('span', 'stap-nr');
  if (v.beantwoord && !isOpen) {
    nummer.append(icoon('vink'));
    nummer.append(el('span', 'sr-only', 'beantwoord, vraag ' + nr));
  } else {
    nummer.textContent = nr;
  }
  const tekst = el('span', 'stap-tekst');
  tekst.append(el('span', 'stap-vraag', v.vraag));
  if (v.beantwoord && !isOpen) tekst.append(el('span', 'stap-antwoord', v.antwoord));
  kop.append(nummer, tekst);
  if (v.beantwoord && !isOpen) kop.append(el('span', 'stap-wijzig', 'Wijzigen'));
  kop.append(icoon('pijl', 'stap-pijl' + (isOpen ? ' omhoog' : '')));
  kop.addEventListener('click', () => {
    openStap = isOpen ? null : v.sleutel;
    bouwStappen();
    const terug = document.getElementById('kop-' + v.sleutel);
    if (terug) terug.focus();
  });
  li.append(kop);

  if (isOpen) {
    const lijf = el('div', 'stap-lijf');
    lijf.id = 'lijf-' + v.sleutel;
    lijf.append(el('p', 'label-materiaal label-mens', 'Jij vult in'));
    if (v.uitleg) lijf.append(el('p', 'stap-uitleg', v.uitleg));

    if (v.soort === 'tekst') {
      const label = el('label', 'sr-only', v.vraag);
      label.setAttribute('for', 'veld-aanschaf');
      const veld = el('input', 'tekstveld utrecht-textbox');
      veld.type = 'text';
      veld.id = 'veld-aanschaf';
      veld.value = v.waarde;
      veld.placeholder = 'Bijvoorbeeld: licenties voor een kantoorpakket';
      veld.addEventListener('change', () => {
        invoer.aanschaf = Object.assign({}, invoer.aanschaf, { omschrijving: veld.value.trim() });
      });
      lijf.append(label, veld);
      lijf.append(el('p', 'stap-noot',
        'Deze omschrijving gaat mee in het document. De regels rekenen er niet mee.'));
    } else {
      const groep = el('fieldset', 'keuzes');
      groep.append(el('legend', 'sr-only', v.vraag));
      v.opties.forEach((optie) => {
        const label = el('label', 'keuze');
        const rondje = el('input');
        rondje.type = 'radio';
        rondje.name = 'vraag-' + v.sleutel;
        rondje.id = 'optie-' + v.sleutel + '-' + optie.sleutel;
        rondje.checked = v.beantwoord && v.gekozen === optie.sleutel;
        rondje.addEventListener('change', () => kiesAntwoord(v, optie));
        label.append(rondje, document.createTextNode(optie.label));
        groep.append(label);
      });
      lijf.append(groep);
      // De herkomst (toets.yaml, vragenboom) staat niet op het scherm, wel in de bijlage van
      // het document.
    }

    const knoppen = el('div', 'stap-knoppen');
    knoppen.append(knop('knop-primair utrecht-button utrecht-button--primary-action', 'Volgende vraag', () => {
      if (v.soort === 'tekst') {
        const veld = $('#veld-aanschaf');
        invoer.aanschaf = Object.assign({}, invoer.aanschaf, { omschrijving: veld.value.trim() });
      }
      naarVolgende(v);
    }));
    knoppen.lastChild.append(icoon('rechts'));
    knoppen.append(knop('knop-tekst', 'Vraag overslaan', () => {
      const optie = v.soort === 'tekst' ? null : weetNiet(v);
      if (optie) kiesAntwoord(v, optie);
      naarVolgende(v);
    }));
    lijf.append(knoppen);
    if (v.soort !== 'tekst') lijf.append(el('p', 'stap-noot', OVERSLAAN[v.soort]));
    li.append(lijf);
  }
  return li;
}

function bouwStappen() {
  const doel = $('#stappen');
  if (!doel || !invoer) return;
  const vragen = alleVragen();
  if (openStap === undefined || (openStap && !vragen.some((v) => v.sleutel === openStap))) {
    openStap = eersteOpen(vragen);
  }
  doel.textContent = '';
  vragen.forEach((v, i) => doel.append(bouwStap(v, i + 1)));
  const beantwoord = vragen.filter((v) => v.beantwoord).length;
  const stand = $('#vragen-stand');
  if (stand) stand.textContent = `${beantwoord} van de ${vragen.length} vragen beantwoord.`;
}

// Variant A, pagina Resultaat: de antwoorden als tabel.
function bouwAntwoorden() {
  const doel = $('#antwoorden');
  if (!doel || !invoer) return;
  doel.textContent = '';
  const tbody = el('tbody');
  alleVragen().forEach((v) => {
    const rij = el('tr');
    const kop = el('th', null, v.vraag);
    kop.setAttribute('scope', 'row');
    rij.append(kop);
    rij.append(el('td', null, v.beantwoord ? v.antwoord : 'nog niet beantwoord'));
    tbody.append(rij);
  });
  doel.append(tbody);
}

/* ---------- het resultaatblok ---------- */

const LIJSTEN = [
  { id: 'eisen', label: 'In het bestek' },
  { id: 'actielijst', label: 'Zelf regelen' },
  { id: 'controleren', label: 'Controleren' },
  { id: 'weggelaten', label: 'Weggelaten' }
];

const LIJST_UITLEG = {
  eisen: 'Deze eisen neemt u op in het bestek. De leverancier moet eraan voldoen.',
  actielijst: 'Deze eisen horen bij uw aankoop, maar u regelt ze zelf: ze gaan niet in het bestek.',
  controleren: 'Bij deze eisen hangt het af van een vraag die nog openstaat. Zoek het uit; dan weet u of ze blijven.',
  weggelaten: 'Deze eisen staan in de bibliotheek, maar horen niet bij uw aankoop. Bij elke eis staat waarom.'
};

// De laagste SEAL-stap waarop een eis geldt. SVB-profiel A hoort bij SEAL-2, B bij SEAL-3 en
// C bij SEAL-4 (indicatieve koppeling uit de SVB-handreiking). In de bibliotheek komt dat
// precies overeen met het laagste niveau in het veld 'levels'.
const VANAF = { A: 'SEAL-2', B: 'SEAL-3', C: 'SEAL-4' };

// Het blok met de drie getallen kan op meer plekken staan (variant A: de tussenstand bij de
// vragen en de kop van het resultaat). Alles met dezelfde klasse krijgt dezelfde inhoud.
function bouwGetallen(data) {
  const t = data.tellers || {};
  const n = data.niveau || {};
  const aandeel = t.bibliotheek ? Math.round((100 * t.eisen) / t.bibliotheek) : 0;
  document.querySelectorAll('.js-getallen').forEach((doel) => {
    doel.textContent = '';
    [
      [n.seal || '—', 'Soevereiniteitsniveau'],
      [t.eisen, 'In het bestek'],
      [t.weggelaten, 'Weggelaten']
    ].forEach(([waarde, label]) => {
      const vak = el('div', 'getal');
      vak.append(el('span', 'getal-waarde', String(waarde)), el('span', 'getal-label', label));
      doel.append(vak);
    });
  });
  document.querySelectorAll('.js-voortgang').forEach((balk) => {
    balk.setAttribute('aria-valuenow', String(t.eisen));
    balk.setAttribute('aria-valuemax', String(t.bibliotheek));
    balk.setAttribute('aria-valuetext', `${t.eisen} van de ${t.bibliotheek} eisen in het bestek`);
    balk.querySelector('.voortgang-vulling').style.width = aandeel + '%';
  });
  document.querySelectorAll('.js-voortgang-tekst').forEach((p) => {
    p.textContent = `${t.eisen} van de ${t.bibliotheek} eisen uit de bibliotheek gaan het bestek in. ` +
      `${t.actielijst} regelt u zelf, ${t.controleren} moet u nog controleren.`;
  });
  // 'Waarom dit niveau?' als uitklapper onder de balk, standaard dicht. De HTML heeft er een
  // lege alinea voor; die wordt hier één keer een uitklapper, die daarna blijft staan, zodat
  // hij open blijft als de gebruiker hem opende en er opnieuw gerekend wordt.
  document.querySelectorAll('.js-niveau-zin').forEach((plek) => {
    let blok = plek;
    if (plek.tagName !== 'DETAILS') {
      blok = document.createElement('details');
      blok.className = 'waarom waarom-niveau js-niveau-zin';
      const kop = el('summary');
      kop.append(icoon('pijl'), document.createTextNode('Waarom dit niveau?'));
      blok.append(kop, el('p', 'waarom-tekst'));
      plek.replaceWith(blok);
    }
    blok.querySelector('.waarom-tekst').textContent = n.redenering || '';
    blok.classList.toggle('verborgen', !n.redenering);
  });
}

function bouwLijsttabs(data) {
  const doel = $('#lijsttabs');
  doel.textContent = '';
  LIJSTEN.forEach((l) => {
    const tab = el('button', 'lijsttab', `${l.label} (${(data[l.id] || []).length})`);
    tab.type = 'button';
    tab.id = 'tab-' + l.id;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-selected', String(l.id === lijst));
    tab.setAttribute('aria-controls', 'lijstpaneel');
    tab.addEventListener('click', () => {
      lijst = l.id;
      bouwLijsttabs(data);
      bouwLijst(data);
      $('#tab-' + l.id).focus();
    });
    tab.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const i = LIJSTEN.findIndex((x) => x.id === l.id);
      const volgende = LIJSTEN[(i + (e.key === 'ArrowRight' ? 1 : LIJSTEN.length - 1)) % LIJSTEN.length];
      $('#tab-' + volgende.id).click();
    });
    doel.append(tab);
  });
}

function vraagBijVlag(data, vlag) {
  const v = (data.vragen || []).find((x) => x.vlag === vlag);
  return v ? v.vraag : null;
}

function bouwEis(item, data) {
  const li = el('li');
  const blok = el('details', 'eis');
  blok.id = 'eis-' + item.id;
  blok.open = openEisen.has(item.id);
  blok.addEventListener('toggle', () => {
    if (blok.open) openEisen.add(item.id);
    else openEisen.delete(item.id);
  });

  const kop = el('summary');
  kop.append(icoon('document', 'eis-icoon'), el('span', 'eis-id', item.id), el('span', 'eis-streep'),
    el('span', 'eis-titel', item.titel), icoon('pijl', 'eis-pijl'));
  blok.append(kop);

  const lijf = el('div', 'eis-lijf');
  lijf.append(el('p', 'eis-tekst', item.tekst));

  const bron = el('div', 'eis-bron');
  bron.append(icoon('document'));
  bron.append(el('span', null, 'Bron: ' + (item.bron ? (item.bron.label || item.bron.id) : 'onbekend')));
  const vanaf = VANAF[item.profiel_svb];
  if (vanaf) {
    bron.append(el('span', 'scheiding'));
    bron.append(el('span', null, 'Geldt vanaf ' + vanaf));
  }
  if (item.status === 'wettelijk') {
    bron.append(el('span', 'scheiding'));
    bron.append(el('strong', null, 'Wettelijk'));
  }
  lijf.append(bron);
  const kruis = bouwKruisverwijzing(item);
  if (kruis) lijf.append(kruis);

  if (lijst === 'weggelaten' && item.reden) {
    const p = el('p', 'eis-reden');
    p.append(el('strong', null, item.soort === 'niveau' ? 'Weggelaten door het niveau. ' : 'Gaat niet over deze aankoop. '),
      document.createTextNode(item.reden));
    lijf.append(p);
  } else if (item.reden) {
    lijf.append(el('p', 'eis-reden', item.reden));
  }
  (item.open_vragen || []).forEach((vlag) => {
    const vraag = vraagBijVlag(data, vlag);
    if (!vraag) return;
    const p = el('p', 'open-vraag');
    p.append(el('strong', null, 'Openstaande vraag: '), document.createTextNode(vraag));
    lijf.append(p);
  });

  if ((item.spoor || []).length) {
    const waarom = el('details', 'waarom');
    waarom.open = openWaarom.has(item.id);
    waarom.addEventListener('toggle', () => {
      if (waarom.open) openWaarom.add(item.id);
      else openWaarom.delete(item.id);
    });
    const s = el('summary');
    s.append(icoon('pijl'), document.createTextNode(
      lijst === 'weggelaten' ? 'Waarom is deze eis weggelaten?' : 'Waarom staat deze eis erbij?'));
    waarom.append(s);
    const ul = el('ul');
    item.spoor.forEach((zin) => ul.append(el('li', null, zin)));
    waarom.append(ul);
    lijf.append(waarom);
  }
  blok.append(lijf);
  li.append(blok);
  return li;
}

function bouwLijst(data) {
  const alles = data[lijst] || [];
  $('#lijst-uitleg').textContent = LIJST_UITLEG[lijst];
  const tekst = zoek.trim().toLowerCase();
  const getoond = alles.filter((item) =>
    (!dimensie || (item.dimensie || 'overig') === dimensie) &&
    (!tekst || (item.id + ' ' + item.titel + ' ' + (item.tekst || '')).toLowerCase().includes(tekst)));
  $('#lijst-telling').textContent = getoond.length === alles.length
    ? `${alles.length} eisen.`
    : `${getoond.length} van de ${alles.length} eisen getoond. Zoeken en filteren verandert de tellers niet.`;
  const doel = $('#eisenlijst');
  doel.textContent = '';
  if (!alles.length) {
    doel.append(el('li', 'lijst-leeg', 'Geen eisen in deze lijst.'));
    return;
  }
  if (!getoond.length) {
    doel.append(el('li', 'lijst-leeg', 'Niets gevonden. Probeer een ander woord of kies alle dimensies.'));
    return;
  }
  getoond.forEach((item) => doel.append(bouwEis(item, data)));
}

function vulDimensies(data) {
  const keuze = $('#dimensie');
  const alle = ['eisen', 'actielijst', 'controleren', 'weggelaten'].flatMap((k) => data[k] || []);
  const dims = window.Export.dimensiesVan(alle);
  keuze.textContent = '';
  const leeg = el('option', null, 'Alle dimensies');
  leeg.value = '';
  keuze.append(leeg);
  dims.forEach((d) => {
    const o = el('option', null, d.label);
    o.value = d.id;
    keuze.append(o);
  });
  keuze.value = dims.some((d) => d.id === dimensie) ? dimensie : '';
}

function toonContext(data) {
  const a = data.aanschaf || {};
  $('#ctx-kort').textContent = a.kort || a.omschrijving || 'Aankoop';
  $('#ctx-org').textContent = a.organisatie || 'organisatie onbekend';
  $('#ctx-seal').textContent = data.niveau ? data.niveau.seal : '—';
}

function toonUitkomst(data) {
  toonContext(data);
  bouwGetallen(data);
  vulDimensies(data);
  bouwLijsttabs(data);
  bouwLijst(data);
  bouwStappen();
  bouwAntwoorden();
  wisUitleg();
}

/* ---------- rekenen en kiezen ---------- */

async function reken() {
  if (!invoer) return;
  const mijn = ++rekenTeller;
  const blok = $('#resultaat');
  if (blok) blok.setAttribute('aria-busy', 'true');
  try {
    const u = await bereken(invoer);
    if (mijn !== rekenTeller) return;
    uitkomst = u;
    melding(null);
    toonUitkomst(u);
  } catch (fout) {
    if (mijn !== rekenTeller) return;
    melding(fout instanceof MotorWeg
      ? 'Er is geen verbinding met de motor. Start hem met: python app/server.py'
      : fout.message, true);
  } finally {
    if (mijn === rekenTeller && blok) blok.removeAttribute('aria-busy');
  }
}

async function uitkomstVan(naam) {
  if (naam === 'huidig') return uitkomst;
  if (cache[naam]) return cache[naam];
  const inv = await api('/api/testaankopen/' + encodeURIComponent(naam));
  cache[naam] = await bereken(inv);
  return cache[naam];
}

async function kies(naam) {
  gekozen = naam;
  $('#keuze-case').value = naam;
  try {
    invoer = await api('/api/testaankopen/' + encodeURIComponent(naam));
    invoer.antwoorden = invoer.antwoorden || {};
    invoer.scope = invoer.scope || {};
    uitkomst = await bereken(invoer);
    cache[naam] = uitkomst;
    openStap = undefined;
    openEisen.clear();
    openWaarom.clear();
    melding(null);
    toonUitkomst(uitkomst);
  } catch (fout) {
    melding(fout instanceof MotorWeg
      ? 'Er is geen verbinding met de motor. Start hem met: python app/server.py'
      : fout.message, true);
  }
}

function vulKeuzelijst(keuze, metHuidig) {
  keuze.textContent = '';
  if (metHuidig) {
    const o = el('option', null, 'Wat nu op het scherm staat');
    o.value = 'huidig';
    keuze.append(o);
  }
  testaankopen.forEach((t) => {
    const o = el('option', null, t.kort || t.titel || t.naam);
    o.value = t.naam;
    keuze.append(o);
  });
}

/* ---------- model legt uit ---------- */

function wisUitleg() {
  const tekst = $('#model-tekst');
  if (!tekst) return;
  tekst.textContent = '';
  $('#model-melding').textContent = '';
  $('#knop-uitleg').disabled = !uitkomst;
}

function naarEis(id) {
  const lijstVan = LIJSTEN.find((l) => (uitkomst[l.id] || []).some((i) => i.id === id));
  if (!lijstVan) return;
  if (VARIANT === 'a') toonPagina('resultaat');
  lijst = lijstVan.id;
  zoek = '';
  dimensie = '';
  $('#zoek').value = '';
  openEisen.add(id);
  bouwLijsttabs(uitkomst);
  vulDimensies(uitkomst);
  bouwLijst(uitkomst);
  const doel = document.getElementById('eis-' + id);
  if (doel) {
    doel.scrollIntoView({ behavior: 'smooth', block: 'center' });
    doel.querySelector('summary').focus();
  }
}

function toonUitleg(u) {
  const doel = $('#model-tekst');
  doel.textContent = '';
  const m = $('#model-melding');
  if (u.status !== 'ok') {
    m.textContent = u.melding || 'Uitleg niet beschikbaar.';
    return;
  }
  m.textContent = u.nepmodel
    ? 'Let op: dit komt van een NEPMODEL (vaste zinnen, geen GreenPT). Alleen om de vorm te laten zien.'
    : `Uitleg door ${u.model}. Gecontroleerd: elk genoemd eis-ID en elk aantal komt uit de regels.`;
  doel.append(el('p', null, u.samenvatting));
  (u.alineas || []).forEach((a) => {
    const blok = el('div', 'uitleg-alinea');
    blok.append(el('p', null, a.tekst));
    const ids = el('p', 'uitleg-ids', 'Gaat over: ');
    a.eis_ids.forEach((id, i) => {
      if (i) ids.append(document.createTextNode(' · '));
      const link = el('a', null, id);
      link.href = '#eis-' + id;
      link.addEventListener('click', (e) => { e.preventDefault(); naarEis(id); });
      ids.append(link);
    });
    blok.append(ids);
    doel.append(blok);
  });
}

async function vraagUitleg() {
  if (!uitkomst) return;
  const b = $('#knop-uitleg');
  const voor = uitkomst;
  b.disabled = true;
  $('#model-tekst').textContent = '';
  $('#model-melding').textContent = 'Bezig met de uitleg…';
  try {
    const u = await api('/api/uitleg', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(voor)
    });
    if (voor !== uitkomst) return;
    toonUitleg(u);
  } catch (fout) {
    toonUitleg({ status: 'fout', melding: 'Uitleg niet beschikbaar: ' + fout.message });
  } finally {
    b.disabled = !uitkomst;
  }
}

/* ---------- vergelijken ---------- */

function bouwVerschil(info, ander) {
  const li = el('li');
  const p = el('p');
  p.append(el('strong', null, info.item.id), document.createTextNode(' — ' + info.item.titel));
  li.append(p);
  li.append(el('p', 'lijst-uitleg', 'Hier: ' + PLAATS[info.plaats] + '. ' +
    redenInAnder(ander, info.item.id).replace(/^daar/, 'Daar')));
  return li;
}

async function toonVergelijking() {
  const doel = $('#vergelijk-uitkomst');
  const naam = $('#keuze-ander').value;
  doel.textContent = '';
  doel.append(el('p', 'lijst-uitleg', 'Bezig met rekenen…'));
  let ander;
  try {
    ander = await uitkomstVan(naam);
  } catch (fout) {
    doel.textContent = '';
    doel.append(el('p', 'melding fout', 'Kon niet vergelijken: ' + fout.message));
    return;
  }
  const hier = uitkomst;
  const blijftHier = blijftVan(hier);
  const blijftDaar = blijftVan(ander);
  const alleenHier = [...blijftHier.values()].filter((i) => !blijftDaar.has(i.item.id));
  const alleenDaar = [...blijftDaar.values()].filter((i) => !blijftHier.has(i.item.id));
  doel.textContent = '';

  const tellers = el('div', 'verschil-tellers');
  [[naamVan(hier, 'Deze aankoop'), hier], [naamVan(ander, 'De andere'), ander]].forEach(([titel, d]) => {
    const vak = el('div', 'verschil-teller');
    vak.append(el('strong', null, titel + ' · ' + (d.niveau ? d.niveau.seal : '—')));
    vak.append(el('span', null, tellerRegel(d.tellers || {})));
    tellers.append(vak);
  });
  doel.append(tellers);

  [[`Alleen in deze aankoop (${alleenHier.length})`, alleenHier, ander],
    [`Alleen in de andere (${alleenDaar.length})`, alleenDaar, hier]].forEach(([kop, items, tegen]) => {
    doel.append(el('h4', null, kop));
    const ul = el('ul', 'verschillen');
    if (!items.length) ul.append(el('li', null, 'Geen.'));
    items.forEach((i) => ul.append(bouwVerschil(i, tegen)));
    doel.append(ul);
  });
  const gelijk = [...blijftHier.keys()].filter((id) => blijftDaar.has(id)).length;
  doel.append(el('p', 'lijst-uitleg', `${gelijk} eisen blijven in allebei staan. Alleen de verschillen staan hierboven.`));
}

function vulVergelijkKeuze() {
  const keuze = $('#keuze-ander');
  const was = keuze.value;
  vulKeuzelijst(keuze, false);
  const standaard = gekozen === 'ggd-forensisch' ? 'bag-purmerend-seal3' : 'ggd-forensisch';
  keuze.value = was && testaankopen.some((t) => t.naam === was) ? was : standaard;
  if (!keuze.value && keuze.options.length) keuze.selectedIndex = 0;
}

/* ---------- exporteren ---------- */

function downloadMarkdown() {
  if (!uitkomst) return;
  const tekst = window.Export.maakMarkdown(uitkomst);
  const blob = new Blob([tekst], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = el('a');
  link.href = url;
  link.download = bestandsnaamVan(uitkomst);
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/* ---------- afdrukken ---------- */

// Het scherm toont één tabblad met dichte uitklappers; op papier wil je alles. Vlak voor het
// afdrukken komt er een apart blok met de kop, de getallen, de niveau-uitleg en alle vier de
// lijsten, met elke eis open (bron, kruisverwijzing, waarom). Na het afdrukken gaat het weg.
function maakPrintversie() {
  verwijderPrintversie();
  if (!uitkomst) return;
  const data = uitkomst;
  const t = data.tellers || {};
  const n = data.niveau || {};
  const a = data.aanschaf || {};
  const blok = el('section', 'printversie');
  blok.id = 'printversie';
  blok.append(el('h2', null, 'Eisen voor digitale autonomie — ' + (a.kort || 'aankoop')));
  blok.append(el('p', null, [a.organisatie, n.seal ? n.seal + ' (' + (n.herkomst || '') + ')' : null].filter(Boolean).join(' · ')));
  blok.append(el('p', null, tellerRegel(t) + ' · bibliotheek ' + t.bibliotheek));
  if (n.redenering) {
    blok.append(el('h3', null, 'Waarom dit niveau?'));
    blok.append(el('p', null, n.redenering));
  }
  const was = lijst;
  LIJSTEN.forEach((l) => {
    const items = data[l.id] || [];
    blok.append(el('h3', null, l.label + ' (' + items.length + ')'));
    blok.append(el('p', 'lijst-uitleg', LIJST_UITLEG[l.id]));
    const ul = el('ul', 'eisen');
    lijst = l.id;  // bouwEis kiest de woorden bij weggelaten op grond van het tabblad
    items.forEach((item) => {
      const li = bouwEis(item, data);
      li.querySelectorAll('details').forEach((d) => { d.open = true; });
      li.querySelector('details').removeAttribute('id');
      ul.append(li);
    });
    if (!items.length) ul.append(el('li', 'lijst-leeg', 'Geen.'));
    blok.append(ul);
  });
  lijst = was;
  document.querySelector('main').append(blok);
}

function verwijderPrintversie() {
  const oud = document.getElementById('printversie');
  if (oud) oud.remove();
}

/* ---------- variant A: drie pagina's ---------- */

const PAGINAS = ['vragen', 'resultaat', 'dossier'];

function toonPagina(naam, focus) {
  PAGINAS.forEach((p) => {
    const tab = document.getElementById('hoofdtab-' + p);
    const deel = document.getElementById('pagina-' + p);
    if (!tab || !deel) return;
    tab.setAttribute('aria-selected', String(p === naam));
    deel.classList.toggle('verborgen', p !== naam);
  });
  if (naam === 'dossier') {
    vulVergelijkKeuze();
    toonVergelijking();
  }
  if (focus) {
    const kop = document.querySelector('#pagina-' + naam + ' h2');
    if (kop) { kop.setAttribute('tabindex', '-1'); kop.focus(); }
  }
}

/* ---------- start ---------- */

async function start() {
  $('#knop-help').addEventListener('click', () => {
    const paneel = $('#helppaneel');
    const open = paneel.classList.toggle('verborgen') === false;
    $('#knop-help').setAttribute('aria-expanded', String(open));
  });
  $('#keuze-case').addEventListener('change', (e) => kies(e.target.value));
  $('#zoek').addEventListener('input', (e) => { zoek = e.target.value; if (uitkomst) bouwLijst(uitkomst); });
  $('#dimensie').addEventListener('change', (e) => { dimensie = e.target.value; if (uitkomst) bouwLijst(uitkomst); });
  $('#knop-uitleg').addEventListener('click', vraagUitleg);
  $('#keuze-ander').addEventListener('change', toonVergelijking);
  document.querySelectorAll('[data-actie="markdown"]').forEach((b) => b.addEventListener('click', () => {
    sluitExportmenu();
    downloadMarkdown();
  }));
  document.querySelectorAll('[data-actie="print"]').forEach((b) => b.addEventListener('click', () => {
    sluitExportmenu();
    window.print();
  }));

  if (VARIANT === 'a') {
    PAGINAS.forEach((p) => {
      const tab = document.getElementById('hoofdtab-' + p);
      tab.addEventListener('click', () => toonPagina(p));
    });
    $('#knop-wijzig').addEventListener('click', () => toonPagina('vragen', true));
    $('#knop-naar-resultaat').addEventListener('click', () => toonPagina('resultaat', true));
  } else {
    $('#knop-vergelijk').addEventListener('click', () => {
      const paneel = $('#vergelijkpaneel');
      const open = paneel.classList.toggle('verborgen') === false;
      $('#knop-vergelijk').setAttribute('aria-expanded', String(open));
      if (open) { vulVergelijkKeuze(); toonVergelijking(); }
    });
    $('#knop-export').addEventListener('click', () => {
      const menu = $('#exportmenu');
      const open = menu.classList.toggle('verborgen') === false;
      $('#knop-export').setAttribute('aria-expanded', String(open));
    });
  }
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') sluitExportmenu(); });
  window.addEventListener('beforeprint', maakPrintversie);
  window.addEventListener('afterprint', verwijderPrintversie);

  try {
    testaankopen = await api('/api/testaankopen');
  } catch (fout) {
    melding('Er is geen verbinding met de motor. Start hem met: python app/server.py', true);
    return;
  }
  vulKeuzelijst($('#keuze-case'), false);

  try {
    const info = await api('/api/uitleg');
    $('#model-verstuurd').textContent = info.verstuurd + ' Er gaat pas iets naar buiten als u op de knop klikt.';
    if (info.nepmodel) $('#model-stempel').textContent = 'Nepmodel aan: geen GreenPT, vaste zinnen.';
  } catch (fout) { /* de knop meldt het zelf als er iets mis is */ }

  const params = new URLSearchParams(location.search);
  const casus = params.get('case');
  const eerste = casus && testaankopen.some((t) => t.naam === casus) ? casus
    : (testaankopen.some((t) => t.naam === 'bag-purmerend-seal3') ? 'bag-purmerend-seal3' : testaankopen[0].naam);
  const l = params.get('lijst');
  if (LIJSTEN.some((x) => x.id === l)) lijst = l;
  const eis = params.get('eis');
  await kies(eerste);

  const stap = parseInt(params.get('stap') || '', 10);
  if (stap > 0) {
    const vragen = alleVragen();
    if (vragen[stap - 1]) { openStap = vragen[stap - 1].sleutel; bouwStappen(); }
  }
  if (VARIANT === 'a') toonPagina(PAGINAS.includes(params.get('pagina')) ? params.get('pagina') : 'vragen');
  if (eis && uitkomst) {
    // Alleen openklappen, niet scrollen: dan blijft de bovenkant in beeld.
    const van = LIJSTEN.find((x) => (uitkomst[x.id] || []).some((i) => i.id === eis));
    if (van) {
      lijst = van.id;
      openEisen.add(eis);
      openWaarom.add(eis);
      bouwLijsttabs(uitkomst);
      bouwLijst(uitkomst);
    }
  }
  document.body.dataset.klaar = 'ja';
}

function sluitExportmenu() {
  const menu = $('#exportmenu');
  if (!menu) return;
  menu.classList.add('verborgen');
  $('#knop-export').setAttribute('aria-expanded', 'false');
}

document.addEventListener('DOMContentLoaded', start);
