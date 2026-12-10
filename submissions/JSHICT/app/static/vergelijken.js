/* SOVRA · gemaakt door JSHICT · https://jshict.nl */
/* Inkooptafel — het scherm 'Offertes vergelijken' (vergelijken.html).
 *
 * Dit scherm beslist niets en rekent niets uit. De server telt per leverancier volgens de vaste
 * regels uit regels/vergelijken.yaml; hier worden die tellingen alleen getoond. Er is geen cijfer,
 * geen ranglijst en geen oordeel per leverancier. De volgorde is de volgorde van toevoegen.
 *
 * Nodig vooraf: gedeeld.js (api, MotorWeg).
 */

'use strict';

const $ = (s) => document.querySelector(s);

function el(naam, klas, tekst) {
  const e = document.createElement(naam);
  if (klas) e.className = klas;
  if (tekst !== undefined && tekst !== null) e.textContent = String(tekst);
  return e;
}

// De vijf statussen uit het contract, in vaste volgorde, met de woorden voor het scherm.
const STATUSSEN = [
  { status: 'aangetoond', label: 'Aangetoond', lang: 'Aangetoond (ja, met bewijs)' },
  { status: 'ja_zonder_bewijs', label: 'Ja, zonder bewijs', lang: 'Ja, zonder bewijs' },
  { status: 'deels', label: 'Deels', lang: 'Deels' },
  { status: 'nee', label: 'Nee', lang: 'Nee' },
  { status: 'niet_beantwoord', label: 'Niet beantwoord', lang: 'Niet beantwoord' }
];
const STATUS_LABEL = Object.fromEntries(STATUSSEN.map((s) => [s.status, s.label]));

const GEEN_SERVER = 'Er is geen verbinding met de tool. Start de server en laad de pagina opnieuw.';

let aanvragen = [];
let gekozenId = null;
let vergelijking = null;
let open = new Set();          // eisen waarvan toelichting en bewijs zijn uitgeklapt

function melding(tekst) {
  const doel = $('#melding');
  doel.textContent = tekst || '';
  doel.classList.toggle('verborgen', !tekst);
}

function foutTekst(fout) {
  return fout instanceof MotorWeg ? GEEN_SERVER : (fout.message || String(fout));
}

function datumTijd(iso) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  return d.toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric' }) + ', ' +
    d.toLocaleTimeString('nl-NL', { hour: '2-digit', minute: '2-digit' });
}

function merkje(status) {
  const m = el('span', 'status status-' + status, STATUS_LABEL[status] || status);
  return m;
}

/* ---------- de aanvragen ---------- */

async function laadAanvragen(voorkeur) {
  aanvragen = await api('/api/aanvragen');
  const keuze = $('#keuze-aanvraag');
  keuze.textContent = '';
  aanvragen.forEach((a) => {
    const o = el('option', null, `${a.naam} · ${a.organisatie || 'organisatie onbekend'} · ${a.niveau || ''} · ${datumTijd(a.tijd)}`);
    o.value = String(a.id);
    keuze.append(o);
  });
  const leeg = aanvragen.length === 0;
  $('#geen-aanvragen').classList.toggle('verborgen', !leeg);
  $('#aanvraag-rij').classList.toggle('verborgen', leeg);
  ['#blok-toevoegen', '#blok-overzicht', '#blok-eisen'].forEach((s) => $(s).classList.toggle('verborgen', true));
  if (leeg) return;
  const wil = aanvragen.find((a) => String(a.id) === String(voorkeur));
  // Zonder voorkeur: de laatst opgeslagen aanvraag.
  const kies = wil || aanvragen.reduce((x, y) => (y.id > x.id ? y : x));
  keuze.value = String(kies.id);
  await kiesAanvraag(kies.id);
}

async function kiesAanvraag(id) {
  gekozenId = id;
  open = new Set();
  $('#upload-uitkomst').classList.add('verborgen');
  $('#blok-toevoegen').classList.remove('verborgen');
  await laadVergelijking();
}

async function laadVergelijking() {
  vergelijking = await api('/api/aanvraag/' + encodeURIComponent(gekozenId) + '/vergelijking');
  if (vergelijking.regels) $('#telregels').textContent = vergelijking.regels;
  const n = (vergelijking.leveranciers || []).length;
  const aantalEisen = (vergelijking.eisen || []).length;
  $('#aanvraag-info').textContent = `${aantalEisen} eisen in de vragenlijst. ` +
    (n === 0 ? 'Nog geen antwoord van een leverancier.' : n === 1 ? '1 leverancier toegevoegd.' : `${n} leveranciers toegevoegd.`);
  $('#blok-overzicht').classList.toggle('verborgen', n === 0);
  $('#blok-eisen').classList.toggle('verborgen', n === 0);
  if (n === 0) return;
  bouwKolommen();
  bouwTabel();
}

/* ---------- het overzicht: per leverancier een kolom ---------- */

function bouwKolommen() {
  const doel = $('#kolommen');
  doel.textContent = '';
  vergelijking.leveranciers.forEach((lev) => {
    const t = lev.telling || {};
    const kolom = el('article', 'kolom');
    kolom.setAttribute('aria-label', lev.naam);
    kolom.append(el('h3', null, lev.naam));
    kolom.append(el('p', 'kolom-totaal', `Van de ${t.totaal} eisen:`));
    const lijst = el('dl', 'telling');
    STATUSSEN.forEach((s) => {
      const rij = el('div', 'telling-rij');
      const dt = el('dt');
      dt.append(merkje(s.status));
      rij.append(dt, el('dd', null, t[s.status] === undefined ? '–' : t[s.status]));
      lijst.append(rij);
    });
    kolom.append(lijst);

    const wet = lev.wettelijk_niet_aangetoond || [];
    const blok = el('div', 'wettelijk' + (wet.length ? ' wettelijk-open' : ''));
    blok.append(el('p', 'wettelijk-kop', 'Wettelijke eisen niet aangetoond: ' + wet.length));
    if (wet.length) {
      const ids = el('ul', 'wettelijk-ids');
      wet.forEach((id) => {
        const li = el('li');
        const a = el('a', 'utrecht-link utrecht-link--html-a', id);
        a.href = '#rij-' + id;
        a.addEventListener('click', (e) => {
          e.preventDefault();
          toonEis(id);
        });
        li.append(a);
        ids.append(li);
      });
      blok.append(ids);
      blok.append(el('p', 'wettelijk-noot', 'Een wettelijke eis moet hoe dan ook geregeld zijn. Lees deze antwoorden na.'));
    }
    kolom.append(blok);
    doel.append(kolom);
  });
}

// Spring vanuit het overzicht naar een eis in de tabel; de filters gaan uit als ze hem verbergen.
function toonEis(id) {
  if (!document.getElementById('rij-' + id)) {
    $('#filter-verschillen').checked = false;
    $('#filter-wettelijk').checked = false;
  }
  open.add(id);
  bouwTabel();
  const rij = document.getElementById('rij-' + id);
  if (!rij) return;
  rij.scrollIntoView({ block: 'center' });
  const knop = rij.querySelector('button');
  if (knop) knop.focus();
}

/* ---------- de tabel per eis ---------- */

function verschilt(eis) {
  const soorten = new Set(vergelijking.leveranciers.map((l) => ((eis.per_leverancier || {})[String(l.id)] || {}).status || 'niet_beantwoord'));
  return soorten.size > 1;
}

function bouwTabel() {
  const levs = vergelijking.leveranciers;
  const thead = $('#eisen-thead');
  thead.textContent = '';
  const kop = el('tr', 'utrecht-table__row');
  ['Eis', ...levs.map((l) => l.naam)].forEach((t) => {
    const th = el('th', 'utrecht-table__header-cell', t);
    th.scope = 'col';
    kop.append(th);
  });
  thead.append(kop);

  const alleenVerschil = $('#filter-verschillen').checked;
  const alleenWet = $('#filter-wettelijk').checked;
  const alle = vergelijking.eisen || [];
  const rijen = alle.filter((e) => (!alleenVerschil || verschilt(e)) && (!alleenWet || e.wettelijk));
  const lijf = $('#eisen-tbody');
  lijf.textContent = '';
  rijen.forEach((eis) => {
    const isOpen = open.has(eis.eis);
    const tr = el('tr', 'utrecht-table__row eis-rij');
    tr.id = 'rij-' + eis.eis;
    const th = el('th', 'utrecht-table__cell eis-cel');
    th.scope = 'row';
    const knop = el('button', 'eis-knop');
    knop.type = 'button';
    knop.setAttribute('aria-expanded', String(isOpen));
    knop.setAttribute('aria-controls', 'detail-' + eis.eis);
    const pijl = el('span', 'pijl');
    pijl.setAttribute('aria-hidden', 'true');
    pijl.textContent = isOpen ? '▾' : '▸';
    const tekst = el('span', 'eis-tekst');
    tekst.append(el('span', 'eis-id', eis.eis), el('span', 'eis-titel', eis.titel));
    if (eis.wettelijk) tekst.append(el('span', 'wet-merk', 'Wettelijk'));
    knop.append(pijl, tekst);
    knop.append(el('span', 'sr-only', isOpen ? ' — toelichting en bewijs verbergen' : ' — toelichting en bewijs tonen'));
    knop.addEventListener('click', () => {
      if (open.has(eis.eis)) open.delete(eis.eis); else open.add(eis.eis);
      bouwTabel();
      const nieuw = document.querySelector('#rij-' + CSS.escape(eis.eis) + ' button');
      if (nieuw) nieuw.focus();
    });
    th.append(knop);
    tr.append(th);
    levs.forEach((l) => {
      const a = (eis.per_leverancier || {})[String(l.id)] || { status: 'niet_beantwoord' };
      const td = el('td', 'utrecht-table__cell');
      const m = merkje(a.status);
      // Bij hover: toelichting en bewijs. Wie niet kan hoveren, klapt de rij uit.
      const delen = [a.toelichting ? 'Toelichting: ' + a.toelichting : '', a.bewijs ? 'Bewijs: ' + a.bewijs : ''].filter(Boolean);
      if (delen.length) m.title = delen.join('\n');
      td.append(m);
      tr.append(td);
    });
    lijf.append(tr);

    if (isOpen) {
      const detail = el('tr', 'utrecht-table__row detail-rij');
      detail.id = 'detail-' + eis.eis;
      detail.append(el('td', 'utrecht-table__cell detail-leeg'));
      levs.forEach((l) => {
        const a = (eis.per_leverancier || {})[String(l.id)] || {};
        const td = el('td', 'utrecht-table__cell detail-cel');
        const dl = el('dl', 'detail');
        dl.append(el('dt', null, 'Toelichting'), el('dd', a.toelichting ? null : 'geen', a.toelichting || 'Geen toelichting.'));
        dl.append(el('dt', null, 'Bewijs'), el('dd', a.bewijs ? null : 'geen', a.bewijs || 'Geen bewijs genoemd.'));
        td.append(dl);
        detail.append(td);
      });
      lijf.append(detail);
    }
  });
  $('#geen-rijen').classList.toggle('verborgen', rijen.length > 0);
  $('#filter-stand').textContent = rijen.length === alle.length
    ? `${alle.length} eisen`
    : `${rijen.length} van de ${alle.length} eisen`;
}

/* ---------- een antwoord toevoegen ---------- */

function leesBestand(bestand) {
  return new Promise((klaar, mis) => {
    const lezer = new FileReader();
    lezer.onload = () => klaar(String(lezer.result));
    lezer.onerror = () => mis(new Error('Het bestand kon niet gelezen worden.'));
    lezer.readAsText(bestand, 'utf-8');
  });
}

function toonUpload(naam, uitkomst) {
  const doel = $('#upload-uitkomst');
  doel.textContent = '';
  const fouten = uitkomst.fouten || [];
  doel.append(el('p', 'upload-kop', `${naam} is toegevoegd. ${uitkomst.gelezen} ${uitkomst.gelezen === 1 ? 'antwoord' : 'antwoorden'} gelezen.` +
    (fouten.length ? ` ${fouten.length} ${fouten.length === 1 ? 'regel is' : 'regels zijn'} overgeslagen:` : '')));
  if (fouten.length) {
    const lijst = el('ul', 'upload-fouten');
    fouten.forEach((f) => lijst.append(el('li', null, `Regel ${f.regel}: ${f.reden}`)));
    doel.append(lijst);
  }
  doel.classList.remove('verborgen');
}

async function voegToe(e) {
  e.preventDefault();
  const naamVeld = $('#veld-leverancier');
  const bestandVeld = $('#veld-bestand');
  const naam = naamVeld.value.trim();
  const bestand = bestandVeld.files && bestandVeld.files[0];
  if (!naam) { melding('Vul de naam van de leverancier in.'); naamVeld.focus(); return; }
  if (!bestand) { melding('Kies het ingevulde bestand van de leverancier.'); bestandVeld.focus(); return; }
  const knop = $('#knop-toevoegen');
  knop.disabled = true;
  try {
    const csv = await leesBestand(bestand);
    const uitkomst = await api('/api/aanvraag/' + encodeURIComponent(gekozenId) + '/leverancier', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ naam, csv }) });
    melding('');
    naamVeld.value = '';
    bestandVeld.value = '';
    toonUpload(naam, uitkomst);
    await laadVergelijking();
  } catch (fout) {
    melding('Het antwoord is niet toegevoegd. ' + foutTekst(fout));
  } finally {
    knop.disabled = false;
  }
}

/* ---------- start ---------- */

async function start() {
  $('#keuze-aanvraag').addEventListener('change', (e) => {
    kiesAanvraag(Number(e.target.value)).catch((fout) => melding(foutTekst(fout)));
  });
  $('#formulier-leverancier').addEventListener('submit', voegToe);
  $('#filter-verschillen').addEventListener('change', bouwTabel);
  $('#filter-wettelijk').addEventListener('change', bouwTabel);
  try {
    await laadAanvragen(new URLSearchParams(location.search).get('aanvraag'));
  } catch (fout) {
    melding(foutTekst(fout));
  }
  document.body.dataset.klaar = 'ja';
}

start();
