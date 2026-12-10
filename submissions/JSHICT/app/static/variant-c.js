/* SOVRA · gemaakt door JSHICT · https://jshict.nl */
/* Inkooptafel — het hoofdscherm (index.html, eerder 'indeling C'): alles op één scherm,
 * zonder te scrollen.
 *
 * Dit bestand beslist niets. Het houdt de invoer bij, stuurt die
 * bij elk antwoord naar de motor (POST /api/uitkomst) en toont wat terugkomt. Zoeken, filteren
 * en bladeren gebeurt alleen in de lijst die de motor gaf: de tellers blijven die van de motor.
 *
 * Hoe het scherm werkt:
 *   - de pagina is precies zo hoog als het scherm; alleen de vragenkolom scrolt zelf;
 *   - beantwoorde vragen zijn compacte regels, alleen de open vraag is groot;
 *   - de lijst eisen heeft paginering; hoeveel er op een pagina passen, meet het scherm zelf;
 *   - een eis opent in een zijpaneel, zodat de lijst niet langer wordt. Hetzelfde paneel toont
 *     'Waarom dit niveau?', de uitleg van het model en de vergelijking.
 *
 * Nodig vooraf: export.js (Markdown) en gedeeld.js (toetsvragen, api, bereken, hulpjes).
 *
 * Adressen voor schermafdrukken en controle:
 *   ?case=ggd-forensisch     opent die testaankoop
 *   ?stap=3                  opent die vraag (1 is de eerste)
 *   ?lijst=actielijst        opent dat tabblad: eisen, actielijst, controleren, weggelaten
 *   ?blad=2                  opent die pagina van de lijst
 *   ?eis=SVB-B-DS-01         opent die eis in het zijpaneel
 */

'use strict';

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
let blad = 1;                  // welke pagina van de lijst
let perBlad = 0;               // hoeveel eisen er op een pagina passen (gemeten)
let paneelSoort = null;        // wat het zijpaneel toont: eis, niveau, model of vergelijk
let paneelEis = null;          // id van de eis in het zijpaneel
let nootOpen = false;          // staat de uitleg over overslaan open?
let wijziging = '';            // wat het laatste antwoord veranderde, als zin
let veranderd = new Set();     // welke getallen en tabbladen daardoor even oplichten
const cache = {};              // naam -> uitkomst van een onveranderde testaankoop
let kwesties = [];             // de drie inkoopkwesties voor de demo (kwesties.json)
let ibdLijst = null;          // de IBD-lijst met kritieke processen (GET /api/ibd-processen)
let formeelWeetNiet = false;   // 'weet ik niet' bij formeel_kritiek: gaat NIET naar de motor

// Op een breed en hoog genoeg scherm staat alles vast op één scherm. Anders staat het onder
// elkaar en scrolt de pagina gewoon. Dezelfde grens staat in variant-c.css.
const VAST = window.matchMedia('(min-width: 981px) and (min-height: 600px)');
const RIJ_HOOGTE = 44;         // hoogte van één eis in de lijst, in px (zelfde als in de css)
const RIJ_TUSSEN = 6;
const PER_BLAD_SMAL = 8;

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
  rechts: '<path d="M9 6l6 6-6 6"/>',
  links: '<path d="M15 6l-6 6 6 6"/>',
  vink: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  potlood: '<path d="M4 20l1-4L16 5l3 3L8 19z"/><path d="M14 7l3 3"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><path d="M12 7.3v.2"/>',
  model: '<path d="M4 5h16v11H10l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>',
  'let-op': '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5"/><path d="M12 17.2v.2"/>'
};

function icoon(naam, klas) {
  const span = el('span');
  span.innerHTML = '<svg class="icoon' + (klas ? ' ' + klas : '') + '" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
    'aria-hidden="true" focusable="false">' + ICONEN[naam] + '</svg>';
  return span.firstChild;
}

function knop(klas, tekst, opKlik) {
  const b = el('button', klas, tekst);
  b.type = 'button';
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
    waarde: (invoer.aanschaf && invoer.aanschaf.omschrijving) || ''
  }];
  VRAGEN_TOETS.forEach((v) => lijstVragen.push(toetsVraag(v)));
  ((uitkomst && uitkomst.vragen) || []).forEach((v) => {
    const scope = invoer.scope || {};
    const beantwoord = v.vlag in scope;
    lijstVragen.push({
      sleutel: 'scope-' + v.vlag,
      soort: 'scope',
      vlag: v.vlag,
      vraag: v.vraag,
      uitleg: v.uitleg,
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

// Het gekozen IBD-proces, of null (niets gekozen of 'Staat er niet bij').
function ibdProces() {
  const nr = invoer && invoer.ibd_proces;
  if (nr == null || nr === IBD_GEEN || !ibdLijst) return null;
  return ibdLijst.processen.find((p) => p.nr === nr) || null;
}

// Eén vraag uit VRAGEN_TOETS zoals het scherm hem toont. Twee vragen zijn anders dan de toets:
// het IBD-proces (een keuzelijst, staat in invoer.ibd_proces) en formeel_kritiek (alleen 'ja'
// geeft true; 'weet ik niet' gaat niet naar de motor).
function toetsVraag(v) {
  const antwoorden = invoer.antwoorden || {};
  const proces = ibdProces();
  const basis = { sleutel: 'toets-' + v.id, soort: v.soort || 'toets', id: v.id, vraag: v.vraag,
    uitleg: v.uitleg, noot: v.noot };
  if (v.soort === 'ibd') {
    const opties = ((ibdLijst && ibdLijst.processen) || []).map((p) => (
      { sleutel: String(p.nr), waarde: p.nr, label: p.nr + '. ' + p.proces, groep: p.domein }));
    opties.push({ sleutel: IBD_GEEN, waarde: IBD_GEEN, label: 'Staat er niet bij' });
    const beantwoord = invoer.ibd_proces != null;
    return Object.assign(basis, { opties, beantwoord, gekozen: beantwoord ? String(invoer.ibd_proces) : undefined,
      melding: proces && ibdLijst ? ibdLijst.melding : null });
  }
  const opties = v.opties.map((o) => ({ sleutel: o.waarde, waarde: o.waarde, label: o.label }));
  if (v.soort === 'formeel') {
    const w = antwoorden.formeel_kritiek;
    const gekozen = w === true ? 'ja' : (w === false ? 'nee' : (formeelWeetNiet ? 'weet-ik-niet' : undefined));
    return Object.assign(basis, { opties, beantwoord: gekozen !== undefined, gekozen,
      melding: proces && ibdLijst ? ibdLijst.melding : null });
  }
  // Bij de uitvalvraag: wat de IBD voor het gekozen proces noemt. Alleen een hint, geen antwoord.
  let hint = v.id === 'B3' && proces ? 'De IBD noemt voor dit proces: ' + proces.RTO.tekst + '.' : null;
  // In de toets gaat het oordeel van de proceseigenaar vóór de formele aanwijzing.
  if (v.id === 'oordeel' && antwoorden.formeel_kritiek === true) {
    hint = 'U gaf aan dat het proces formeel als kritiek is aangewezen. Dit oordeel gaat in de toets voor: kies dan Kritiek.';
  }
  return Object.assign(basis, { opties, hint, beantwoord: v.id in antwoorden, gekozen: antwoorden[v.id] });
}

function eersteOpen(vragen) {
  const open = vragen.find((v) => !v.beantwoord);
  return open ? open.sleutel : null;
}

// Wat overslaan doet, nagelopen in de motor. Bij een vraag uit de vragenboom blijft een eis
// die van het antwoord afhangt staan als 'controleren'. Bij een toetsvraag rekent de tool met
// het zwaardere niveau zolang het antwoord ontbreekt.
const OVERSLAAN = {
  scope: 'Overslaan telt als "weet ik niet". Wij zetten de eisen die daarvan afhangen bij Controleren.',
  toets: 'Overslaan telt als "weet ik niet". Kan het antwoord het niveau zwaarder maken, dan rekenen wij met het zwaardere niveau tot u het weet.',
  formeel: 'Overslaan telt als "weet ik niet". Dan gaat de toets verder met de vraag over 72 uur stilliggen.',
  ibd: 'Overslaan laat deze vraag open. Het niveau verandert er niet door.',
  // Een vraag zonder 'weet ik niet' (de B-vragen): overslaan laat hem open.
  open:'Overslaan laat deze vraag open. Zolang het antwoord ontbreekt, rekenen wij met het zwaardere niveau.'
};

function weetNiet(v) {
  if (v.soort === 'scope') return JA_NEE_WEET_NIET[2];
  return v.opties.find((o) => o.sleutel === 'weet-ik-niet' || o.sleutel === 'onbekend');
}

// Stond er bij deze vraag een voorstel en kiest u met de muis of de vinger zelf een antwoord
// (via 'Aanpassen' of in de open vraag), dan gaat het scherm door naar de volgende vraag, net
// als bij 'Overnemen'. Met het toetsenbord niet: daar kiest elke pijltjestoets al een antwoord,
// en dan zou de vraag onder uw handen wegspringen. Daar gebruikt u 'Volgende vraag'.
let metAanwijzer = false;
document.addEventListener('pointerdown', () => { metAanwijzer = true; }, true);
document.addEventListener('keydown', () => { metAanwijzer = false; }, true);

function kiesAntwoord(v, optie, blijf) {
  const hadVoorstel = voorstellen.has(v.sleutel);
  eigenAntwoord(v.sleutel, optie);   // zelf gekozen: geen voorstel (meer)
  if (v.soort === 'toets') {
    invoer.antwoorden = Object.assign({}, invoer.antwoorden, { [v.id]: optie.sleutel });
  } else if (v.soort === 'ibd') {
    invoer.ibd_proces = optie.waarde;   // alleen ter informatie: het niveau verandert niet
  } else if (v.soort === 'formeel') {
    // Alleen wat de inkoper zelf kiest. 'Weet ik niet' zet niets: dan vraagt de toets door.
    const antwoorden = Object.assign({}, invoer.antwoorden);
    delete antwoorden.formeel_kritiek;
    formeelWeetNiet = optie.sleutel === 'weet-ik-niet';
    if (!formeelWeetNiet) antwoorden.formeel_kritiek = optie.sleutel === 'ja';
    invoer.antwoorden = antwoorden;
  } else if (v.soort === 'scope') {
    invoer.scope = Object.assign({}, invoer.scope, { [v.vlag]: optie.waarde });
  }
  delete cache[gekozen];
  const klaar = reken();
  if (hadVoorstel && metAanwijzer && !blijf) Promise.resolve(klaar).then(() => naarVolgende(v));
}

function bewaarOmschrijving() {
  const veld = $('#veld-aanschaf');
  if (veld) invoer.aanschaf = Object.assign({}, invoer.aanschaf, { omschrijving: veld.value.trim() });
  bewaarNaam();
}

// Bij 'Nieuwe aankoop' vult de inkoper zelf de naam en de organisatie in. Ze gaan naar de balk
// bovenaan en naar de export. De regels rekenen er niet mee: er hoeft niets opnieuw berekend.
const NAAM_LEEG = 'Nieuwe aankoop';

function bewaarNaam() {
  const naam = $('#veld-naam');
  const org = $('#veld-organisatie');
  if (!naam || !org) return;
  const nieuw = { kort: naam.value.trim() || NAAM_LEEG, organisatie: org.value.trim() };
  invoer.aanschaf = Object.assign({}, invoer.aanschaf, nieuw);
  if (uitkomst) {
    uitkomst.aanschaf = Object.assign({}, uitkomst.aanschaf, nieuw);
    toonContext(uitkomst);
  }
}

function bouwNaamVelden() {
  const rij = el('div', 'naam-velden');
  const a = invoer.aanschaf || {};
  [['veld-naam', 'Naam van de aankoop', a.kort === NAAM_LEEG ? '' : (a.kort || ''), 'Bijvoorbeeld: Kantoorpakket'],
    ['veld-organisatie', 'Organisatie', a.organisatie || '', 'Bijvoorbeeld: Gemeente X']].forEach(([id, tekst, waarde, voorbeeld]) => {
    const blok = el('div', 'utrecht-form-field naam-veld');
    const label = el('label', 'utrecht-form-label naam-label', tekst);
    label.setAttribute('for', id);
    const veld = el('input', 'utrecht-textbox utrecht-textbox--html-input veld-omschrijving');
    veld.type = 'text';
    veld.id = id;
    veld.value = waarde;
    veld.maxLength = 80;
    veld.placeholder = voorbeeld;
    veld.autocomplete = 'off';
    veld.addEventListener('input', bewaarNaam);
    blok.append(label, veld);
    rij.append(blok);
  });
  return rij;
}

/* ---------- Uitschrijven (vraag 1) ---------- */

// Het model schrijft een korte tekst uit tot een omschrijving zoals een inkoper die maakt. Het
// voegt geen feiten toe: wat ontbreekt, zet het als open vraag tussen haken, en de server weigert
// een uitkomst met een nieuw feit (motor/uitschrijven.py). Pas met 'Gebruik deze tekst' komt de
// uitkomst in vraag 1. Er wordt niets beantwoord. Een klikroute bestuurt de onderdelen via hun id.
let uitschrijven = null;   // dicht; open: { invoer, uitkomst, door, melding, bezig }
// Vóór de klik, zoals bij de voorstellen en de uitleg: wat er naar GreenPT gaat. Waar volgens
// motor/uitschrijven.py (berichten_voor stuurt alleen {"tekst"}; veld 'verstuurd' van de server).
const UITSCHRIJVEN_VERSTUURD = 'Naar GreenPT gaat alleen de tekst die u in dit veld typt.';
let uitschrijvenNep = false;   // de server draait met het nepmodel (GET /api/uitleg): er gaat niets naar buiten

function uitschrijvenDoor(r) {
  if (r.nepmodel) return 'Voorgesteld door het nepmodel (geen taalmodel, vast sjabloon)';
  return 'Voorgesteld door ' + modelNaam(r.model) + (r.aanbieder ? ' (' + r.aanbieder + ')' : '');
}

function openUitschrijven() {
  if (uitschrijven) { annuleerUitschrijven(); return; }
  const veld = $('#veld-aanschaf');
  uitschrijven = { invoer: veld ? veld.value : ((invoer.aanschaf || {}).omschrijving || ''), uitkomst: null,
    door: '', melding: '', bezig: false };
  bouwStappen();
  const invoerveld = $('#uitschrijven-invoer');
  if (invoerveld) invoerveld.focus();
}

function annuleerUitschrijven() {
  uitschrijven = null;   // vraag 1 blijft zoals hij was
  bouwStappen();
  const k = $('#uitschrijven-knop');
  if (k) k.focus();
}

async function startUitschrijven() {
  if (!uitschrijven || uitschrijven.bezig) return;
  const veld = $('#uitschrijven-invoer');
  if (veld) uitschrijven.invoer = veld.value;
  const tekst = uitschrijven.invoer.trim();
  if (!tekst) {
    uitschrijven.melding = 'Typ eerst in een paar woorden wat u wilt aanschaffen.';
    bouwStappen();
    return;
  }
  Object.assign(uitschrijven, { bezig: true, uitkomst: null, door: '', melding: '' });
  bouwStappen();
  let r = null;
  let fout = null;
  try {
    r = await api('/api/uitschrijven', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tekst }) });
  } catch (e) { fout = e; }
  if (!uitschrijven) return;   // intussen geannuleerd
  uitschrijven.bezig = false;
  if (fout) uitschrijven.melding = fout.message;
  else {
    uitschrijven.uitkomst = r.status === 'ok' ? r.tekst : null;
    uitschrijven.door = uitschrijvenDoor(r);
    uitschrijven.melding = r.melding || '';
  }
  bouwStappen();
  const doel = uitschrijven.uitkomst ? $('#uitschrijven-gebruik') : $('#uitschrijven-uitkomst');
  if (doel) doel.focus();
}

function gebruikUitgeschreven() {
  const tekst = uitschrijven && uitschrijven.uitkomst;
  if (!tekst) return;
  const veld = $('#veld-aanschaf');
  if (veld) veld.value = tekst;
  bewaarOmschrijving();   // alleen de omschrijving van vraag 1
  uitschrijven = null;
  bouwStappen();
  const verder = $('#knop-voorstel');
  if (verder) { verder.focus(); verder.scrollIntoView({ block: 'nearest' }); }
}

// De uitkomst, met de open vragen tussen haken gemarkeerd: daar moet de inkoper nog iets invullen.
function uitgeschrevenTekst(tekst) {
  const p = el('p', 'uitschrijven-tekst');
  tekst.split(/(\[[^\]]*\])/).forEach((deel) => {
    if (!deel) return;
    p.append(/^\[.*\]$/.test(deel) ? el('mark', 'haak-vraag', deel) : document.createTextNode(deel));
  });
  return p;
}

function bouwUitschrijfPaneel() {
  const s = uitschrijven;
  const paneel = el('div', 'uitschrijven-paneel');
  paneel.id = 'uitschrijven-paneel';
  const label = el('p', 'label-materiaal label-model');
  label.append(icoon('model'), document.createTextNode('Model schrijft uit'));
  paneel.append(label, el('p', 'voorstel-zin',
    'Typ in een paar woorden wat u wilt aanschaffen. Het model schrijft het uit zoals een inkoper dat doet. ' +
    'Het voegt geen feiten toe: wat ontbreekt, zet het als vraag tussen [haken]. U beslist of u de tekst gebruikt.'));
  const veldLabel = el('label', 'utrecht-form-label uitschrijven-label', 'Uw korte tekst');
  veldLabel.setAttribute('for', 'uitschrijven-invoer');
  const veld = el('textarea', 'utrecht-textarea utrecht-textarea--html-textarea veld-omschrijving');
  veld.id = 'uitschrijven-invoer';
  veld.rows = 2;
  veld.value = s.invoer;
  veld.disabled = s.bezig;
  veld.placeholder = 'Bijvoorbeeld: Wmo-portaal voor inwoners, SaaS';
  veld.addEventListener('input', () => { s.invoer = veld.value; });
  const start = knop('utrecht-button knop-model', s.bezig ? 'Bezig…' : 'Schrijf uit', startUitschrijven);
  start.id = 'uitschrijven-start';
  start.disabled = s.bezig;
  paneel.append(veldLabel, veld, el('p', 'voorstel-verstuurd', UITSCHRIJVEN_VERSTUURD));
  if (uitschrijvenNep) paneel.append(el('p', 'voorstel-zin', 'Het nepmodel staat aan: nu gaat er niets naar GreenPT.'));
  paneel.append(start);

  const uitkomst = el('div', 'uitschrijven-uitkomst');
  uitkomst.id = 'uitschrijven-uitkomst';
  uitkomst.tabIndex = -1;
  uitkomst.setAttribute('role', 'status');
  if (s.bezig) uitkomst.append(el('p', 'voorstel-status', 'Bezig: het model schrijft uw tekst uit…'));
  if (s.uitkomst) {
    const bron = el('p', 'uitschrijven-door');
    bron.append(el('span', 'voorstel-merk', 'Voorgesteld'), document.createTextNode(' ' + s.door.replace(/^Voorgesteld /, '')));
    uitkomst.append(bron, uitgeschrevenTekst(s.uitkomst));
  }
  if (s.melding) uitkomst.append(el('p', 'voorstel-melding', s.melding));
  if (!s.bezig && !s.uitkomst && !s.melding) uitkomst.append(el('p', 'uitschrijven-leeg', 'Hier komt de uitgeschreven tekst.'));
  paneel.append(uitkomst);

  const knoppen = el('div', 'voorstel-knoppen');
  const gebruik = knop('utrecht-button knop-model', 'Gebruik deze tekst', gebruikUitgeschreven);
  gebruik.id = 'uitschrijven-gebruik';
  gebruik.disabled = !s.uitkomst || s.bezig;
  const annuleer = knop('utrecht-button knop-model-rand', 'Annuleren', annuleerUitschrijven);
  annuleer.id = 'uitschrijven-annuleer';
  knoppen.append(gebruik, annuleer);
  paneel.append(knoppen);
  return paneel;
}

function openVraag(sleutel) {
  openStap = sleutel;
  bouwStappen();
  // Het focusdoel is de vraag zelf (de legenda), of bij de eerste vraag het tekstveld.
  const doel = sleutel ? (document.getElementById('focus-' + sleutel) || $('#veld-aanschaf')) : null;
  if (doel) doel.focus();
}

// Welke vraag na deze opengaat: alleen een vraag die nog open staat, eerst de eerstvolgende na
// deze, anders de eerste ervoor (wie door elkaar antwoordt, heeft er misschien een overgeslagen).
// Nooit een vraag die al beantwoord is, en niet deze vraag zelf. Geen open vraag meer: null,
// dan sluit de vraag. Getest in tests/test_volgende_vraag.py.
function volgendeVraag(vragen, sleutel) {
  const hier = vragen.findIndex((x) => x.sleutel === sleutel);
  const open = (x) => !x.beantwoord && x.sleutel !== sleutel;
  const daarna = vragen.slice(hier + 1).find(open) || vragen.slice(0, Math.max(hier, 0)).find(open);
  return daarna ? daarna.sleutel : null;
}

function naarVolgende(v) {
  const volgende = volgendeVraag(alleVragen(), v.sleutel);
  if (volgende) {
    openVraag(volgende);
    const overnemen = document.getElementById('overnemen-' + volgende);
    if (overnemen) overnemen.focus();
    const open = document.querySelector('#stappen .stap-open');
    if (open) open.scrollIntoView({ block: overnemen ? 'center' : 'nearest' });
  } else {
    // Geen open vraag meer: de vraag sluit. Zijn ze alle beantwoord, dan staat dat onder de
    // lijst en gaat de focus daarheen; anders naar de regel van deze vraag.
    openStap = null;
    bouwStappen();
    const doel = document.getElementById('alles-beantwoord') || document.getElementById('rij-' + v.sleutel);
    if (doel) { doel.focus(); doel.scrollIntoView({ block: 'nearest' }); }
  }
}

// Een vraag die niet openstaat: één compacte regel. De hele regel is een knop.
function bouwRij(v, nr) {
  const rij = el('button', 'stap-rij');
  rij.type = 'button';
  rij.id = 'rij-' + v.sleutel;
  const nummer = el('span', 'stap-nr');
  if (v.beantwoord) {
    nummer.append(icoon('vink'));
    nummer.append(el('span', 'sr-only', 'Beantwoord, vraag ' + nr + ': '));
  } else {
    nummer.append(el('span', 'sr-only', 'Vraag '), document.createTextNode(nr), el('span', 'sr-only', ': '));
  }
  const tekst = el('span', 'stap-tekst');
  tekst.append(el('span', 'stap-vraag', v.vraag));
  const antwoord = el('span', 'stap-antwoord', v.beantwoord ? v.antwoord : 'Nog niet beantwoord');
  if (v.beantwoord && overgenomen.has(v.sleutel)) antwoord.append(el('span', 'stap-herkomst', ' · ' + OVERGENOMEN_LABEL));
  tekst.append(antwoord);
  rij.append(nummer, tekst);
  rij.append(el('span', 'stap-wijzig', v.beantwoord ? 'Wijzigen' : 'Beantwoorden'));
  rij.title = v.vraag;
  rij.addEventListener('click', () => openVraag(v.sleutel));
  return rij;
}

// De procesvraag: 18 keuzes passen niet als rondjes. Een keuzelijst, gegroepeerd op domein.
function bouwProceslijst(v, legendaId) {
  const lijst = el('select', 'utrecht-select utrecht-select--html-select ibd-keuze');
  lijst.id = 'veld-' + v.sleutel;
  lijst.setAttribute('aria-labelledby', legendaId);
  const leeg = el('option', null, 'Kies een proces');
  leeg.value = '';
  leeg.disabled = true;
  lijst.append(leeg);
  const groepen = new Map();
  v.opties.forEach((o) => {
    const o2 = el('option', null, o.label);
    o2.value = o.sleutel;
    if (!o.groep) { lijst.append(o2); return; }
    if (!groepen.has(o.groep)) {
      const g = el('optgroup');
      g.label = o.groep;
      groepen.set(o.groep, g);
      lijst.append(g);
    }
    groepen.get(o.groep).append(o2);
  });
  // 'Staat er niet bij' achteraan, na de groepen.
  const geen = [...lijst.children].find((x) => x.value === IBD_GEEN);
  if (geen) lijst.append(geen);
  lijst.value = v.beantwoord ? v.gekozen : '';
  lijst.addEventListener('change', () => {
    const optie = v.opties.find((o) => o.sleutel === lijst.value);
    if (optie) kiesAntwoord(v, optie, true);
  });
  return lijst;
}

// De vraag die openstaat: groot, met de keuzes. De vraag zelf is de legenda van de groep
// (of het label van het tekstveld), zoals de formulierrichtlijnen van NL Design System vragen.
function bouwOpen(v, nr) {
  const blok = el('div', 'stap-open');
  const kop = el('p', 'stap-open-kop');
  const nummer = el('span', 'stap-nr');
  nummer.append(el('span', 'sr-only', 'Vraag '), document.createTextNode(nr));
  kop.append(nummer, el('span', 'label-materiaal label-mens', 'Jij vult in'));
  blok.append(kop);
  if (v.soort === 'tekst') {
    // Rechtsboven: het model schrijft een korte tekst uit. Het paneel komt onder de kop.
    const uit = knop('utrecht-button knop-model-rand uitschrijven-knop', 'Uitschrijven', openUitschrijven);
    uit.id = 'uitschrijven-knop';
    uit.prepend(icoon('model'));
    uit.setAttribute('aria-expanded', String(!!uitschrijven));
    uit.setAttribute('aria-controls', 'uitschrijven-paneel');
    kop.append(uit);
    if (uitschrijven) blok.append(bouwUitschrijfPaneel());
  }

  if (v.soort === 'tekst') {
    const veldblok = el('div', 'utrecht-form-field');
    const label = el('label', 'utrecht-form-label stap-legenda', v.vraag);
    label.setAttribute('for', 'veld-aanschaf');
    // Een paar regels hoog: wie wil, beschrijft hier in eigen woorden wat hij koopt.
    const veld = el('textarea', 'utrecht-textarea utrecht-textarea--html-textarea veld-omschrijving');
    veld.rows = 3;
    veld.id = 'veld-aanschaf';
    veld.value = v.waarde;
    veld.placeholder = 'Bijvoorbeeld: licenties voor een kantoorpakket';
    veld.setAttribute('aria-describedby', 'noot-aanschaf');
    veld.addEventListener('change', bewaarOmschrijving);
    const noot = el('p', 'utrecht-form-field-description stap-noot',
      'Deze omschrijving gaat mee in het document. De regels rekenen er niet mee.');
    noot.id = 'noot-aanschaf';
    veldblok.append(label, veld, noot);
    if (gekozen === NIEUW) blok.append(bouwNaamVelden());
    blok.append(veldblok, bouwVoorstelStart());
  } else {
    const groep = el('fieldset', 'utrecht-form-fieldset utrecht-form-fieldset--html-fieldset keuzes');
    const legenda = el('legend', 'utrecht-form-fieldset__legend utrecht-form-fieldset__legend--html-legend stap-legenda', v.vraag);
    legenda.id = 'focus-' + v.sleutel;
    legenda.tabIndex = -1;
    groep.append(legenda);
    if (v.uitleg) groep.append(el('p', 'utrecht-form-field-description stap-uitleg', v.uitleg));
    if (v.noot) groep.append(el('p', 'utrecht-form-field-description stap-uitleg stap-toetsnoot', v.noot));
    if (v.hint) groep.append(el('p', 'utrecht-form-field-description stap-uitleg stap-ibd', v.hint));
    if (v.melding) groep.append(el('p', 'utrecht-form-field-description stap-uitleg stap-ibd', v.melding));
    // De keuzes staan naast elkaar als dat past: dan blijft de open vraag laag en zijn er
    // meer andere vragen te zien.
    const rooster = el('div', 'keuze-rooster');
    if (v.soort === 'ibd') rooster.append(bouwProceslijst(v, legenda.id));
    else v.opties.forEach((optie) => {
      const veld = el('div', 'utrecht-form-field utrecht-form-field--radio keuze');
      const rondje = el('input', 'utrecht-radio-button utrecht-radio-button--html-input');
      rondje.type = 'radio';
      rondje.name = 'vraag-' + v.sleutel;
      rondje.id = 'optie-' + v.sleutel + '-' + optie.sleutel;
      rondje.checked = v.beantwoord && v.gekozen === optie.sleutel;
      rondje.addEventListener('change', () => kiesAntwoord(v, optie));
      const label = el('label', 'utrecht-form-label utrecht-form-label--radio', optie.label);
      label.setAttribute('for', rondje.id);
      veld.append(rondje, label);
      rooster.append(veld);
    });
    groep.append(rooster);
    const kaart = bouwVoorstelKaart(v, true);
    if (kaart) blok.append(kaart);
    blok.append(groep);
    if (v.beantwoord && overgenomen.has(v.sleutel)) {
      blok.append(el('p', 'stap-herkomst', OVERGENOMEN_LABEL.charAt(0).toUpperCase() + OVERGENOMEN_LABEL.slice(1) + '.'));
    }
  }

  const knoppen = el('div', 'stap-knoppen');
  const verder = knop('utrecht-button utrecht-button--primary-action', 'Volgende vraag', () => {
    if (v.soort === 'tekst') bewaarOmschrijving();
    naarVolgende(v);
  });
  verder.append(icoon('rechts'));
  knoppen.append(verder);
  if (v.soort !== 'tekst') {
    knoppen.append(knop('utrecht-link-button utrecht-link-button--html-button', 'Vraag overslaan', () => {
      const optie = weetNiet(v);
      if (optie) kiesAntwoord(v, optie, true);
      naarVolgende(v);
    }));
  }
  blok.append(knoppen);
  if (v.soort !== 'tekst') {
    // Wat overslaan doet, staat achter een i-knop: zo blijft de open vraag kort. De knop
    // klapt de uitleg eronder open en dicht (geen tooltip: werkt ook met het toetsenbord).
    const noot = el('p', 'stap-noot', v.soort === 'ibd' ? OVERSLAAN.ibd : (weetNiet(v) ? OVERSLAAN[v.soort] : OVERSLAAN.open));
    noot.id = 'noot-overslaan';
    noot.hidden = !nootOpen;
    const info = el('button', 'info-knop');
    info.type = 'button';
    info.id = 'knop-overslaan-info';
    info.setAttribute('aria-label', 'Wat doet overslaan?');
    info.setAttribute('aria-expanded', String(nootOpen));
    info.setAttribute('aria-controls', noot.id);
    info.append(icoon('info'));
    info.addEventListener('click', () => {
      nootOpen = !nootOpen;
      noot.hidden = !nootOpen;
      info.setAttribute('aria-expanded', String(nootOpen));
    });
    knoppen.append(info);
    blok.append(noot);
  }
  return blok;
}

function bouwStappen() {
  const doel = $('#stappen');
  if (!doel || !invoer) return;
  const vragen = alleVragen();
  if (openStap === undefined || (openStap && !vragen.some((v) => v.sleutel === openStap))) {
    openStap = eersteOpen(vragen);
  }
  // Na een antwoord rekent de motor en wordt de lijst opnieuw opgebouwd. Wie met het
  // toetsenbord werkt, mag daardoor zijn plek niet kwijtraken: de focus komt terug.
  const actief = document.activeElement && doel.contains(document.activeElement) ? document.activeElement.id : null;
  const scroll = doel.scrollTop;
  doel.textContent = '';
  vragen.forEach((v, i) => {
    const li = el('li', 'stap');
    const isOpen = v.sleutel === openStap;
    li.classList.toggle('open', isOpen);
    li.classList.toggle('klaar', v.beantwoord && !isOpen);
    li.append(isOpen ? bouwOpen(v, i + 1) : bouwRij(v, i + 1));
    // Een voorstel van het model staat onder de vraag, niet erin: het is nog geen antwoord.
    const kaart = isOpen ? null : bouwVoorstelKaart(v, false);
    if (kaart) { li.classList.add('met-voorstel'); li.append(kaart); }
    doel.append(li);
  });
  // Alles beantwoord en geen vraag open: dat zegt de lijst zelf, onderaan.
  if (!openStap && vragen.every((v) => v.beantwoord)) {
    const klaar = el('li', 'stap stap-alles');
    const tekst = el('p', 'stap-alles-tekst', 'Alle vragen zijn beantwoord. Een antwoord wijzigen kan altijd nog.');
    tekst.id = 'alles-beantwoord';
    tekst.tabIndex = -1;
    klaar.append(icoon('vink'), tekst);
    doel.append(klaar);
  }
  doel.scrollTop = scroll;
  const open = doel.querySelector('.stap.open');
  if (open && VAST.matches) open.scrollIntoView({ block: 'nearest' });
  if (actief) {
    const terug = document.getElementById(actief);
    if (terug) terug.focus();
  }
  const beantwoord = vragen.filter((v) => v.beantwoord).length;
  $('#vragen-stand').textContent = `${beantwoord} van de ${vragen.length} beantwoord`;
  bouwVoorstelBalk();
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

/* Wat veranderde er door het laatste antwoord? Alleen tellen en benoemen: de oude uitkomst
 * naast de nieuwe. Geeft de zin voor onder de balk en welke getallen even moeten oplichten.
 * Geen verschil: een lege zin, en dan toont het scherm niets. */
const WIJZIGING_WOORD = {
  eisen: 'in het bestek',
  actielijst: 'zelf regelen',
  controleren: 'controleren',
  weggelaten: 'weggelaten'
};

// Kort, voor de regel onder de balk: die moet op één regel passen, ook op een laptopscherm.
// Het niveau zelf staat groot in beeld en licht op; de regel noemt de lijsten.
const WIJZIGING_KORT = { eisen: 'bestek', actielijst: 'zelf regelen', controleren: 'controleren', weggelaten: 'weggelaten' };

function verschilMet(oud, nieuw) {
  const delen = [];
  const voluit = [];
  const licht = new Set();
  const sealOud = oud.niveau && oud.niveau.seal;
  const sealNieuw = nieuw.niveau && nieuw.niveau.seal;
  if (sealOud !== sealNieuw) {
    voluit.push(`niveau van ${sealOud} naar ${sealNieuw}`);
    licht.add('seal');
  }
  LIJSTEN.forEach((l) => {
    const d = (nieuw[l.id] || []).length - (oud[l.id] || []).length;
    if (!d) return;
    delen.push(`${WIJZIGING_KORT[l.id]} ${d > 0 ? '+' : '−'}${Math.abs(d)}`);
    voluit.push(`${Math.abs(d)} ${d > 0 ? 'erbij' : 'minder'} ${WIJZIGING_WOORD[l.id]}`);
    licht.add(l.id);
  });
  if (!delen.length) {
    // Even veel eisen per lijst, maar het kunnen andere zijn.
    const plek = new Map();
    LIJSTEN.forEach((l) => (oud[l.id] || []).forEach((i) => plek.set(i.id, l.id)));
    let verschoven = 0;
    LIJSTEN.forEach((l) => (nieuw[l.id] || []).forEach((i) => { if (plek.get(i.id) !== l.id) verschoven++; }));
    if (verschoven) {
      delen.push(`${verschoven} ${verschoven === 1 ? 'eis' : 'eisen'} naar een andere lijst`);
      voluit.push(delen[0]);
    }
  }
  // Wisselt alleen het niveau en blijft elke lijst even lang, dan staat dat er.
  if (!delen.length && voluit.length) delen.push(voluit[0]);
  return { zin: delen.length ? 'Veranderd: ' + delen.join(' · ') : '',
    voluit: voluit.length ? voluit.join(', ') + '.' : '', licht };
}

/* De DACC-indicatie is een EIGEN VOORSTEL van het team (kritikaliteit K maal dataclassificatie D,
 * naar een SEAL-niveau). Het beslist niets: het niveau komt uit de SVB-profielen. Daarom staat
 * het er klein en in de gewone tekstkleur bij, altijd met het label 'eigen voorstel'. */
function daccLabel(d) {
  // De korte vorm van de status ('eigen voorstel, niet afgestemd met het DACC').
  return String(d.status || 'eigen voorstel').split(',')[0];
}

function daccUitkomst(d) {
  return d.seal ? `${d.k} · ${d.d} → ${d.seal}` : 'niet te bepalen';
}

// Hoger of lager dan het niveau uit de regels. Alleen als de motor zelf een verschil meldt.
function daccRichting(d, n) {
  if (!d.verschil || !d.seal) return '';
  const regels = n.indicatief || n.seal;
  const verschil = SEAL_KEUZES.indexOf(d.seal) - SEAL_KEUZES.indexOf(regels);
  return `${verschil > 0 ? 'Hoger' : 'Lager'} dan de regels (${regels}).`;
}

function bouwDaccRegel(data) {
  const d = data.dacc;
  const regel = $('#dacc-regel');
  regel.classList.toggle('verborgen', !d);
  regel.textContent = '';
  regel.removeAttribute('title');
  if (!d) return;
  const n = data.niveau || {};
  const merk = el('span', 'utrecht-data-badge dacc-merk', daccLabel(d));
  merk.title = d.status || '';
  regel.append(document.createTextNode('DACC-indicatie: ' + daccUitkomst(d) + ' '), merk);
  const richting = daccRichting(d, n);
  if (richting) regel.append(document.createTextNode(' '), el('strong', null, richting));
  // Niet te bepalen: de reden staat in de tooltip en in het paneel.
  if (!d.seal) regel.title = [d.uitleg_k, d.uitleg_d].filter(Boolean).join(' ');
  else if (d.verschil) regel.title = d.verschil;
  const meer = knop('utrecht-link-button utrecht-link-button--html-button utrecht-link-button--inline',
    d.seal ? 'meer' : 'waarom?', () => openNiveau('dacc'));
  meer.setAttribute('aria-haspopup', 'dialog');
  meer.setAttribute('aria-label', d.seal ? 'Meer over de DACC-indicatie' : 'Waarom is de DACC-indicatie niet te bepalen?');
  regel.append(document.createTextNode(' '), meer);
}

// Het stukje in het paneel 'Waarom dit niveau?' en in de afdrukversie.
function bouwDaccUitleg(data) {
  const d = data.dacc;
  const n = data.niveau || {};
  const blok = el('section', 'dacc-uitleg');
  blok.id = 'dacc-uitleg';
  blok.tabIndex = -1;
  blok.append(el('h3', null, `DACC-indicatie (${daccLabel(d)})`));
  const kop = el('p');
  kop.append(el('strong', null, d.seal ? daccUitkomst(d) : 'Niet te bepalen.'));
  if (d.seal) kop.append(document.createTextNode(` Het niveau uit de regels is ${n.indicatief || n.seal}.`));
  blok.append(kop);
  if (d.verschil) blok.append(el('p', 'dacc-verschil', d.verschil));
  const lijst = el('ul', 'dacc-kd');
  [['K, kritikaliteit van het proces', d.uitleg_k], ['D, classificatie van de gegevens', d.uitleg_d]].forEach(([naam, uitleg]) => {
    if (!uitleg) return;
    const li = el('li');
    li.append(el('strong', null, naam + ': '), document.createTextNode(uitleg));
    lijst.append(li);
  });
  blok.append(lijst);
  const status = String(d.status || 'eigen voorstel');
  blok.append(el('p', 'klein', `Dit is een ${status}. Het team heeft de klassen K1 tot K4 en D1 tot D4 ` +
    'en de tabel naar een niveau zelf bedacht, omdat de definities van het DACC niet beschikbaar zijn. ' +
    'De indicatie beslist niets: uw niveau komt uit de SVB-profielen.'));
  return blok;
}

function bouwGetallen(data) {
  const t = data.tellers || {};
  const n = data.niveau || {};
  const eigen = n.herkomst === 'eigen keuze';
  const aandeel = t.bibliotheek ? Math.round((100 * t.eisen) / t.bibliotheek) : 0;
  const doel = $('#getallen');
  doel.textContent = '';
  [
    ['seal', n.seal || '—', 'Soevereiniteitsniveau'],
    ['eisen', t.eisen, 'In het bestek'],
    ['weggelaten', t.weggelaten, 'Weggelaten']
  ].forEach(([sleutel, waarde, label]) => {
    const vak = el('div', 'getal');
    vak.append(el('span', 'getal-waarde' + (veranderd.has(sleutel) ? ' licht-op' : ''), String(waarde)),
      el('span', 'getal-label', label));
    doel.append(vak);
  });
  const balk = $('#voortgang');
  balk.setAttribute('aria-valuenow', String(t.eisen));
  balk.setAttribute('aria-valuemax', String(t.bibliotheek));
  balk.setAttribute('aria-valuetext', `${t.eisen} van de ${t.bibliotheek} eisen in het bestek`);
  balk.querySelector('.voortgang-vulling').style.width = aandeel + '%';
  // Onder de balk staat de samenvatting, of, vlak na een antwoord, wat dat antwoord veranderde.
  // De getallen erboven en de tabbladen eronder blijven dezelfde aantallen tonen.
  const regel = $('#voortgang-tekst');
  regel.textContent = (wijziging || `${t.eisen} van de ${t.bibliotheek} eisen gaan het bestek in. ` +
    `${t.actielijst} regelt u zelf, ${t.controleren} moet u nog controleren.`) + ' ';
  regel.classList.toggle('wijziging', !!wijziging);
  $('#knop-niveau').classList.toggle('verborgen', !n.redenering);
  $('#knop-niveau').textContent = eigen ? 'Niveau wijzigen' : 'Waarom dit niveau?';

  // Een eigen niveau staat er zichtbaar bij, met de reden die u opgaf.
  const eigenRegel = $('#eigen-niveau');
  eigenRegel.classList.toggle('verborgen', !eigen);
  eigenRegel.textContent = '';
  if (eigen) {
    // Eén korte regel. De hele reden, en bij een lager niveau de waarschuwing, staan in het
    // paneel; de link opent het. Lager dan de regels: de regel wordt een waarschuwing.
    const lager = !!n.waarschuwing;
    eigenRegel.classList.toggle('lager', lager);
    if (lager) {
      eigenRegel.append(icoon('let-op'), el('strong', null, `Let op: u koos zelf ${n.seal}, lager dan de regels (${n.indicatief}).`));
    } else {
      eigenRegel.append(el('strong', null, `U koos zelf ${n.seal}`), document.createTextNode(` (de regels: ${n.indicatief}).`));
    }
    const meer = knop('utrecht-link-button utrecht-link-button--html-button utrecht-link-button--inline',
      lager ? 'Waarschuwing en reden bekijken' : 'Reden bekijken', openNiveau);
    meer.setAttribute('aria-haspopup', 'dialog');
    eigenRegel.append(document.createTextNode(' '), meer);
  }

  bouwDaccRegel(data);

  // 'Wat betekent SEAL-3?': alleen als de naslag het begrip kent.
  const kort = sealKort(data);
  const knopSeal = $('#knop-seal');
  knopSeal.textContent = 'Wat betekent ' + (n.seal || 'dit niveau') + '?';
  knopSeal.classList.toggle('verborgen', !kort);
  $('#seal-kort').textContent = kort || '';
  if (!kort) toonSealUitleg(false);
}

/* ---------- wat betekent het niveau? ---------- */

// De uitleg van de schaal staat in de naslag van de uitkomst (regels/begrippen.yaml), als één
// stuk tekst waarin elk niveau tussen haakjes is toegelicht. Het scherm knipt daar alleen het
// getoonde niveau uit; het verzint geen eigen uitleg.
function sealBegrip(data) {
  return (((data && data.naslag) || {}).begrippen || []).find((b) => /^SEAL/.test(b.term)) || null;
}

function sealStappen(uitleg) {
  const uit = [];
  const patroon = /(SEAL-\d) \(([^)]+)\)/g;
  let m;
  while ((m = patroon.exec(uitleg))) uit.push({ seal: m[1], tekst: m[2] });
  return uit;
}

function zinnenVan(tekst) {
  return String(tekst).split(/(?<=\.)\s+(?=[A-Z])/);
}

function sealKort(data) {
  const begrip = sealBegrip(data);
  const seal = data.niveau && data.niveau.seal;
  if (!begrip || !seal) return null;
  const zinnen = zinnenVan(begrip.uitleg);
  const slot = zinnen.length > 1 ? ' ' + zinnen[zinnen.length - 1] : '';
  const stap = sealStappen(begrip.uitleg).find((s) => s.seal === seal);
  if (stap) return `${seal} betekent: ${stap.tekst}.${slot}`;
  return zinnen[0] + slot;
}

function toonSealUitleg(open) {
  $('#seal-uitleg').classList.toggle('verborgen', !open);
  $('#knop-seal').setAttribute('aria-expanded', String(open));
}

function sealUitlegOpen() {
  return !$('#seal-uitleg').classList.contains('verborgen');
}

function openSchaal() {
  const begrip = sealBegrip(uitkomst);
  if (!begrip) return;
  toonSealUitleg(false);
  const seal = uitkomst.niveau && uitkomst.niveau.seal;
  const doel = $('#paneel-schaal');
  doel.textContent = '';
  const stappen = sealStappen(begrip.uitleg);
  const zinnen = zinnenVan(begrip.uitleg);
  if (stappen.length && zinnen.length > 2) {
    doel.append(el('p', null, zinnen[0]));
    const lijstje = el('ul', 'schaal');
    stappen.forEach((s) => {
      const li = el('li', s.seal === seal ? 'schaal-nu' : null);
      li.append(el('strong', null, s.seal));
      if (s.seal === seal) li.append(el('span', 'utrecht-data-badge plek-merk', 'uw niveau'));
      li.append(el('span', 'schaal-tekst', s.tekst.charAt(0).toUpperCase() + s.tekst.slice(1) + '.'));
      lijstje.append(li);
    });
    doel.append(lijstje);
    doel.append(el('p', null, zinnen[zinnen.length - 1]));
  } else {
    doel.append(el('p', null, begrip.uitleg));
  }
  const kader = ((uitkomst.naslag || {}).bronnen || []).find((b) => b.label === 'EU');
  if (kader && kader.url) {
    const p = el('p');
    const link = el('a', 'utrecht-link', 'Lees het ' + kader.naam.split(' (')[0]);
    link.href = kader.url;
    link.target = '_blank';
    link.rel = 'noopener';
    link.append(el('span', 'sr-only', ' (opent in een nieuw venster)'));
    p.append(link);
    doel.append(p);
  }
  if (begrip.bron) doel.append(el('p', 'klein', 'Deze uitleg komt uit: ' + begrip.bron));
  toonPaneel('schaal', 'Naslag', 'label-regel', 'De schaal van soevereiniteitsniveaus');
}

function kiesLijst(id, focus) {
  lijst = id;
  blad = 1;
  bouwLijsttabs(uitkomst);
  bouwLijst(uitkomst);
  if (focus) $('#tab-' + id).focus();
}

// Tabbladen volgens het vaste patroon: één tab in de tabvolgorde, pijltjes wisselen.
function bouwLijsttabs(data) {
  const doel = $('#lijsttabs');
  doel.textContent = '';
  LIJSTEN.forEach((l, i) => {
    const aantal = (data[l.id] || []).length;
    const tab = el('button', 'lijsttab' + (veranderd.has(l.id) ? ' licht-op' : ''));
    if (l.id === 'controleren' && aantal) {
      // Hier wacht werk op de inkoper: het aantal staat in een opvallend okerkleurig merkje.
      tab.append(document.createTextNode(l.label + ' '), el('span', 'tab-merk', String(aantal)),
        el('span', 'sr-only', aantal === 1 ? ' eis wacht op een antwoord' : ' eisen wachten op een antwoord'));
    } else {
      tab.textContent = `${l.label} (${aantal})`;
    }
    tab.type = 'button';
    tab.id = 'tab-' + l.id;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-selected', String(l.id === lijst));
    tab.setAttribute('aria-controls', 'lijstpaneel');
    tab.tabIndex = l.id === lijst ? 0 : -1;
    tab.addEventListener('click', () => kiesLijst(l.id, true));
    tab.addEventListener('keydown', (e) => {
      let naar = null;
      if (e.key === 'ArrowRight') naar = LIJSTEN[(i + 1) % LIJSTEN.length];
      else if (e.key === 'ArrowLeft') naar = LIJSTEN[(i + LIJSTEN.length - 1) % LIJSTEN.length];
      else if (e.key === 'Home') naar = LIJSTEN[0];
      else if (e.key === 'End') naar = LIJSTEN[LIJSTEN.length - 1];
      if (!naar) return;
      e.preventDefault();
      kiesLijst(naar.id, true);
    });
    doel.append(tab);
  });
  $('#lijstpaneel').setAttribute('aria-labelledby', 'tab-' + lijst);
}

function vraagBijVlag(data, vlag) {
  const v = (data.vragen || []).find((x) => x.vlag === vlag);
  return v ? v.vraag : null;
}

// Alles wat bij één eis hoort: de tekst, de bron, 'Sluit aan op', het SOV-doel en waarom hij
// erbij staat (of is weggelaten). Gebruikt door het zijpaneel en door de afdrukversie.
function eisInhoud(item, data, lijstId) {
  const lijf = el('div', 'eis-inhoud');

  // Wat de eis voor de inkoper betekent, in gewone taal. Komt uit de regels (veld
  // 'betekent_voor_u'); staat het er niet, dan tonen we niets.
  if (item.betekent_voor_u) {
    const blok = el('div', 'betekent');
    blok.append(el('h3', null, 'Dit betekent voor u'), el('p', null, item.betekent_voor_u));
    lijf.append(blok);
  }

  lijf.append(el('p', 'eis-tekst', item.tekst));

  // Hoe de bronregel leesbaar wordt, staat in export.js: scherm en document zeggen hetzelfde.
  const delen = window.Export.bronLeesbaar(item, data);
  const bron = el('p', 'eis-bron');
  bron.append(icoon('document'));
  const naam = el('span', null, 'Bron: ');
  if (delen.url) {
    const link = el('a', 'utrecht-link', delen.naam);
    link.href = delen.url;
    link.target = '_blank';
    link.rel = 'noopener';
    link.append(el('span', 'sr-only', ' (opent in een nieuw venster)'));
    naam.append(link);
  } else {
    naam.append(document.createTextNode(delen.naam));
  }
  bron.append(naam);
  delen.rest.forEach((deel) => bron.append(el('span', 'scheiding'), el('span', null, deel)));
  if (delen.vanaf) bron.append(el('span', 'scheiding'), el('span', null, 'geldt vanaf ' + delen.vanaf));
  if (item.status === 'wettelijk') bron.append(el('span', 'scheiding'), el('strong', null, 'wettelijk'));
  lijf.append(bron);

  const kruis = bouwKruisverwijzing(item);
  if (kruis) {
    // Staan de SOV-doelen al in de bronregel, dan hoeft de losse regel eronder niet.
    if (delen.doelenGenoemd) kruis.querySelectorAll('.koppeling-sov').forEach((p) => p.remove());
    if (kruis.childNodes.length) lijf.append(kruis);
  }

  if (lijstId === 'weggelaten' && item.reden) {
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
    const waarom = el('div', 'waarom');
    waarom.append(el('h3', null,
      lijstId === 'weggelaten' ? 'Waarom is deze eis weggelaten?' : 'Waarom staat deze eis erbij?'));
    const ul = el('ul');
    item.spoor.forEach((zin) => ul.append(el('li', null, zin)));
    waarom.append(ul);
    lijf.append(waarom);
  }
  return lijf;
}

// Eén eis in de lijst: een regel van vaste hoogte. Een klik opent het zijpaneel.
function bouwEisRij(item) {
  const li = el('li');
  const rij = el('button', 'eis-rij');
  rij.type = 'button';
  rij.id = 'eis-' + item.id;
  rij.setAttribute('aria-haspopup', 'dialog');
  rij.append(icoon('document', 'eis-icoon'), el('span', 'eis-id', item.id), el('span', 'eis-streep'),
    el('span', 'eis-titel', item.titel));
  if (item.status === 'wettelijk') rij.append(el('span', 'utrecht-data-badge merk-wet', 'Wettelijk'));
  // Valt alleen weg doordat u zelf een lager niveau koos dan de regels aangeven.
  if (item.door_lager_niveau) rij.append(el('span', 'utrecht-data-badge merk-lager', 'Door lager niveau'));
  rij.append(icoon('rechts', 'eis-pijl'));
  rij.title = item.titel;
  rij.addEventListener('click', () => openEis(item.id));
  li.append(rij);
  return li;
}

function gefilterd(data) {
  const alles = data[lijst] || [];
  const tekst = zoek.trim().toLowerCase();
  return alles.filter((item) =>
    (!dimensie || (item.dimensie || 'overig') === dimensie) &&
    (!tekst || (item.id + ' ' + item.titel + ' ' + (item.tekst || '')).toLowerCase().includes(tekst)));
}

// Hoeveel regels passen er in de hoogte? Op een smal scherm een vast aantal.
function meetPerBlad() {
  const doel = $('#eisenlijst');
  if (!VAST.matches) {
    doel.style.removeProperty('--rij');
    return PER_BLAD_SMAL;
  }
  const hoogte = doel.clientHeight;
  const aantal = Math.max(1, Math.floor((hoogte + RIJ_TUSSEN) / (RIJ_HOOGTE + RIJ_TUSSEN)));
  // De ruimte die overblijft, verdelen over de regels: dan vult de lijst de hoogte netjes.
  const rij = Math.min(56, Math.floor((hoogte + RIJ_TUSSEN) / aantal) - RIJ_TUSSEN);
  doel.style.setProperty('--rij', Math.max(RIJ_HOOGTE, rij) + 'px');
  return aantal;
}

// Welke paginanummers staan er: allemaal als het er weinig zijn, anders de eerste, de laatste
// en de buren van de huidige, met een beletselteken ertussen.
function bladNummers(aantal, huidig) {
  // Op een smal scherm is er plek voor vier nummers van 44 pixels breed.
  const smal = !VAST.matches;
  if (aantal <= (smal ? 4 : 7)) return Array.from({ length: aantal }, (_, i) => i + 1);
  const set = smal ? new Set([1, aantal, huidig]) : new Set([1, aantal, huidig - 1, huidig, huidig + 1]);
  if (smal && huidig === 1) set.add(2);
  if (smal && huidig === aantal) set.add(aantal - 1);
  if (!smal && huidig <= 3) [2, 3, 4].forEach((n) => set.add(n));
  if (!smal && huidig >= aantal - 2) [aantal - 1, aantal - 2, aantal - 3].forEach((n) => set.add(n));
  const nrs = [...set].filter((n) => n >= 1 && n <= aantal).sort((a, b) => a - b);
  const uit = [];
  nrs.forEach((n, i) => {
    if (i && n - nrs[i - 1] > 1) uit.push(null);
    uit.push(n);
  });
  return uit;
}

function naarBlad(n, sleutel) {
  blad = n;
  bouwLijst(uitkomst);
  const terug = document.querySelector('#paginering [data-sleutel="' + sleutel + '"]:not([aria-disabled="true"])') ||
    document.querySelector('#paginering [aria-current="page"]');
  if (terug) terug.focus();
}

function bouwPaginering(aantal) {
  const nav = $('#paginering');
  nav.textContent = '';
  nav.classList.toggle('verborgen', aantal <= 1);
  if (aantal <= 1) return;

  const relatief = (tekst, sleutel, naar, soort) => {
    const uit = naar < 1 || naar > aantal;
    const b = el('button', 'utrecht-pagination__relative-link utrecht-pagination__relative-link--' + soort +
      (uit ? ' utrecht-pagination__relative-link--disabled' : ''));
    b.type = 'button';
    b.dataset.sleutel = sleutel;
    if (soort === 'prev') b.append(icoon('links'));
    b.append(el('span', 'rel-tekst', tekst));
    b.append(el('span', 'sr-only', ' pagina'));
    if (soort === 'next') b.append(icoon('rechts'));
    // Niet het attribuut disabled: dan zou de focus wegvallen zodra u op de laatste pagina komt.
    if (uit) b.setAttribute('aria-disabled', 'true');
    b.addEventListener('click', () => { if (!uit) naarBlad(naar, sleutel); });
    return b;
  };

  nav.append(relatief('Vorige', 'vorige', blad - 1, 'prev'));
  const groep = el('span', 'utrecht-pagination__pages');
  groep.setAttribute('role', 'group');
  bladNummers(aantal, blad).forEach((n) => {
    if (n === null) {
      const gat = el('span', 'blad-gat', '…');
      gat.setAttribute('aria-hidden', 'true');
      groep.append(gat);
      return;
    }
    const b = el('button', 'utrecht-pagination__page-link' + (n === blad ? ' utrecht-pagination__page-link--current' : ''));
    b.type = 'button';
    b.dataset.sleutel = 'blad-' + n;
    b.append(el('span', 'sr-only', 'Pagina '), document.createTextNode(n));
    if (n === blad) b.setAttribute('aria-current', 'page');
    b.addEventListener('click', () => naarBlad(n, 'blad-' + n));
    groep.append(b);
  });
  nav.append(groep);
  nav.append(relatief('Volgende', 'volgende', blad + 1, 'next'));
}

function bouwLijst(data) {
  const alles = data[lijst] || [];
  $('#lijst-uitleg').textContent = LIJST_UITLEG[lijst];
  const getoond = gefilterd(data);
  const doel = $('#eisenlijst');
  doel.textContent = '';
  perBlad = meetPerBlad();
  const bladen = Math.max(1, Math.ceil(getoond.length / perBlad));
  blad = Math.min(Math.max(1, blad), bladen);
  const telling = $('#lijst-telling');

  if (!alles.length) {
    doel.append(el('li', 'lijst-leeg', 'Geen eisen in deze lijst.'));
    telling.textContent = '';
    bouwPaginering(1);
    return;
  }
  if (!getoond.length) {
    doel.append(el('li', 'lijst-leeg', 'Niets gevonden. Probeer een ander woord of kies alle dimensies.'));
    telling.textContent = `0 gevonden · ${alles.length} in deze lijst`;
    bouwPaginering(1);
    return;
  }
  const van = (blad - 1) * perBlad;
  const stuk = getoond.slice(van, van + perBlad);
  stuk.forEach((item) => doel.append(bouwEisRij(item)));
  const bereik = stuk.length > 1 ? `${van + 1}–${van + stuk.length}` : `${van + 1}`;
  telling.textContent = getoond.length === alles.length
    ? `${bereik} van ${alles.length} eisen`
    : `${bereik} van ${getoond.length} gevonden · ${alles.length} in deze lijst`;
  bouwPaginering(bladen);
}

function vulDimensies(data) {
  const keuze = $('#dimensie');
  const alle = LIJSTEN.flatMap((l) => data[l.id] || []);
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
  if (!dims.some((d) => d.id === dimensie)) dimensie = '';
  keuze.value = dimensie;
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
  wisUitleg();
}

/* ---------- het zijpaneel ---------- */

const PANEEL_DELEN = ['eis', 'niveau', 'schaal', 'model', 'vergelijk'];

function toonPaneel(soort, label, labelKlas, titel) {
  const paneel = $('#paneel');
  paneelSoort = soort;
  PANEEL_DELEN.forEach((d) => { $('#paneel-' + d).hidden = d !== soort; });
  const l = $('#paneel-label');
  l.className = 'label-materiaal ' + labelKlas;
  l.textContent = label;
  $('#paneel-titel').textContent = titel;
  paneel.dataset.soort = soort;
  if (!paneel.open) paneel.showModal();
  paneel.scrollTop = 0;
  $('#paneel-titel').focus();
}

function sluitPaneel() {
  const paneel = $('#paneel');
  if (paneel.open) paneel.close();
}

function vindEis(id) {
  for (const l of LIJSTEN) {
    const item = (uitkomst[l.id] || []).find((i) => i.id === id);
    if (item) return { item, lijstId: l.id, label: l.label };
  }
  return null;
}

function openEis(id) {
  const gevonden = uitkomst && vindEis(id);
  if (!gevonden) return;
  paneelEis = id;
  const doel = $('#paneel-eis');
  doel.textContent = '';
  const plek = el('p', 'paneel-plek');
  plek.append(el('span', 'eis-id', id), el('span', 'utrecht-data-badge plek-merk', gevonden.label));
  doel.append(plek, eisInhoud(gevonden.item, uitkomst, gevonden.lijstId));
  const alOpen = $('#paneel').open && paneelSoort === 'eis';
  if (alOpen) {
    // Bladeren: het paneel blijft staan en de focus blijft op de knop waar hij was.
    $('#paneel-titel').textContent = gevonden.item.titel;
    $('#paneel').scrollTop = 0;
  } else {
    toonPaneel('eis', 'Regel bepaalt', 'label-regel', gevonden.item.titel);
  }
  werkEisNavBij();
}

/* Vorige en volgende eis: binnen de lijst van het tabblad dat openstaat, met het filter en de
 * zoekterm erop. Staat de eis in het paneel niet in die lijst (bijvoorbeeld geopend vanuit de
 * uitleg van het model), dan zijn de knoppen uit. */
function eisBuren() {
  const rij = uitkomst ? gefilterd(uitkomst) : [];
  const plek = rij.findIndex((i) => i.id === paneelEis);
  return { rij, plek };
}

function werkEisNavBij() {
  const { rij, plek } = eisBuren();
  const zet = (knopId, uit) => {
    const b = $(knopId);
    // aria-disabled in plaats van disabled: dan valt de focus niet weg aan het eind van de lijst.
    b.setAttribute('aria-disabled', String(uit));
  };
  zet('#eis-vorige', plek <= 0);
  zet('#eis-volgende', plek < 0 || plek >= rij.length - 1);
  $('#eis-plek').textContent = plek < 0 ? '' : `Eis ${plek + 1} van ${rij.length}`;
}

function bladerEis(stap) {
  if (paneelSoort !== 'eis') return;
  const { rij, plek } = eisBuren();
  const naar = plek < 0 ? null : rij[plek + stap];
  if (!naar) return;
  // De lijst erachter bladert mee, zodat u bij het sluiten op de goede pagina staat.
  blad = Math.floor((plek + stap) / perBlad) + 1;
  bouwLijst(uitkomst);
  openEis(naar.id);
}

/* 'Waarom dit niveau?' Bovenaan de redenering van de regels. Daaronder kunt u zelf een ander
 * niveau kiezen. De motor rekent daar alleen mee als er een reden bij staat; die regel staat in
 * regels/niveau.yaml, niet hier. Alle vier de niveaus mogen, hoger of lager. */
const SEAL_KEUZES = ['SEAL-1', 'SEAL-2', 'SEAL-3', 'SEAL-4'];

function openNiveau(naar) {
  const n = (uitkomst && uitkomst.niveau) || {};
  const eigen = n.herkomst === 'eigen keuze';
  const regels = n.indicatief || n.seal;
  const doel = $('#paneel-niveau');
  doel.textContent = '';
  if (n.waarschuwing) doel.append(bouwLetOp(n.waarschuwing));
  doel.append(el('p', null, n.redenering || ''));
  if (uitkomst && uitkomst.dacc) doel.append(bouwDaccUitleg(uitkomst));

  const form = el('form', 'niveau-form');
  form.noValidate = true;
  const groep = el('fieldset', 'utrecht-form-fieldset utrecht-form-fieldset--html-fieldset keuzes');
  groep.append(el('legend', 'utrecht-form-fieldset__legend utrecht-form-fieldset__legend--html-legend stap-legenda',
    'Kiest u zelf een ander niveau?'));
  groep.append(el('p', 'utrecht-form-field-description stap-uitleg',
    'U mag afwijken van wat de regels aangeven, hoger of lager. Dat kan alleen met een reden; ' +
    'die komt in het document te staan.'));
  const rooster = el('div', 'niveau-keuzes');
  SEAL_KEUZES.forEach((seal) => {
    const veld = el('div', 'utrecht-form-field utrecht-form-field--radio keuze');
    const rondje = el('input', 'utrecht-radio-button utrecht-radio-button--html-input');
    rondje.type = 'radio';
    rondje.name = 'niveau-keuze';
    rondje.id = 'niveau-' + seal;
    rondje.value = seal;
    rondje.checked = seal === n.seal;
    const label = el('label', 'utrecht-form-label utrecht-form-label--radio',
      seal === regels ? seal + ' — volgens de regels' : seal);
    label.setAttribute('for', rondje.id);
    veld.append(rondje, label);
    rooster.append(veld);
  });
  groep.append(rooster);
  form.append(groep);

  const redenVeld = el('div', 'utrecht-form-field niveau-reden');
  const redenLabel = el('label', 'utrecht-form-label', 'Waarom kiest u dit niveau?');
  redenLabel.setAttribute('for', 'niveau-reden');
  const hulp = el('p', 'utrecht-form-field-description', 'Verplicht. Bijvoorbeeld een besluit van het bestuur.');
  hulp.id = 'niveau-reden-hulp';
  const reden = el('textarea', 'utrecht-textarea utrecht-textarea--html-textarea');
  reden.id = 'niveau-reden';
  reden.rows = 3;
  reden.required = true;
  reden.value = eigen ? ((invoer && invoer.niveau_reden) || '') : '';
  reden.setAttribute('aria-describedby', 'niveau-reden-hulp niveau-fout');
  const fout = el('p', 'utrecht-form-field-error-message niveau-fout');
  fout.id = 'niveau-fout';
  fout.setAttribute('role', 'alert');
  redenVeld.append(redenLabel, hulp, reden, fout);
  form.append(redenVeld);

  const knoppen = el('div', 'stap-knoppen');
  const toepassen = el('button', 'utrecht-button utrecht-button--primary-action', 'Niveau toepassen');
  toepassen.type = 'submit';
  knoppen.append(toepassen);
  form.append(knoppen);

  // Zolang het niveau van de regels gekozen is, hoeft er geen reden bij.
  const gekozenSeal = () => (form.querySelector('input[name="niveau-keuze"]:checked') || {}).value;
  // De waarschuwing bij een lager niveau staat er vóór het toepassen. De tekst komt uit de
  // regels: het scherm vraagt de motor wat hij bij deze keuze zou zeggen, zonder iets te wijzigen.
  const vooraf = el('div', 'niveau-vooraf');
  vooraf.setAttribute('role', 'alert');
  groep.after(vooraf);
  let voorafTeller = 0;
  const toonVooraf = async (seal) => {
    const mijn = ++voorafTeller;
    vooraf.textContent = '';
    if (SEAL_KEUZES.indexOf(seal) >= SEAL_KEUZES.indexOf(regels)) return;
    try {
      const proef = await bereken(Object.assign({}, invoer, { niveau_keuze: seal, niveau_reden: 'proef, nog niet toegepast' }));
      if (mijn !== voorafTeller) return;
      if (proef.niveau && proef.niveau.waarschuwing) {
        const weg = (proef.weggelaten || []).filter((w) => w.door_lager_niveau).length;
        vooraf.append(bouwLetOp(proef.niveau.waarschuwing +
          (weg ? ` Het gaat om ${weg} ${weg === 1 ? 'eis' : 'eisen'}.` : '')));
      }
    } catch (e) { /* geen waarschuwing te tonen; bij het toepassen meldt de motor zelf een fout */ }
  };
  const werkBij = () => {
    const afwijkend = gekozenSeal() !== regels;
    redenVeld.hidden = !afwijkend;
    toonVooraf(gekozenSeal());
    toepassen.textContent = afwijkend ? 'Niveau toepassen'
      : (eigen ? 'Terug naar het niveau van de regels' : 'Niveau toepassen');
    toepassen.disabled = !afwijkend && !eigen;
    fout.textContent = '';
    reden.removeAttribute('aria-invalid');
  };
  form.addEventListener('change', (e) => { if (e.target.name === 'niveau-keuze') werkBij(); });
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    pasNiveauToe(gekozenSeal(), regels, reden, fout, toepassen);
  });
  werkBij();
  doel.append(form);
  toonPaneel('niveau', 'Regel bepaalt', 'label-regel', 'Waarom ' + (n.seal || 'dit niveau') + '?');
  // Via 'meer' bij de DACC-indicatie: dat stukje in beeld.
  const stuk = naar === 'dacc' && $('#dacc-uitleg');
  if (stuk) setTimeout(() => { stuk.scrollIntoView({ block: 'nearest' }); }, 60);
}

function bouwLetOp(tekst) {
  const blok = el('p', 'let-op');
  blok.append(icoon('let-op'), el('strong', null, 'Let op: '), document.createTextNode(tekst));
  return blok;
}

async function pasNiveauToe(seal, regels, reden, fout, knopToepassen) {
  const afwijkend = seal !== regels;
  const tekst = reden.value.trim();
  if (afwijkend && !tekst) {
    fout.textContent = 'Geef een reden. Zonder reden rekent de tool niet met een eigen niveau.';
    reden.setAttribute('aria-invalid', 'true');
    reden.focus();
    return;
  }
  // Eerst proberen met een kopie: zegt de motor nee, dan blijft alles zoals het was.
  const proef = Object.assign({}, invoer);
  if (afwijkend) {
    proef.niveau_keuze = seal;
    proef.niveau_reden = tekst;
  } else {
    delete proef.niveau_keuze;
    delete proef.niveau_reden;
  }
  const mijn = ++rekenTeller;
  knopToepassen.disabled = true;
  try {
    const u = await bereken(proef);
    if (mijn !== rekenTeller) return;
    invoer = proef;
    delete cache[gekozen];
    sluitPaneel();
    neemOver(u, 'Door uw niveaukeuze');
  } catch (e) {
    if (mijn !== rekenTeller) return;
    fout.textContent = e instanceof MotorWeg ? GEEN_MOTOR : e.message;
  } finally {
    knopToepassen.disabled = false;
  }
}

/* ---------- rekenen en kiezen ---------- */

const GEEN_MOTOR = 'Er is geen verbinding met de motor. Start hem met: python app/server.py';

// Toont de nieuwe uitkomst en zegt erbij wat er veranderde ten opzichte van de vorige.
function neemOver(nieuw, aanleiding) {
  const v = uitkomst ? verschilMet(uitkomst, nieuw) : { zin: '', voluit: '', licht: new Set() };
  wijziging = v.zin;
  veranderd = v.licht;
  uitkomst = nieuw;
  melding(null);
  toonUitkomst(nieuw);
  // Voor schermlezers: alleen de verandering wordt voorgelezen, en alleen als er een is.
  $('#wijziging-live').textContent = v.voluit ? (aanleiding || 'Door uw antwoord') + ': ' + v.voluit : '';
  veranderd = new Set();   // het oplichten hoort bij deze ene keer tekenen
}

// Duurt het rekenen merkbaar lang, dan staat er 'Bezig…' onder de balk.
function toonBezig(aan) {
  $('#resultaat').toggleAttribute('aria-busy', aan);
  $('#bezig').classList.toggle('verborgen', !aan);
  // 'Bezig' staat op de plek van de samenvatting, niet erbij: zo verspringt de lijst niet.
  $('#voortgang-tekst').classList.toggle('verborgen', aan);
}

async function reken() {
  if (!invoer) return;
  const mijn = ++rekenTeller;
  $('#resultaat').setAttribute('aria-busy', 'true');
  const klok = setTimeout(() => { if (mijn === rekenTeller) toonBezig(true); }, 250);
  try {
    const u = await bereken(invoer);
    if (mijn !== rekenTeller) return;
    // Eerst 'Bezig' weg: de lijst meet zijn hoogte bij het tekenen.
    clearTimeout(klok);
    toonBezig(false);
    neemOver(u);
  } catch (fout) {
    if (mijn !== rekenTeller) return;
    melding(fout instanceof MotorWeg ? GEEN_MOTOR : fout.message, true);
  } finally {
    clearTimeout(klok);
    if (mijn === rekenTeller) toonBezig(false);
  }
}

async function uitkomstVan(naam) {
  if (cache[naam]) return cache[naam];
  const inv = await api('/api/testaankopen/' + encodeURIComponent(naam));
  cache[naam] = await bereken(inv);
  return cache[naam];
}

// 'Begin met een voorbeeld': een lege aankoop met alleen een omschrijving. De tekst staat in
// voorbeeld.json, niet hier. Er zijn dan nog geen antwoorden; het model kan ze voorstellen.
const VOORBEELD = 'voorbeeld';
// 'Nieuwe aankoop': helemaal leeg, ook de omschrijving.
const NIEUW = 'nieuw';

async function laadInvoer(naam) {
  if (naam === NIEUW) {
    return { naam: 'nieuwe-aankoop', aanschaf: { kort: NAAM_LEEG, organisatie: '', omschrijving: '' },
      antwoorden: {}, scope: {} };
  }
  const kwestie = kwesties.find((k) => k.naam === naam);
  if (!kwestie && naam !== VOORBEELD) return api('/api/testaankopen/' + encodeURIComponent(naam));
  // Een kwestie uit kwesties.json, of het Roosterpakket uit voorbeeld.json: alleen een omschrijving.
  const vb = kwestie && !kwestie.bestand ? kwestie : await api((kwestie && kwestie.bestand) || 'voorbeeld.json');
  return { naam: vb.naam, aanschaf: { kort: vb.kort, organisatie: vb.organisatie, omschrijving: vb.omschrijving },
    antwoorden: {}, scope: {} };
}

// Een lege aankoop met alleen een omschrijving (Nieuwe aankoop, een kwestie of het voorbeeld).
function isLeeg(naam) {
  return naam === NIEUW || naam === VOORBEELD || kwesties.some((k) => k.naam === naam);
}

async function kies(naam) {
  gekozen = naam;
  $('#keuze-case').value = naam;
  try {
    invoer = await laadInvoer(naam);
    invoer.antwoorden = invoer.antwoorden || {};
    invoer.scope = invoer.scope || {};
    uitkomst = await bereken(invoer);
    cache[naam] = uitkomst;
    // Bij het voorbeeld staat de omschrijving open: daar begint u, en daar staat de knop.
    openStap = isLeeg(naam) ? 'aanschaf' : undefined;
    blad = 1;
    nootOpen = false;
    formeelWeetNiet = false;
    uitschrijven = null;
    wisVoorstellen();
    wijziging = '';
    veranderd = new Set();
    $('#wijziging-live').textContent = '';
    melding(null);
    toonUitkomst(uitkomst);
  } catch (fout) {
    melding(fout instanceof MotorWeg ? GEEN_MOTOR : fout.message, true);
  }
}

function vulKeuzelijst(keuze, metVoorbeeld) {
  keuze.textContent = '';
  if (!metVoorbeeld) {
    // De vergelijking kan alleen met een testaankoop.
    testaankopen.forEach((t) => {
      const o = el('option', null, t.kort || t.titel || t.naam);
      o.value = t.naam;
      keuze.append(o);
    });
    return;
  }
  const leeg = el('option', null, 'Nieuwe aankoop');
  leeg.value = NIEUW;
  // De drie kwesties voor de demo (kwesties.json). Lukt het laden niet, dan het oude voorbeeld.
  const demo = el('optgroup');
  demo.label = 'Voorbeelden voor de demo';
  (kwesties.length ? kwesties : [{ naam: VOORBEELD, kort: 'Begin met een voorbeeld' }]).forEach((k) => {
    const o = el('option', null, (k.letter ? k.letter + '. ' : '') + k.kort);
    o.value = k.naam;
    demo.append(o);
  });
  const groep = el('optgroup');
  groep.label = 'Testaankopen';
  testaankopen.forEach((t) => {
    const o = el('option', null, t.kort || t.titel || t.naam);
    o.value = t.naam;
    groep.append(o);
  });
  keuze.append(leeg, demo, groep);
}

/* ---------- model legt uit ---------- */

function wisUitleg() {
  $('#model-tekst').textContent = '';
  $('#model-melding').textContent = '';
  $('#knop-uitleg').disabled = !uitkomst;
}

// Vanuit de uitleg naar een eis: het tabblad en de pagina erachter gaan mee, het paneel
// toont de eis.
function naarEis(id) {
  const gevonden = vindEis(id);
  if (!gevonden) return;
  lijst = gevonden.lijstId;
  zoek = '';
  dimensie = '';
  $('#zoek').value = '';
  vulDimensies(uitkomst);
  bouwLijsttabs(uitkomst);
  blad = 1;
  bouwLijst(uitkomst);
  const plek = (uitkomst[lijst] || []).findIndex((i) => i.id === id);
  blad = Math.floor(plek / perBlad) + 1;
  bouwLijst(uitkomst);
  openEis(id);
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
      ids.append(knop('utrecht-link-button utrecht-link-button--html-button utrecht-link-button--inline', id,
        () => naarEis(id)));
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
  li.append(el('p', 'klein', 'Hier: ' + PLAATS[info.plaats] + '. ' +
    redenInAnder(ander, info.item.id).replace(/^daar/, 'Daar')));
  return li;
}

async function toonVergelijking() {
  const doel = $('#vergelijk-uitkomst');
  const naam = $('#keuze-ander').value;
  doel.textContent = '';
  doel.append(el('p', 'klein', 'Bezig met rekenen…'));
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
    doel.append(el('h3', null, kop));
    const ul = el('ul', 'verschillen');
    if (!items.length) ul.append(el('li', null, 'Geen.'));
    items.forEach((i) => ul.append(bouwVerschil(i, tegen)));
    doel.append(ul);
  });
  const gelijk = [...blijftHier.keys()].filter((id) => blijftDaar.has(id)).length;
  doel.append(el('p', 'klein', `${gelijk} eisen blijven in allebei staan. Alleen de verschillen staan hierboven.`));
}

function openVergelijk() {
  if (!uitkomst) return;
  const keuze = $('#keuze-ander');
  const was = keuze.value;
  vulKeuzelijst(keuze);
  const standaard = gekozen === 'ggd-forensisch' ? 'bag-purmerend-seal3' : 'ggd-forensisch';
  keuze.value = was && testaankopen.some((t) => t.naam === was) ? was : standaard;
  if (!keuze.value && keuze.options.length) keuze.selectedIndex = 0;
  toonPaneel('vergelijk', 'Regel bepaalt', 'label-regel', 'Vergelijk met een andere aankoop');
  toonVergelijking();
}

/* ---------- exporteren en afdrukken ---------- */

function downloadMarkdown() {
  if (!uitkomst) return;
  // Het document zegt erbij welke antwoorden uit een voorstel van het model komen.
  const tekst = window.Export.maakMarkdown(Object.assign({}, uitkomst, { voorstel: voorstelVoorExport() }));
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

// Afdrukken geeft geen afdruk van het scherm, maar een eigen document: een voorpagina en zeven
// hoofdstukken, opgebouwd uit de uitkomst (afdruk.js, opmaak in afdruk.css). Het wordt vlak voor
// het afdrukken gemaakt en gaat daarna weer weg. Het scherm zelf verandert niet.
function vragenVoorAfdruk() {
  // De omschrijving van de aankoop staat al boven de tabel; hier alleen de keuzevragen.
  return alleVragen().filter((v) => v.soort !== 'tekst').map((v) => {
    let antwoord = '';
    if (v.beantwoord) {
      const optie = (v.opties || []).find((o) => o.sleutel === v.gekozen);
      antwoord = optie ? optie.label : String(v.gekozen);
    }
    return { vraag: v.vraag, antwoord, viaVoorstel: overgenomen.has(v.sleutel) };
  });
}

// Wat er afgedrukt wordt: het advies (standaard), of de vragenlijst voor leveranciers. De
// vragenlijst komt van de server (alleen de eisen 'in het bestek') en wordt vooraf opgehaald.
let afdrukVragenlijst = null;

function invoerVoorServer() {
  bewaarOmschrijving();
  return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(invoer) };
}

function naamVanAankoop() {
  const a = (uitkomst && uitkomst.aanschaf) || {};
  return a.kort || a.omschrijving || 'Aankoop';
}

// Zet de vragenlijst klaar voor de eerstvolgende afdruk.
async function bereidVragenlijstVoor() {
  const lijst = await api('/api/vragenlijst', invoerVoorServer());
  afdrukVragenlijst = lijst;
  return lijst;
}

async function drukVragenlijstAf() {
  if (!uitkomst) return;
  try {
    await bereidVragenlijstVoor();
    melding('');
    window.print();
  } catch (fout) {
    melding(fout instanceof MotorWeg ? GEEN_MOTOR : fout.message, true);
  }
}

// Het invulbestand voor de leverancier. De server maakt het; het scherm bewaart het alleen.
async function downloadVragenlijstCsv() {
  if (!uitkomst) return;
  try {
    const antwoord = await fetch('/api/vragenlijst.csv', invoerVoorServer());
    if (!antwoord.ok) {
      const data = await antwoord.json().catch(() => ({}));
      throw new Error(data.fout || 'Het invulbestand kon niet gemaakt worden.');
    }
    const blob = await antwoord.blob();
    const url = URL.createObjectURL(blob);
    const link = el('a');
    link.href = url;
    link.download = 'vragenlijst-' + (naamVanAankoop().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'aankoop') + '.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    melding('');
  } catch (fout) {
    melding(fout instanceof TypeError ? GEEN_MOTOR : fout.message, true);
  }
}

function toonBevestiging(tekst, link) {
  const doel = $('#bevestiging-tekst');
  doel.textContent = tekst ? tekst + ' ' : '';
  if (tekst && link) {
    const a = el('a', 'utrecht-link utrecht-link--html-a', link.tekst);
    a.href = link.href;
    doel.append(a);
    doel.append(document.createTextNode('.'));
  }
  $('#bevestiging').classList.toggle('verborgen', !tekst);
  // De bevestiging verdwijnt vanzelf. Niet zolang de muis erop staat of de link de focus heeft:
  // dan is iemand haar aan het lezen of gebruiken.
  clearTimeout(bevestigingKlok);
  if (tekst) bevestigingKlok = setTimeout(sluitBevestigingVanzelf, BEVESTIGING_MS);
}

const BEVESTIGING_MS = 10000;
let bevestigingKlok = null;

function sluitBevestigingVanzelf() {
  const blok = $('#bevestiging');
  if (blok.matches(':hover') || blok.contains(document.activeElement)) {
    bevestigingKlok = setTimeout(sluitBevestigingVanzelf, 2000);
    return;
  }
  toonBevestiging('');
}

// De aanvraag gaat naar de lokale database van de server. Daarna kunnen de antwoorden van
// leveranciers erbij, op de pagina 'Offertes vergelijken'.
async function bewaarAanvraag() {
  if (!uitkomst) return;
  bewaarOmschrijving();
  const a = uitkomst.aanschaf || {};
  try {
    const nieuw = await api('/api/aanvraag', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ naam: naamVanAankoop(), organisatie: a.organisatie || '', invoer }) });
    melding('');
    toonBevestiging('Opgeslagen. U kunt nu antwoorden van leveranciers toevoegen in',
      { tekst: 'Offertes vergelijken', href: 'vergelijken.html?aanvraag=' + encodeURIComponent(nieuw.id) });
    $('#knop-export').focus();
  } catch (fout) {
    toonBevestiging('');
    melding(fout instanceof MotorWeg ? GEEN_MOTOR : 'De aanvraag is niet opgeslagen. ' + fout.message, true);
  }
}

function maakPrintversie() {
  verwijderPrintversie();
  if (!uitkomst) return;
  sluitPaneel();
  const blok = el('div', 'printversie');
  blok.id = 'printversie';
  const doc = afdrukVragenlijst
    ? window.Afdruk.bouwVragenlijst(afdrukVragenlijst, { naam: naamVanAankoop() })
    : window.Afdruk.bouw(uitkomst, { vragen: vragenVoorAfdruk(), voorstel: voorstelVoorExport() });
  blok.append(doc);
  document.head.append(window.Afdruk.voetStijl(doc.dataset.voet));
  document.body.append(blok);
}

function verwijderPrintversie() {
  const oud = document.getElementById('printversie');
  if (oud) oud.remove();
  const voet = document.getElementById('afdruk-voet');
  if (voet) voet.remove();
}

function sluitExportmenu() {
  $('#exportmenu').classList.add('verborgen');
  $('#knop-export').setAttribute('aria-expanded', 'false');
}

/* ---------- start ---------- */

async function start() {
  $('#knop-help').addEventListener('click', () => {
    const open = $('#helppaneel').classList.toggle('verborgen') === false;
    $('#knop-help').setAttribute('aria-expanded', String(open));
  });
  $('#keuze-case').addEventListener('change', (e) => kies(e.target.value));
  $('#zoek').addEventListener('input', (e) => { zoek = e.target.value; blad = 1; if (uitkomst) bouwLijst(uitkomst); });
  $('#dimensie').addEventListener('change', (e) => { dimensie = e.target.value; blad = 1; if (uitkomst) bouwLijst(uitkomst); });
  $('#knop-niveau').addEventListener('click', openNiveau);
  $('#knop-seal').addEventListener('click', () => toonSealUitleg(!sealUitlegOpen()));
  $('#knop-schaal').addEventListener('click', openSchaal);
  $('#knop-vergelijk').addEventListener('click', openVergelijk);
  $('#keuze-ander').addEventListener('change', toonVergelijking);
  $('#knop-voorstel-open').addEventListener('click', openVoorstel);
  $('#knop-uitleg-open').addEventListener('click', () =>
    toonPaneel('model', 'Model legt uit', 'label-model', 'Uitleg in gewone taal'));
  $('#knop-uitleg').addEventListener('click', vraagUitleg);
  $('#paneel-sluit').addEventListener('click', sluitPaneel);
  // Een klik naast het paneel sluit het ook.
  $('#paneel').addEventListener('click', (e) => { if (e.target === $('#paneel')) sluitPaneel(); });
  $('#paneel').addEventListener('close', () => { paneelSoort = null; paneelEis = null; });
  $('#eis-vorige').addEventListener('click', () => bladerEis(-1));
  $('#eis-volgende').addEventListener('click', () => bladerEis(1));
  // Met de pijltjes naar de vorige en volgende eis, zolang de focus in het paneel staat en
  // niet in een veld waar de pijltjes iets anders doen.
  $('#paneel').addEventListener('keydown', (e) => {
    if (paneelSoort !== 'eis' || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.target.closest('input, textarea, select')) return;
    if (e.key === 'ArrowRight') { e.preventDefault(); bladerEis(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); bladerEis(-1); }
  });

  $('#knop-export').addEventListener('click', () => {
    const open = $('#exportmenu').classList.toggle('verborgen') === false;
    $('#knop-export').setAttribute('aria-expanded', String(open));
  });
  document.querySelector('[data-actie="markdown"]').addEventListener('click', () => {
    sluitExportmenu();
    downloadMarkdown();
  });
  document.querySelector('[data-actie="print"]').addEventListener('click', () => {
    sluitExportmenu();
    window.print();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    sluitExportmenu();
    if (!$('#bevestiging').classList.contains('verborgen')) {
      const hadFocus = $('#bevestiging').contains(document.activeElement);
      toonBevestiging('');
      if (hadFocus) $('#knop-export').focus();
    }
    if (!$('#helppaneel').classList.contains('verborgen')) $('#knop-help').click();
    if (sealUitlegOpen() && !$('#paneel').open) {
      toonSealUitleg(false);
      $('#knop-seal').focus();
    }
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.export-houder')) sluitExportmenu();
    if (!e.target.closest('#seal-uitleg') && !e.target.closest('#knop-seal')) toonSealUitleg(false);
  });
  window.addEventListener('beforeprint', maakPrintversie);
  window.addEventListener('afterprint', () => {
    verwijderPrintversie();
    afdrukVragenlijst = null;   // de volgende afdruk is weer het advies
  });
  document.querySelector('[data-actie="vragenlijst-pdf"]').addEventListener('click', () => {
    sluitExportmenu();
    drukVragenlijstAf();
  });
  document.querySelector('[data-actie="vragenlijst-csv"]').addEventListener('click', () => {
    sluitExportmenu();
    downloadVragenlijstCsv();
  });
  document.querySelector('[data-actie="aanvraag"]').addEventListener('click', () => {
    sluitExportmenu();
    bewaarAanvraag();
  });

  // Verandert de hoogte van het scherm, dan passen er meer of minder eisen op een pagina.
  let wacht = null;
  const opnieuwMeten = () => {
    clearTimeout(wacht);
    wacht = setTimeout(() => {
      if (uitkomst && meetPerBlad() !== perBlad) bouwLijst(uitkomst);
    }, 80);
  };
  window.addEventListener('resize', opnieuwMeten);
  VAST.addEventListener('change', opnieuwMeten);

  try {
    testaankopen = await api('/api/testaankopen');
  } catch (fout) {
    melding(GEEN_MOTOR, true);
    return;
  }
  // De drie kwesties voor de demo. Lukt dat niet, dan staat alleen het oude voorbeeld in de lijst.
  try {
    kwesties = (await api('kwesties.json')).kwesties || [];
  } catch (fout) {
    kwesties = [];
  }
  // De IBD-lijst voor de procesvraag. Lukt dat niet, dan heeft die vraag alleen 'Staat er niet bij'.
  try {
    ibdLijst = await api('/api/ibd-processen');
  } catch (fout) {
    ibdLijst = null;
  }
  vulKeuzelijst($('#keuze-case'), true);

  try {
    const info = await api('/api/uitleg');
    $('#model-verstuurd').textContent = info.verstuurd + ' Er gaat pas iets naar buiten als u op de knop klikt.';
    if (info.nepmodel) $('#model-stempel').textContent = 'Nepmodel aan: geen GreenPT, vaste zinnen.';
    uitschrijvenNep = !!info.nepmodel;
  } catch (fout) { /* de knop meldt het zelf als er iets mis is */ }

  const params = new URLSearchParams(location.search);
  const casus = params.get('case');
  const eerste = (casus && isLeeg(casus)) || (casus && testaankopen.some((t) => t.naam === casus)) ? casus
    : (testaankopen.some((t) => t.naam === 'bag-purmerend-seal3') ? 'bag-purmerend-seal3' : testaankopen[0].naam);
  const l = params.get('lijst');
  if (LIJSTEN.some((x) => x.id === l)) lijst = l;
  await kies(eerste);
  if (!uitkomst) return;

  const stap = parseInt(params.get('stap') || '', 10);
  if (stap > 0) {
    const vragen = alleVragen();
    if (vragen[stap - 1]) { openStap = vragen[stap - 1].sleutel; bouwStappen(); }
  }
  const b = parseInt(params.get('blad') || '', 10);
  if (b > 0) { blad = b; bouwLijst(uitkomst); }
  const eis = params.get('eis');
  if (eis) naarEis(eis);
  document.body.dataset.klaar = 'ja';
}

document.addEventListener('DOMContentLoaded', start);
