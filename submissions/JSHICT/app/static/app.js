/* Inkooptafel — scherm, eerste versie.
 *
 * Het scherm rekent niets uit. Het laadt een voorbeeldbestand uit ../voorbeeld/ en toont
 * wat daarin staat. Zodra de motor er is, komt dezelfde vorm uit POST /api/uitkomst
 * (docs/MOTOR-EN-AI.md, paragraaf 4) en kan laadVoorbeeld() daardoor vervangen worden.
 *
 * De vragen hieronder komen uit data/toets.yaml (classificatietoets) en
 * tooling/examples/scope-example.yaml (de vijf startervlaggen). Niets is verzonnen.
 */

'use strict';

/* ---------- de vragen ---------- */

// Antwoordopties uit toets.yaml: proceskritikaliteit.inputs en vertrouwelijkheid.answers.
const VRAGEN_TOETS = [
  {
    id: 'aanschaf',
    soort: 'tekst',
    vraag: 'Wat ga je aanschaffen?',
    herkomst: 'vrije omschrijving',
    plaatshouder: 'Bijvoorbeeld: een roosterpakket voor 200 medewerkers'
  },
  {
    id: 'gevolg_72u',
    soort: 'keuze',
    vraag: 'Wat zijn de gevolgen als de dienst 72 uur uitvalt?',
    herkomst: 'toets.yaml · proceskritikaliteit',
    opties: [
      { waarde: 'beperkt', label: 'Beperkt' },
      { waarde: 'merkbaar', label: 'Merkbaar' },
      { waarde: 'ernstig', label: 'Ernstig' },
      { waarde: 'zeer-ernstig', label: 'Zeer ernstig' },
      { waarde: 'onbekend', label: 'Onbekend' }
    ]
  },
  {
    id: 'noodoplossing',
    soort: 'keuze',
    vraag: 'Is er een noodoplossing?',
    herkomst: 'toets.yaml · proceskritikaliteit',
    opties: [
      { waarde: 'ja', label: 'Ja' },
      { waarde: 'deels', label: 'Deels' },
      { waarde: 'nee', label: 'Nee' },
      { waarde: 'onbekend', label: 'Onbekend' }
    ]
  },
  {
    id: 'gemma',
    soort: 'keuze',
    vraag: 'Wat voor soort proces is dit (GEMMA)?',
    herkomst: 'toets.yaml · proceskritikaliteit',
    opties: [
      { waarde: 'uitvoerend-primair', label: 'Uitvoerend-primair' },
      { waarde: 'sturend', label: 'Sturend' },
      { waarde: 'ondersteunend', label: 'Ondersteunend' },
      { waarde: 'onbekend', label: 'Onbekend' }
    ]
  },
  {
    id: 'V5',
    soort: 'keuze',
    vraag: 'Bevat de informatie niet-openbare persoonsgegevens, of maakt een combinatie iemand herkenbaar?',
    herkomst: 'toets.yaml · V5',
    opties: [
      { waarde: 'ja', label: 'Ja' },
      { waarde: 'nee', label: 'Nee' },
      { waarde: 'weet-ik-niet', label: 'Weet ik niet' }
    ]
  },
  {
    id: 'V3',
    soort: 'keuze',
    vraag: 'Kan openbaarmaking iemand in levensgevaar brengen of onomkeerbare schade veroorzaken?',
    herkomst: 'toets.yaml · V3',
    opties: [
      { waarde: 'ja', label: 'Ja' },
      { waarde: 'nee', label: 'Nee' },
      { waarde: 'weet-ik-niet', label: 'Weet ik niet' }
    ]
  }
];

// De vijf startervlaggen uit tooling/examples/scope-example.yaml.
// Worker 3 levert de definitieve lijst; vervang alleen deze array.
const SCOPEVLAGGEN = [
  { id: 'persoonsgegevens', vraag: 'Gaan er persoonsgegevens in de dienst?' },
  { id: 'hooggerubriceerd', vraag: 'Gaan er bijzondere of hooggerubriceerde gegevens in de dienst?' },
  { id: 'leverancier_beheert_dienst', vraag: 'Beheert de leverancier de dienst?' },
  { id: 'cloud', vraag: 'Draait de dienst in de cloud?' },
  { id: 'ai', vraag: 'Zit er AI in de dienst?' }
];

const JA_NEE_WEET_NIET = [
  { waarde: 'ja', label: 'Ja' },
  { waarde: 'nee', label: 'Nee' },
  { waarde: 'weet-ik-niet', label: 'Weet ik niet' }
];

const VOORBEELDEN = {
  klein: '../voorbeeld/uitkomst-klein.json',
  gevoelig: '../voorbeeld/uitkomst-gevoelig.json'
};

/* ---------- kleine hulpjes ---------- */

const $ = (sel) => document.querySelector(sel);

function el(tag, klas, tekst) {
  const node = document.createElement(tag);
  if (klas) node.className = klas;
  if (tekst !== undefined) node.textContent = tekst;
  return node;
}

function vlagNaarAntwoord(waarde) {
  if (waarde === true) return 'ja';
  if (waarde === false) return 'nee';
  return 'weet-ik-niet';
}

function labelVan(opties, waarde) {
  const gevonden = opties.find((o) => o.waarde === waarde);
  return gevonden ? gevonden.label : '';
}

/* ---------- het vragenformulier ---------- */

function bouwVraagblok(vraag, opties) {
  const blok = el('div', 'blok-mens');
  blok.dataset.vraag = vraag.id;

  const samenvatting = el('button', 'samenvatting verborgen');
  samenvatting.type = 'button';
  const samTitel = el('span', 'sam-titel', vraag.vraag);
  const samAntwoord = el('span', 'antwoord', '');
  const samWijzig = el('span', 'wijzig', 'wijzig');
  samenvatting.append(samTitel, samAntwoord, samWijzig);

  const open = el('div', 'open-deel');
  const label = el('p', 'materiaal-label', 'Jij vult in');
  open.append(label);

  if (vraag.soort === 'tekst') {
    const veldId = 'veld-' + vraag.id;
    const vraagLabel = el('label', 'vraagtekst', vraag.vraag);
    vraagLabel.setAttribute('for', veldId);
    const veld = el('input');
    veld.type = 'text';
    veld.id = veldId;
    veld.name = vraag.id;
    veld.placeholder = vraag.plaatshouder || '';
    open.append(vraagLabel, veld);
    veld.addEventListener('change', () => {
      if (veld.value.trim()) klapIn(blok, veld.value.trim());
    });
  } else {
    const fieldset = el('fieldset');
    const legend = el('legend', null, vraag.vraag);
    const lijst = el('div', 'opties');
    opties.forEach((optie, i) => {
      const id = 'veld-' + vraag.id + '-' + i;
      const rij = el('div', 'optie');
      const invoer = el('input');
      invoer.type = 'radio';
      invoer.name = vraag.id;
      invoer.id = id;
      invoer.value = optie.waarde;
      const lab = el('label', null, optie.label);
      lab.setAttribute('for', id);
      rij.append(invoer, lab);
      lijst.append(rij);
      invoer.addEventListener('change', () => klapIn(blok, optie.label));
    });
    fieldset.append(legend, lijst);
    open.append(fieldset);
  }

  const herkomst = el('p', 'eis-voet', '');
  herkomst.append(el('span', 'merkje', vraag.herkomst));
  open.append(herkomst);

  blok.append(samenvatting, open);

  samenvatting.addEventListener('click', () => {
    samenvatting.classList.add('verborgen');
    open.classList.remove('verborgen');
    const eerste = open.querySelector('input');
    if (eerste) eerste.focus();
  });

  return blok;
}

function klapIn(blok, antwoordTekst) {
  const samenvatting = blok.querySelector('.samenvatting');
  const open = blok.querySelector('.open-deel');
  samenvatting.querySelector('.antwoord').textContent = antwoordTekst;
  samenvatting.classList.remove('verborgen');
  open.classList.add('verborgen');
}

function bouwFormulier() {
  const form = $('#vragen');
  form.textContent = '';

  form.append(el('p', 'groepkop', 'Over de inkoop'));
  VRAGEN_TOETS.slice(0, 1).forEach((v) => form.append(bouwVraagblok(v, [])));

  form.append(el('p', 'groepkop', 'Classificatietoets'));
  VRAGEN_TOETS.slice(1).forEach((v) => form.append(bouwVraagblok(v, v.opties)));

  form.append(el('p', 'groepkop', 'Over de dienst'));
  SCOPEVLAGGEN.forEach((vlag) => {
    form.append(bouwVraagblok(
      { id: 'scope_' + vlag.id, soort: 'keuze', vraag: vlag.vraag, herkomst: 'scope-example.yaml · ' + vlag.id },
      JA_NEE_WEET_NIET
    ));
  });
}

function vulFormulier(data) {
  // Alles eerst weer openklappen en leegmaken.
  document.querySelectorAll('#vragen .blok-mens').forEach((blok) => {
    blok.querySelector('.samenvatting').classList.add('verborgen');
    blok.querySelector('.open-deel').classList.remove('verborgen');
    blok.querySelectorAll('input').forEach((i) => {
      if (i.type === 'radio') i.checked = false;
      else i.value = '';
    });
  });

  const omschrijving = (data.aanschaf && data.aanschaf.omschrijving) || '';
  const veld = document.querySelector('[name="aanschaf"]');
  if (veld && omschrijving) {
    veld.value = omschrijving;
    klapIn(veld.closest('.blok-mens'), omschrijving);
  }

  VRAGEN_TOETS.slice(1).forEach((vraag) => {
    const waarde = data.antwoorden ? data.antwoorden[vraag.id] : undefined;
    if (waarde === undefined) return;
    const invoer = document.querySelector(`[name="${vraag.id}"][value="${waarde}"]`);
    if (!invoer) return;
    invoer.checked = true;
    klapIn(invoer.closest('.blok-mens'), labelVan(vraag.opties, waarde));
  });

  SCOPEVLAGGEN.forEach((vlag) => {
    if (!data.scope || !(vlag.id in data.scope)) return;
    const antwoord = vlagNaarAntwoord(data.scope[vlag.id]);
    const invoer = document.querySelector(`[name="scope_${vlag.id}"][value="${antwoord}"]`);
    if (!invoer) return;
    invoer.checked = true;
    klapIn(invoer.closest('.blok-mens'), labelVan(JA_NEE_WEET_NIET, antwoord));
  });
}

/* ---------- de uitkomst ---------- */

function bouwEiskaart(eis) {
  const kaart = el('article', 'eis');
  kaart.append(el('p', 'materiaal-label', 'Regel bepaalt'));

  const titel = el('h4', 'eis-titel');
  titel.append(el('span', 'eis-id', eis.id), document.createTextNode(' — ' + eis.titel));
  kaart.append(titel);

  kaart.append(el('p', 'eis-tekst', eis.tekst));

  const voet = el('div', 'eis-voet');
  voet.append(el('span', 'bron', 'bron: ' + (eis.bron ? eis.bron.label : 'onbekend')));
  (eis.spoor || []).forEach((stap) => {
    voet.append(el('span', 'scheiding', '·'));
    voet.append(el('span', 'merkje', stap));
  });
  if (eis.status === 'wettelijk') {
    voet.append(el('span', 'scheiding', '·'));
    voet.append(el('span', 'merkje merkje-wet', 'wettelijk'));
  }
  kaart.append(voet);
  return kaart;
}

function bouwRij(item, redenVoorvoegsel) {
  const rij = el('div', 'regel-rij');
  const titel = el('p', 'rij-titel');
  titel.append(el('span', 'eis-id', item.id), document.createTextNode(' — ' + item.titel));
  rij.append(titel);
  rij.append(el('p', 'reden', redenVoorvoegsel + item.reden));
  return rij;
}

function vulLijst(doelId, items, maak) {
  const doel = document.getElementById(doelId);
  doel.textContent = '';
  if (!items.length) {
    doel.append(el('p', 'inklap-uitleg', 'Geen.'));
    return;
  }
  items.forEach((item) => doel.append(maak(item)));
}

function toonUitkomst(data) {
  const t = data.tellers || {};

  $('#kruimel-kort').textContent = (data.aanschaf && data.aanschaf.kort) || '—';
  $('#kruimel-org').textContent = (data.aanschaf && data.aanschaf.organisatie) || '—';
  $('#kruimel-niveau').textContent = data.niveau ? data.niveau.seal : '—';

  $('#teller-tekst').textContent = `${t.eisen} eisen van toepassing · ${t.weggelaten} weggelaten`;
  $('#teller-sub').textContent =
    `uit een bibliotheek van ${t.bibliotheek} · ${t.controleren} te controleren · ${t.actielijst} op de actielijst`;

  $('#niveau-redenering').textContent = data.niveau ? data.niveau.redenering : '';
  const p = data.profiel || {};
  $('#profiel-regel').textContent =
    `proceskritikaliteit: ${p.proceskritikaliteit} · B${p.B} I${p.I} · vertrouwelijkheid: ${p.V}`;

  $('#aantal-eisen').textContent = t.eisen;
  $('#aantal-weggelaten').textContent = t.weggelaten;
  $('#aantal-controleren').textContent = t.controleren;
  $('#aantal-actielijst').textContent = t.actielijst;

  vulLijst('eisen', data.eisen || [], bouwEiskaart);
  vulLijst('weggelaten', data.weggelaten || [], (i) => bouwRij(i, 'weggelaten: '));
  vulLijst('controleren', data.controleren || [], (i) => bouwRij(i, 'controleren: '));
  vulLijst('actielijst', data.actielijst || [], (i) => bouwRij(i, 'actie: '));

  const voorstel = (data.voorstellen || [])[0];
  $('#model-tekst').textContent = voorstel
    ? voorstel.tekst
    : 'Geen voorstel in dit voorbeeld.';
  $('#model-melding').textContent = '';
}

/* ---------- laden en wisselen ---------- */

async function laadVoorbeeld(naam) {
  const antwoord = await fetch(VOORBEELDEN[naam], { cache: 'no-store' });
  if (!antwoord.ok) throw new Error('kon ' + VOORBEELDEN[naam] + ' niet laden (' + antwoord.status + ')');
  return antwoord.json();
}

async function wissel(naam) {
  $('#knop-klein').setAttribute('aria-pressed', String(naam === 'klein'));
  $('#knop-gevoelig').setAttribute('aria-pressed', String(naam === 'gevoelig'));
  try {
    const data = await laadVoorbeeld(naam);
    vulFormulier(data);
    toonUitkomst(data);
  } catch (fout) {
    $('#teller-tekst').textContent = 'Voorbeeld niet geladen';
    $('#teller-sub').textContent = String(fout.message) +
      ' — open de pagina via een lokale server, niet rechtstreeks vanaf schijf.';
  }
}

function start() {
  bouwFormulier();
  $('#knop-klein').addEventListener('click', () => wissel('klein'));
  $('#knop-gevoelig').addEventListener('click', () => wissel('gevoelig'));
  $('#knop-overnemen').addEventListener('click', () => {
    $('#model-melding').textContent =
      'Nog niet aangesloten. Straks neemt dit het voorstel over in de antwoorden, pas na jouw bevestiging.';
  });
  $('#knop-aanpassen').addEventListener('click', () => {
    $('#model-melding').textContent =
      'Nog niet aangesloten. Straks open je hier het voorstel om het per veld aan te passen.';
  });
  // Met ?voorbeeld=gevoelig open je meteen het tweede voorbeeld, en met
  // ?open=weggelaten staat die lijst meteen uitgeklapt. Handig voor schermafdrukken.
  const params = new URLSearchParams(location.search);
  const gevraagd = params.get('voorbeeld');
  const uitgeklapt = params.get('open');
  if (uitgeklapt) {
    const blok = document.getElementById('blok-' + uitgeklapt);
    if (blok) blok.open = true;
  }
  wissel(gevraagd in VOORBEELDEN ? gevraagd : 'klein');
}

document.addEventListener('DOMContentLoaded', start);
