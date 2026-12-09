/* Inkooptafel — scherm.
 *
 * Het scherm rekent niets uit en beslist niets. Het houdt de invoer bij (antwoorden, scope,
 * niveau), stuurt die bij elke wijziging naar de motor (POST /api/uitkomst) en toont wat
 * terugkomt. Welke vragen over de dienst zichtbaar zijn, komt uit het veld `vragen` van de
 * uitkomst, en dus uit de vragenboom in regels/vlaggen.yaml.
 *
 * Draait de motor niet, dan meldt het scherm hoe je hem start, en kan het nog wel de twee
 * voorbeeldbestanden in ../voorbeeld/ tonen (alleen lezen).
 *
 * Het vergelijkscherm rekent ook niets: het zet twee uitkomsten van de motor naast elkaar.
 */

'use strict';

/* ---------- vaste vragen uit de classificatietoets (data/toets.yaml) ---------- */

// Alleen de toetsvragen die het scherm toont. Andere antwoorden uit een testaankoop
// (zoals B1 of I1) blijven in de invoer staan en gaan mee naar de motor.
const VRAGEN_TOETS = [
  {
    id: 'gevolg_72u',
    vraag: 'Wat zijn de gevolgen als het proces 72 uur stilligt?',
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
    vraag: 'Is er een betrouwbare noodoplossing?',
    herkomst: 'toets.yaml · proceskritikaliteit',
    opties: [
      { waarde: 'ja', label: 'Ja' },
      { waarde: 'deels', label: 'Deels' },
      { waarde: 'nee', label: 'Nee' },
      { waarde: 'onbekend', label: 'Onbekend' }
    ]
  },
  {
    id: 'oordeel',
    vraag: 'Oordeel van de proceseigenaar: wat voor proces is dit?',
    herkomst: 'toets.yaml · proceskritikaliteit (kern of ondersteunend is een oordeel)',
    opties: [
      { waarde: 'kritiek', label: 'Kritiek' },
      { waarde: 'kern', label: 'Kern' },
      { waarde: 'ondersteunend', label: 'Ondersteunend' },
      { waarde: 'onbekend', label: 'Onbekend' }
    ]
  },
  {
    id: 'V5',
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
    vraag: 'Kan openbaarmaking iemand in levensgevaar brengen of onomkeerbare schade veroorzaken?',
    herkomst: 'toets.yaml · V3',
    opties: [
      { waarde: 'ja', label: 'Ja' },
      { waarde: 'nee', label: 'Nee' },
      { waarde: 'weet-ik-niet', label: 'Weet ik niet' }
    ]
  }
];

const JA_NEE_WEET_NIET = [
  { waarde: true, sleutel: 'ja', label: 'Ja' },
  { waarde: false, sleutel: 'nee', label: 'Nee' },
  { waarde: null, sleutel: 'weet-ik-niet', label: 'Weet ik niet' }
];

const VOORBEELDEN = {
  klein: { pad: '../voorbeeld/uitkomst-klein.json', naam: 'Voorbeeldbestand: roosterpakket' },
  gevoelig: { pad: '../voorbeeld/uitkomst-gevoelig.json', naam: 'Voorbeeldbestand: forensische applicatie' }
};

const STARTCOMMANDO = 'python app/server.py';

/* ---------- toestand ---------- */

let motorAan = false;
let testaankopen = [];         // [{naam, titel, kort, bestand}]
let bron = null;               // 'case:<naam>' of 'voorbeeld:<naam>'
let invoer = null;             // wat naar de motor gaat
let uitkomst = null;           // laatste geldige uitkomst
const cache = {};              // bron -> uitkomst (alleen onveranderde testaankopen en voorbeelden)
let rekenTeller = 0;
let redenTimer = null;

/* ---------- kleine hulpjes ---------- */

const $ = (sel) => document.querySelector(sel);

function el(tag, klas, tekst) {
  const node = document.createElement(tag);
  if (klas) node.className = klas;
  if (tekst !== undefined) node.textContent = tekst;
  return node;
}

function naamVan(data, terugval) {
  const a = data && data.aanschaf;
  if (a && a.kort) return a.kort;
  return terugval;
}

function alleenLezen() {
  return !bron || bron.startsWith('voorbeeld:');
}

function getal(x) {
  return x === null || x === undefined ? 'onbekend' : x;
}

/* ---------- praten met de motor ---------- */

class MotorFout extends Error {}          // de motor antwoordde met een fout (400)
class MotorWeg extends Error {}           // er is geen motor

async function api(pad, opties) {
  let antwoord;
  try {
    antwoord = await fetch(pad, Object.assign({ cache: 'no-store' }, opties || {}));
  } catch (e) {
    throw new MotorWeg('geen verbinding');
  }
  const soort = antwoord.headers.get('Content-Type') || '';
  if (!soort.includes('application/json')) throw new MotorWeg('geen motor op dit adres');
  const data = await antwoord.json();
  if (!antwoord.ok) {
    if (antwoord.status >= 500) throw new MotorWeg(data.fout || 'serverfout');
    throw new MotorFout(data.fout || 'De invoer klopt niet.');
  }
  return data;
}

function bereken(inv) {
  return api('/api/uitkomst', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(inv)
  });
}

async function laadVoorbeeld(naam) {
  const sleutel = 'voorbeeld:' + naam;
  if (cache[sleutel]) return cache[sleutel];
  const antwoord = await fetch(VOORBEELDEN[naam].pad, { cache: 'no-store' });
  if (!antwoord.ok) throw new Error('kon ' + VOORBEELDEN[naam].pad + ' niet laden (' + antwoord.status + ')');
  cache[sleutel] = await antwoord.json();
  return cache[sleutel];
}

async function uitkomstVan(sleutel) {
  if (sleutel === 'huidig') return uitkomst;
  if (cache[sleutel]) return cache[sleutel];
  if (sleutel.startsWith('voorbeeld:')) return laadVoorbeeld(sleutel.slice(10));
  const naam = sleutel.slice(5);
  const inv = await api('/api/testaankopen/' + encodeURIComponent(naam));
  cache[sleutel] = await bereken(inv);
  return cache[sleutel];
}

/* ---------- meldingen ---------- */

function toonMotorWeg() {
  motorAan = false;
  const strook = $('#strook-motor');
  strook.textContent = '';
  strook.append(el('strong', null, 'De motor draait niet. '));
  strook.append(document.createTextNode('Start hem vanuit de map submissions/JSHICT met '));
  strook.append(el('code', null, STARTCOMMANDO));
  strook.append(document.createTextNode(' en open daarna '));
  strook.append(el('code', null, 'http://127.0.0.1:8000/'));
  strook.append(document.createTextNode('. Tot die tijd kunt u alleen de twee voorbeeldbestanden bekijken.'));
  strook.classList.remove('verborgen');
}

function toonFout(zin) {
  const vak = $('#rekenfout');
  if (!zin) {
    vak.textContent = '';
    vak.classList.add('verborgen');
    return;
  }
  vak.textContent = '';
  vak.append(el('strong', null, 'De motor rekent niet. '), document.createTextNode(zin));
  vak.classList.remove('verborgen');
}

/* ---------- het vragenformulier ---------- */

function vraagblok({ id, vraag, uitleg, herkomst, opties, gekozen, beantwoord, opKies }) {
  const blok = el('div', 'blok-mens');
  blok.dataset.vraag = id;

  const samenvatting = el('button', 'samenvatting');
  samenvatting.type = 'button';
  const gekozenOptie = opties.find((o) => o.sleutel === gekozen);
  samenvatting.append(
    el('span', 'sam-titel', vraag),
    el('span', 'antwoord', gekozenOptie ? gekozenOptie.label : ''),
    el('span', 'wijzig', 'wijzig')
  );

  const open = el('div', 'open-deel');
  open.append(el('p', 'materiaal-label', 'Jij vult in'));
  const fieldset = el('fieldset');
  fieldset.append(el('legend', null, vraag));
  if (uitleg) fieldset.append(el('p', 'vraag-uitleg', uitleg));
  const lijst = el('div', 'opties');
  opties.forEach((optie, i) => {
    const veldId = 'veld-' + id + '-' + i;
    const rij = el('div', 'optie');
    const invoerVeld = el('input');
    invoerVeld.type = 'radio';
    invoerVeld.name = id;
    invoerVeld.id = veldId;
    invoerVeld.value = optie.sleutel;
    invoerVeld.checked = optie.sleutel === gekozen;
    invoerVeld.disabled = alleenLezen();
    const lab = el('label', null, optie.label);
    lab.setAttribute('for', veldId);
    rij.append(invoerVeld, lab);
    lijst.append(rij);
    invoerVeld.addEventListener('change', () => opKies(optie));
  });
  fieldset.append(lijst);
  open.append(fieldset);

  const voet = el('div', 'eis-voet');
  voet.append(el('span', 'merkje', herkomst));
  open.append(voet);

  blok.append(samenvatting, open);
  const dicht = beantwoord && gekozenOptie;
  samenvatting.classList.toggle('verborgen', !dicht);
  open.classList.toggle('verborgen', !!dicht);

  samenvatting.addEventListener('click', () => {
    samenvatting.classList.add('verborgen');
    open.classList.remove('verborgen');
    const eerste = open.querySelector('input:checked') || open.querySelector('input');
    if (eerste) eerste.focus();
  });
  return blok;
}

function bouwInkoop() {
  const doel = $('#vragen-inkoop');
  doel.textContent = '';
  const blok = el('div', 'blok-mens');
  blok.append(el('p', 'materiaal-label', 'Jij vult in'));
  const label = el('label', 'vraagtekst', 'Wat ga je aanschaffen?');
  label.setAttribute('for', 'veld-aanschaf');
  const veld = el('input');
  veld.type = 'text';
  veld.id = 'veld-aanschaf';
  veld.placeholder = 'Bijvoorbeeld: een roosterpakket voor 200 medewerkers';
  veld.value = (invoer && invoer.aanschaf && invoer.aanschaf.omschrijving) || '';
  veld.disabled = alleenLezen();
  veld.addEventListener('change', () => {
    invoer.aanschaf = Object.assign({}, invoer.aanschaf, { omschrijving: veld.value.trim() });
  });
  blok.append(label, veld);
  doel.append(blok);
}

function bouwToets() {
  const doel = $('#vragen-toets');
  doel.textContent = '';
  const antwoorden = (invoer && invoer.antwoorden) || {};
  VRAGEN_TOETS.forEach((v) => {
    const opties = v.opties.map((o) => ({ sleutel: o.waarde, label: o.label }));
    doel.append(vraagblok({
      id: 'toets-' + v.id,
      vraag: v.vraag,
      herkomst: v.herkomst,
      opties,
      gekozen: antwoorden[v.id],
      beantwoord: v.id in antwoorden,
      opKies: (optie) => {
        invoer.antwoorden = Object.assign({}, invoer.antwoorden, { [v.id]: optie.sleutel });
        wijziging();
      }
    }));
  });
  const getoond = new Set(VRAGEN_TOETS.map((v) => v.id));
  const overig = Object.keys(antwoorden).filter((k) => !getoond.has(k));
  if (overig.length) {
    doel.append(el('p', 'vraag-noot',
      'Ook ingevuld in deze aankoop, en meegestuurd naar de motor: ' + overig.join(', ') + '.'));
  }
}

function bouwDienst(u) {
  const doel = $('#vragen-dienst');
  doel.textContent = '';
  if (!u || !u.vragen) {
    doel.append(el('p', 'vraag-noot',
      'Bij een voorbeeldbestand zijn deze vragen niet beschikbaar. Ze komen uit de motor.'));
    return;
  }
  const scope = (invoer && invoer.scope) || {};
  u.vragen.forEach((v) => {
    const gekozen = v.vlag in scope
      ? (JA_NEE_WEET_NIET.find((o) => o.waarde === scope[v.vlag]) || JA_NEE_WEET_NIET[2]).sleutel
      : null;
    doel.append(vraagblok({
      id: 'scope-' + v.vlag,
      vraag: v.vraag,
      uitleg: v.uitleg,
      herkomst: 'vlaggen.yaml · ' + v.vlag + (v.soort === 'vervolg' ? ' · vervolgvraag' : ''),
      opties: JA_NEE_WEET_NIET,
      gekozen,
      beantwoord: v.vlag in scope,
      opKies: (optie) => {
        invoer.scope = Object.assign({}, invoer.scope, { [v.vlag]: optie.waarde });
        wijziging();
      }
    }));
  });

  // Wat de motor zelf invulde: niet gevraagd, of afgeleid uit de toets.
  const herkomst = u.scope_herkomst || {};
  const gevraagd = new Set(u.vragen.map((v) => v.vlag));
  const zelf = Object.keys(herkomst).filter((vlag) => !gevraagd.has(vlag) || herkomst[vlag] !== 'antwoord');
  if (zelf.length) {
    const blok = el('div', 'blok-regel-zacht vlag-afgeleid');
    blok.append(el('p', 'materiaal-label', 'Regel bepaalt'));
    zelf.forEach((vlag) => {
      const waarde = u.scope[vlag] === true ? 'ja' : u.scope[vlag] === false ? 'nee' : 'weet ik niet';
      const regel = el('p', 'vlag-regel');
      regel.append(el('span', 'eis-id', vlag + ' = ' + waarde), document.createTextNode(' — ' + herkomst[vlag]));
      blok.append(regel);
    });
    doel.append(blok);
  }
}

function bouwNiveau(u) {
  const keuze = $('#niveau-keuze');
  const indicatief = u && u.niveau ? (u.niveau.indicatief || u.niveau.seal) : null;
  keuze.options[0].textContent = indicatief ? `Indicatief volgen (${indicatief})` : 'Indicatief volgen';
  keuze.value = (invoer && invoer.niveau_keuze) || '';
  $('#niveau-reden').value = (invoer && invoer.niveau_reden) || '';
  $('#niveau-reden-blok').classList.toggle('verborgen', !keuze.value);
  keuze.disabled = alleenLezen();
  $('#niveau-reden').disabled = alleenLezen();
}

function bouwFormulier(u) {
  bouwInkoop();
  bouwToets();
  bouwDienst(u);
  bouwNiveau(u);
  $('#vragen-uitleg').textContent = alleenLezen()
    ? 'Dit is een voorbeeldbestand: alleen lezen. Kies een testaankoop om zelf te rekenen.'
    : 'Elke wijziging gaat meteen naar de motor. Welke vragen u ziet, bepaalt de vragenboom.';
}

/* ---------- de uitkomst ---------- */

function bouwEiskaart(eis) {
  const kaart = el('article', 'eis');
  kaart.id = 'eis-' + eis.id;
  kaart.append(el('p', 'materiaal-label', 'Regel bepaalt'));

  const titel = el('h4', 'eis-titel');
  titel.append(el('span', 'eis-id', eis.id), document.createTextNode(' — ' + eis.titel));
  kaart.append(titel);

  kaart.append(el('p', 'eis-tekst', eis.tekst));

  // Waarom deze eis erin staat: het spoor als gewone zinnen.
  if ((eis.spoor || []).length) {
    const waarom = el('ul', 'spoor');
    eis.spoor.forEach((zin) => waarom.append(el('li', null, zin)));
    kaart.append(waarom);
  }

  const voet = el('div', 'eis-voet');
  voet.append(el('span', 'bron', 'bron: ' + (eis.bron ? (eis.bron.label || eis.bron.id) : 'onbekend')));
  if (eis.status === 'wettelijk') {
    voet.append(el('span', 'scheiding', '·'));
    voet.append(el('span', 'merkje merkje-wet', 'wettelijk'));
  }
  kaart.append(voet);

  // De technische vorm, voor wie de regels wil nalopen.
  if ((eis.spoor_technisch || []).length) {
    const tech = el('details', 'spoor-technisch');
    tech.append(el('summary', null, 'technisch spoor'));
    eis.spoor_technisch.forEach((stap) => tech.append(el('code', null, stap)));
    kaart.append(tech);
  }
  return kaart;
}

function bouwRij(item, redenVoorvoegsel) {
  const rij = el('div', 'regel-rij');
  rij.id = 'eis-' + item.id;
  const titel = el('p', 'rij-titel');
  titel.append(el('span', 'eis-id', item.id), document.createTextNode(' — ' + item.titel));
  rij.append(titel);
  rij.append(el('p', 'reden', redenVoorvoegsel + (item.reden || '')));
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

// De eisen per dimensie, elk als inklapbaar blok met een teller.
function vulEisenPerDimensie(data) {
  const doel = $('#eisen');
  const open = new Set([...doel.querySelectorAll('details[open]')].map((d) => d.dataset.dim));
  doel.textContent = '';

  const eisen = data.eisen || [];
  const actielijst = data.actielijst || [];

  if (!eisen.length) {
    doel.append(el('p', 'inklap-uitleg', 'Geen.'));
    return;
  }

  window.Export.dimensiesVan(eisen).forEach((dim, index) => {
    const vanDim = eisen.filter((e) => (e.dimensie || 'overig') === dim.id);
    if (!vanDim.length) return;
    const actieVanDim = actielijst.filter((a) => (a.dimensie || null) === dim.id).length;

    const blok = el('details', 'inklap inklap-dim');
    blok.dataset.dim = dim.id;
    blok.open = open.size ? open.has(dim.id) : index === 0;

    const kop = el('summary');
    kop.append(el('span', 'summary-tekst', `${dim.label} (${vanDim.length})`));
    blok.append(kop);
    blok.append(el('p', 'inklap-uitleg',
      `${vanDim.length} naar het bestek · ${actieVanDim} naar de actielijst`));

    const vak = el('div', 'dim-vak');
    vanDim.forEach((eis) => vak.append(bouwEiskaart(eis)));
    blok.append(vak);

    doel.append(blok);
  });
}

function toonUitkomst(data) {
  const t = data.tellers || {};
  const meta = data.meta || {};

  $('#strook-voorbeeld').classList.toggle('verborgen', !meta.voorbeeld);

  $('#kruimel-kort').textContent = (data.aanschaf && data.aanschaf.kort) || '—';
  $('#kruimel-org').textContent = (data.aanschaf && data.aanschaf.organisatie) || '—';
  $('#kruimel-niveau').textContent = data.niveau ? data.niveau.seal : '—';

  $('#teller-tekst').textContent = `${t.eisen} eisen in het bestek · ${t.weggelaten} weggelaten`;
  $('#teller-sub').textContent =
    `uit een bibliotheek van ${t.bibliotheek} · ${t.controleren} te controleren · ${t.actielijst} regelt u zelf`;

  const n = data.niveau || {};
  $('#niveau-redenering').textContent = n.redenering ? `${n.seal} (${n.herkomst}). ${n.redenering}` : '';
  const p = data.profiel || {};
  // Dezelfde woorden als in het geëxporteerde document: geen kale letters B en I.
  $('#profiel-regel').textContent =
    `proceskritikaliteit: ${p.proceskritikaliteit} · beschikbaarheid ${getal(p.B)} · ` +
    `integriteit ${getal(p.I)} · vertrouwelijkheid: ${p.V}`;

  $('#aantal-eisen').textContent = t.eisen;
  $('#aantal-weggelaten').textContent = t.weggelaten;
  $('#aantal-controleren').textContent = t.controleren;
  $('#aantal-actielijst').textContent = t.actielijst;

  vulEisenPerDimensie(data);
  vulLijst('weggelaten', data.weggelaten || [],
    (i) => bouwRij(i, i.soort === 'niveau' ? 'door het niveau: ' : 'gaat niet over deze aankoop: '));
  vulLijst('controleren', data.controleren || [], (i) => bouwRij(i, ''));
  vulLijst('actielijst', data.actielijst || [], (i) => bouwRij(i, ''));

  wisUitleg();
}

/* ---------- uitleg in gewone taal (plek B, GreenPT) ---------- */

// De uitleg hoort bij één uitkomst. Verandert de uitkomst, dan verdwijnt de oude uitleg.
function wisUitleg() {
  $('#model-tekst').textContent = '';
  $('#model-melding').textContent = '';
  $('#model-melding').classList.remove('melding-fout');
  const knop = $('#knop-uitleg');
  knop.disabled = alleenLezen();
  knop.title = alleenLezen() ? 'Alleen bij een uitkomst van de motor, niet bij een voorbeeldbestand.' : '';
}

function naarEis(id) {
  const doel = document.getElementById('eis-' + id);
  if (!doel) return;
  let ouder = doel.parentElement;
  while (ouder) {
    if (ouder.tagName === 'DETAILS') ouder.open = true;
    ouder = ouder.parentElement;
  }
  doel.scrollIntoView({ behavior: 'smooth', block: 'center' });
  doel.classList.remove('opgelicht');
  void doel.offsetWidth;  // de animatie opnieuw starten
  doel.classList.add('opgelicht');
}

function toonUitleg(u) {
  const doel = $('#model-tekst');
  doel.textContent = '';
  const melding = $('#model-melding');
  melding.classList.toggle('melding-fout', u.status !== 'ok');
  if (u.status !== 'ok') {
    melding.textContent = u.melding || 'Uitleg niet beschikbaar.';
    return;
  }
  melding.textContent = u.nepmodel
    ? 'Let op: dit komt van een NEPMODEL (vaste zinnen, geen GreenPT). Alleen om de vorm te laten zien.'
    : `Uitleg door ${u.model}. Gecontroleerd: elk genoemd eis-ID staat in de uitkomst.`;
  doel.append(el('p', 'uitleg-samenvatting', u.samenvatting));
  (u.alineas || []).forEach((a) => {
    const blok = el('div', 'uitleg-alinea');
    blok.append(el('p', null, a.tekst));
    const verwijzingen = el('p', 'uitleg-ids');
    verwijzingen.append(el('span', 'uitleg-ids-label', 'gaat over: '));
    a.eis_ids.forEach((id, i) => {
      if (i) verwijzingen.append(document.createTextNode(' · '));
      const link = el('a', 'eis-id', id);
      link.href = '#eis-' + id;
      link.addEventListener('click', (e) => { e.preventDefault(); naarEis(id); });
      verwijzingen.append(link);
    });
    blok.append(verwijzingen);
    doel.append(blok);
  });
}

async function vraagUitleg() {
  if (!uitkomst || alleenLezen()) return;
  const knop = $('#knop-uitleg');
  const gevraagdVoor = uitkomst;
  knop.disabled = true;
  $('#model-tekst').textContent = '';
  $('#model-melding').classList.remove('melding-fout');
  $('#model-melding').textContent = 'Bezig met de uitleg…';
  try {
    const u = await api('/api/uitleg', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(gevraagdVoor)
    });
    if (gevraagdVoor !== uitkomst) return;  // intussen opnieuw gerekend: deze uitleg hoort er niet meer bij
    toonUitleg(u);
  } catch (fout) {
    toonUitleg({ status: 'fout', melding: fout instanceof MotorWeg
      ? 'Uitleg niet beschikbaar: er is geen verbinding met de server.'
      : 'Uitleg niet beschikbaar: ' + fout.message });
  } finally {
    knop.disabled = alleenLezen();
  }
}

/* ---------- rekenen ---------- */

async function reken() {
  if (alleenLezen() || !invoer) return;
  const mijn = ++rekenTeller;
  $('#uitkomst').setAttribute('aria-busy', 'true');
  try {
    const u = await bereken(invoer);
    if (mijn !== rekenTeller) return;     // een nieuwere berekening is onderweg
    uitkomst = u;
    toonFout(null);
    toonUitkomst(u);
    bouwDienst(u);
    bouwNiveau(u);
  } catch (fout) {
    if (mijn !== rekenTeller) return;
    if (fout instanceof MotorWeg) {
      toonMotorWeg();
      toonFout('Er is geen verbinding met de motor.');
    } else {
      toonFout(fout.message);
    }
  } finally {
    if (mijn === rekenTeller) $('#uitkomst').removeAttribute('aria-busy');
  }
}

function wijziging() {
  // De invoer wijkt nu af van de testaankoop: niet meer uit de cache vergelijken.
  reken();
}

/* ---------- een testaankoop of voorbeeld kiezen ---------- */

async function kies(sleutel) {
  bron = sleutel;
  $('#keuze-case').value = sleutel;
  toonFout(null);
  try {
    if (sleutel.startsWith('voorbeeld:')) {
      const data = await laadVoorbeeld(sleutel.slice(10));
      invoer = { aanschaf: data.aanschaf, antwoorden: data.antwoorden || {}, scope: data.scope || {} };
      uitkomst = data;
      bouwFormulier(null);
      toonUitkomst(data);
      return;
    }
    const naam = sleutel.slice(5);
    invoer = await api('/api/testaankopen/' + encodeURIComponent(naam));
    invoer.antwoorden = invoer.antwoorden || {};
    invoer.scope = invoer.scope || {};
    bouwFormulier(null);
    const u = await bereken(invoer);
    cache[sleutel] = u;
    uitkomst = u;
    bouwFormulier(u);
    toonUitkomst(u);
  } catch (fout) {
    if (fout instanceof MotorWeg) {
      toonMotorWeg();
      return kies('voorbeeld:klein');
    }
    toonFout(fout.message);
  }
}

function vulKeuzelijst(lijst, metHuidig) {
  lijst.textContent = '';
  if (metHuidig) {
    const optie = el('option', null, 'Wat nu op het scherm staat');
    optie.value = 'huidig';
    lijst.append(optie);
  }
  if (testaankopen.length) {
    const groep = el('optgroup');
    groep.label = 'Testaankopen (berekend door de motor)';
    testaankopen.forEach((t) => {
      const optie = el('option', null, t.titel);
      optie.value = 'case:' + t.naam;
      groep.append(optie);
    });
    lijst.append(groep);
  }
  const groep = el('optgroup');
  groep.label = 'Voorbeeldbestanden (niet berekend)';
  Object.keys(VOORBEELDEN).forEach((naam) => {
    const optie = el('option', null, VOORBEELDEN[naam].naam);
    optie.value = 'voorbeeld:' + naam;
    groep.append(optie);
  });
  lijst.append(groep);
}

/* ---------- vergelijken ---------- */

const PLAATS = { eisen: 'in het bestek', actielijst: 'op de actielijst', controleren: 'te controleren' };

// Alles wat blijft staan: bestek, actielijst en controleren. Per eis: waar hij staat.
function blijftVan(data) {
  const kaart = new Map();
  Object.keys(PLAATS).forEach((k) => (data[k] || []).forEach((item) => kaart.set(item.id, { item, plaats: k })));
  return kaart;
}

function redenInAnder(ander, id) {
  const weg = (ander.weggelaten || []).find((w) => w.id === id);
  if (weg) return 'daar weggelaten: ' + weg.reden;
  return 'daar niet in de uitkomst';
}

function bouwVerschilRij(info, ander) {
  const eis = info.item;
  const rij = el('div', 'regel-rij');
  const titel = el('p', 'rij-titel');
  titel.append(el('span', 'eis-id', eis.id), document.createTextNode(' — ' + eis.titel));
  rij.append(titel);
  rij.append(el('p', 'reden', 'hier: ' + PLAATS[info.plaats] +
    (info.plaats === 'controleren' && eis.reden ? ' — ' + eis.reden : '')));
  rij.append(el('p', 'reden', redenInAnder(ander, eis.id)));
  if (eis.status === 'wettelijk') {
    const voet = el('div', 'eis-voet');
    voet.append(el('span', 'merkje merkje-wet', 'wettelijk'));
    rij.append(voet);
  }
  return rij;
}

function tellerRegel(t) {
  return `${t.eisen} in het bestek · ${t.actielijst} zelf regelen · ${t.controleren} te controleren · ${t.weggelaten} weggelaten`;
}

async function toonVergelijking() {
  $('#vergelijk-melding').textContent = 'Bezig met rekenen…';
  let a;
  let b;
  try {
    [a, b] = await Promise.all([uitkomstVan($('#keuze-a').value), uitkomstVan($('#keuze-b').value)]);
  } catch (fout) {
    $('#vergelijk-melding').textContent = 'Kon niet vergelijken: ' + fout.message;
    return;
  }
  $('#vergelijk-melding').textContent = '';
  if (!a || !b) return;

  $('#titel-a').textContent = naamVan(a, 'Links') + ' · ' + (a.niveau ? a.niveau.seal : '—');
  $('#sub-a').textContent = tellerRegel(a.tellers || {});
  $('#titel-b').textContent = naamVan(b, 'Rechts') + ' · ' + (b.niveau ? b.niveau.seal : '—');
  $('#sub-b').textContent = tellerRegel(b.tellers || {});

  const blijftA = blijftVan(a);
  const blijftB = blijftVan(b);
  const alleenA = [...blijftA.values()].filter((i) => !blijftB.has(i.item.id));
  const alleenB = [...blijftB.values()].filter((i) => !blijftA.has(i.item.id));

  $('#aantal-alleen-a').textContent = alleenA.length;
  $('#aantal-alleen-b').textContent = alleenB.length;

  vulLijst('alleen-a', alleenA, (info) => bouwVerschilRij(info, b));
  vulLijst('alleen-b', alleenB, (info) => bouwVerschilRij(info, a));

  const gelijk = [...blijftA.keys()].filter((id) => blijftB.has(id)).length;
  $('#vergelijk-gelijk').textContent =
    `${gelijk} eisen blijven in allebei staan (in het bestek, op de actielijst of te controleren). ` +
    'Alleen de verschillen staan hierboven.';
}

function naarVergelijking(links, rechts) {
  vulKeuzelijst($('#keuze-a'), true);
  vulKeuzelijst($('#keuze-b'), true);
  $('#keuze-a').value = links || 'huidig';
  const standaardRechts = testaankopen.length
    ? (bron === 'case:ggd-forensisch' ? 'case:bag-purmerend-seal3' : 'case:ggd-forensisch')
    : 'voorbeeld:gevoelig';
  $('#keuze-b').value = rechts || standaardRechts;
  if (!$('#keuze-b').value) $('#keuze-b').selectedIndex = 1;
  $('#hoofdweergave').classList.add('verborgen');
  $('#vergelijking').classList.remove('verborgen');
  $('#knop-terug').focus();
  return toonVergelijking();
}

function terugNaarScherm() {
  $('#vergelijking').classList.add('verborgen');
  $('#hoofdweergave').classList.remove('verborgen');
  $('#knop-vergelijk').focus();
}

/* ---------- exporteren ---------- */

function bestandsnaamVan(data) {
  const kort = naamVan(data, 'uitkomst').toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const niveau = data.niveau ? data.niveau.seal.toLowerCase() : 'niveau';
  return `eisen-${kort}-${niveau}.md`;
}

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

function wisselExportmenu(open) {
  const menu = $('#exportmenu');
  const knop = $('#knop-export');
  const zichtbaar = open === undefined ? menu.classList.contains('verborgen') : open;
  menu.classList.toggle('verborgen', !zichtbaar);
  knop.setAttribute('aria-expanded', String(zichtbaar));
}

/* ---------- start ---------- */

async function start() {
  try {
    testaankopen = await api('/api/testaankopen');
    motorAan = true;
  } catch (fout) {
    testaankopen = [];
    toonMotorWeg();
  }
  vulKeuzelijst($('#keuze-case'), false);

  $('#keuze-case').addEventListener('change', (e) => kies(e.target.value));
  $('#keuze-a').addEventListener('change', toonVergelijking);
  $('#keuze-b').addEventListener('change', toonVergelijking);
  $('#knop-vergelijk').addEventListener('click', () => naarVergelijking());
  $('#knop-terug').addEventListener('click', terugNaarScherm);

  $('#niveau-keuze').addEventListener('change', (e) => {
    if (e.target.value) invoer.niveau_keuze = e.target.value;
    else { delete invoer.niveau_keuze; delete invoer.niveau_reden; $('#niveau-reden').value = ''; }
    $('#niveau-reden-blok').classList.toggle('verborgen', !e.target.value);
    wijziging();
  });
  $('#niveau-reden').addEventListener('input', (e) => {
    invoer.niveau_reden = e.target.value;
    clearTimeout(redenTimer);
    redenTimer = setTimeout(wijziging, 600);
  });

  $('#knop-export').addEventListener('click', () => wisselExportmenu());
  $('#knop-markdown').addEventListener('click', () => { wisselExportmenu(false); downloadMarkdown(); });
  $('#knop-print').addEventListener('click', () => { wisselExportmenu(false); window.print(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') wisselExportmenu(false); });

  $('#knop-uitleg').addEventListener('click', vraagUitleg);
  if (motorAan) {
    // Alleen de vaste zin over wat er verstuurd wordt; er gaat nog niets naar buiten.
    try {
      const info = await api('/api/uitleg');
      $('#model-verstuurd').textContent = info.verstuurd + ' Er gaat pas iets naar buiten als u klikt.';
      if (info.nepmodel) {
        $('#model-stempel').textContent = 'NEPMODEL AAN: geen GreenPT, vaste zinnen';
        $('#modelblok').classList.add('nepmodel');
      }
    } catch (fout) { /* de knop meldt het zelf als er iets mis is */ }
  }

  // Adressen voor schermafdrukken en controle:
  //   ?case=ggd-forensisch            opent die testaankoop
  //   ?voorbeeld=gevoelig             opent een voorbeeldbestand
  //   ?open=controleren               klapt die lijst meteen uit (ook weggelaten, actielijst)
  //   ?weergave=vergelijk&a=..&b=..   opent het vergelijkscherm (a en b: naam van een testaankoop)
  //   ?export=md                      zet de Markdown-uitvoer zichtbaar in de pagina
  const params = new URLSearchParams(location.search);
  const casus = params.get('case');
  const voorbeeld = params.get('voorbeeld');
  let eerste = testaankopen.length ? 'case:' + testaankopen[0].naam : 'voorbeeld:klein';
  if (casus && testaankopen.some((t) => t.naam === casus)) eerste = 'case:' + casus;
  else if (voorbeeld && VOORBEELDEN[voorbeeld]) eerste = 'voorbeeld:' + voorbeeld;
  await kies(eerste);

  const uitgeklapt = params.get('open');
  if (uitgeklapt) {
    const blok = document.getElementById('blok-' + uitgeklapt);
    if (blok) blok.open = true;
  }
  if (params.get('weergave') === 'vergelijk') {
    const a = params.get('a');
    const b = params.get('b');
    await naarVergelijking(a ? 'case:' + a : null, b ? 'case:' + b : null);
  }
  if (params.get('export') === 'md' && uitkomst) {
    const dump = $('#md-dump');
    dump.textContent = window.Export.maakMarkdown(uitkomst);
    dump.classList.remove('verborgen');
  }
  document.body.dataset.klaar = 'ja';
}

document.addEventListener('DOMContentLoaded', start);
