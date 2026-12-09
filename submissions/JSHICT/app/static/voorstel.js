/* Inkooptafel — het model stelt antwoorden voor.
 *
 * De inkoper beschrijft in eigen woorden wat hij koopt. Als hij dat wil, leest een taalmodel
 * die omschrijving en stelt het antwoorden voor op de vragen. Het model beslist niets:
 *
 *   - er gaat pas iets naar buiten na een bevestiging, waarin staat wat er verstuurd wordt;
 *   - een voorstel telt niet mee in de uitkomst tot de inkoper het heeft overgenomen;
 *   - bij elk voorstel staan de reden en het stukje uit de omschrijving waar het op steunt;
 *   - na het overnemen blijft zichtbaar dat het antwoord uit een voorstel komt.
 *
 * De server doet het werk (POST /api/voorstel); dit bestand toont alleen. Gewoon script, geen
 * module. Laad het vóór variant-c.js: de functies hier gebruiken de toestand van dat bestand
 * (invoer, uitkomst, openStap) en zijn hulpjes (el, knop, icoon) pas als ze worden aangeroepen.
 */

'use strict';

let voorstellen = new Map();   // sleutel van de vraag -> { waarde, reden, citaat }
let voorstelBron = null;       // { model, aanbieder, impact, aantal } van de laatste ronde
let overgenomen = new Set();   // sleutels van vragen waarvan het antwoord uit een voorstel komt
let voorstelFase = null;       // null, 'bevestig' of 'bezig'
let voorstelMelding = '';      // rustige melding: fout, of 'geen voorstellen'
let voorstelVerstuurd = '';    // de zin van de server over wat er naar buiten gaat
let voorstelVragen = null;     // de vragen waarvoor de server voorstellen kan doen (GET /api/voorstel)
let voorstelNep = false;
// Het model antwoordde, maar stelde niets voor: { duurMs, weggegooid }. Dan komt er een uitleg
// met een tip in plaats van een kale melding.
let voorstelLeeg = null;
// Per vraag het id en de waarde van het voorstel dat het model deed. Blijft staan nadat het
// voorstel is overgenomen of weggegooid, zodat een latere eigen keuze nog gemeld kan worden.
let voorstelIds = new Map();       // de server draait met het nepmodel: er gaat dan niets naar buiten

const VOORSTEL_WAARSCHUWING = 'Zet geen namen, persoonsgegevens of vertrouwelijke informatie in de omschrijving.';
// Alleen als de server (nog) niet zegt wat er verstuurd wordt.
const VOORSTEL_VERSTUURD_TERUGVAL = 'Naar GreenPT gaat: uw omschrijving en de vragen van dit scherm met hun mogelijke antwoorden.';
const VOORSTEL_FOUT = {
  geen_sleutel: 'Het model is op deze computer niet ingesteld. U kunt de vragen gewoon zelf beantwoorden.',
  niet_bereikbaar: 'Het model is nu niet bereikbaar. U kunt de vragen gewoon zelf beantwoorden.',
  afgekeurd: 'Het antwoord van het model kwam niet door de controle en is weggegooid. U kunt de vragen gewoon zelf beantwoorden.'
};
const OVERGENOMEN_LABEL = 'voorgesteld door het model, overgenomen door u';

/* ---------- kleine hulpjes ---------- */

// Een voorstel noemt een toetsvraag (zoals V5) of een vlag uit de vragenboom (zoals cloud).
function sleutelVanVoorstel(id) {
  // De server zegt per vraag of het een toetsvraag of een vlag is; anders kijken we zelf.
  const bekend = (voorstelVragen || []).find((v) => v.id === id);
  const toets = bekend ? bekend.soort === 'toets' : VRAGEN_TOETS.some((v) => v.id === id);
  return (toets ? 'toets-' : 'scope-') + id;
}

// De keuze die bij de voorgestelde waarde hoort. Geen keuze met die waarde: geen voorstel.
function optieVanVoorstel(v, waarde) {
  const tekst = String(waarde).toLowerCase().replace(/\s+/g, '-');
  return v.opties.find((o) => o.waarde === waarde || o.sleutel === tekst ||
    (o.sleutel === 'weet-ik-niet' && (waarde === null || tekst === 'onbekend'))) || null;
}

// 'deepseek-v4.1-flash-1017' -> 'DeepSeek V4.1'. Een naam die we niet kennen, blijft zoals hij is.
function modelNaam(model) {
  const m = /^deepseek-v([\d.]+)/i.exec(model || '');
  return m ? 'DeepSeek V' + m[1] : (model || 'het model');
}

function voorstelDoor() {
  const b = voorstelBron || {};
  // Het nepmodel van de server is geen taalmodel en gaat niet naar GreenPT: dat staat er dan ook.
  if (b.nepmodel) return 'Voorgesteld door het nepmodel';
  return 'Voorgesteld door ' + modelNaam(b.model) + (b.aanbieder ? ' (' + b.aanbieder + ')' : '');
}

// De voorstellen die bij een vraag horen die nu op het scherm staat.
function zichtbareVoorstellen() {
  return alleVragen().filter((v) => voorstellen.has(v.sleutel));
}

function wisVoorstellen() {
  voorstelLeeg = null;
  voorstellen = new Map();
  voorstelIds = new Map();
  voorstelBron = null;
  overgenomen = new Set();
  voorstelFase = null;
  voorstelMelding = '';
  verbergImpact();
}

/* ---------- vragen om voorstellen ---------- */

// De zin van de server eindigt met een eigen waarschuwing over namen. Het scherm toont de
// waarschuwing apart en vet; twee keer achter elkaar is te veel.
function zonderWaarschuwing(zin) {
  return String(zin || '').split(/(?<=\.)\s+/).filter((z) => !/geen namen/i.test(z)).join(' ');
}

// De tweede ingang, in het paarse blok onderaan: opent 'Wat ga je aanschaffen?' met de
// tekst van de aankoop en gaat door naar dezelfde bevestiging. Er is dan nog niets verstuurd.
async function openVoorstel() {
  if (!invoer || voorstelFase === 'bezig') return;
  openStap = 'aanschaf';
  bouwStappen();
  await startVoorstel();
  const blok = document.querySelector('.stap.open');
  if (blok) blok.scrollIntoView({ block: 'nearest' });
}

// Stap 1: de knop. Er gaat nog niets naar buiten: eerst laten zien wat er verstuurd wordt.
async function startVoorstel() {
  bewaarOmschrijving();
  const tekst = (invoer.aanschaf && invoer.aanschaf.omschrijving) || '';
  if (!tekst) {
    voorstelLeeg = null;
    voorstelMelding = 'Vul eerst in wat u aanschaft. Het model leest alleen die omschrijving.';
    bouwStappen();
    const veld = $('#veld-aanschaf');
    if (veld) veld.focus();
    return;
  }
  voorstelMelding = '';
  if (!voorstelVerstuurd) {
    try {
      const info = await api('/api/voorstel');
      voorstelVerstuurd = zonderWaarschuwing(info.verstuurd) || VOORSTEL_VERSTUURD_TERUGVAL;
      voorstelNep = !!info.nepmodel;
      voorstelVragen = Array.isArray(info.vragen) ? info.vragen : null;
    } catch (fout) {
      voorstelVerstuurd = VOORSTEL_VERSTUURD_TERUGVAL;
    }
  }
  voorstelFase = 'bevestig';
  bouwStappen();
  const ja = $('#knop-voorstel-versturen');
  if (ja) ja.focus();
}

function annuleerVoorstel() {
  voorstelFase = null;
  bouwStappen();
  const b = $('#knop-voorstel');
  if (b) b.focus();
}

// Stap 2: na de bevestiging. Nu pas gaat de omschrijving naar de server.
async function verstuurVoorstel() {
  bewaarOmschrijving();
  const tekst = (invoer.aanschaf && invoer.aanschaf.omschrijving) || '';
  const voor = invoer;
  const alBeantwoord = Object.assign({}, invoer.antwoorden, invoer.scope);
  voorstelFase = 'bezig';
  voorstelMelding = '';
  voorstelLeeg = null;
  bouwStappen();
  const status = $('#voorstel-status');
  if (status) status.focus();
  let u;
  try {
    u = await api('/api/voorstel', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ omschrijving: tekst, al_beantwoord: alBeantwoord })
    });
  } catch (fout) {
    u = { status: 'niet_bereikbaar', melding: null };
  }
  if (voor !== invoer) return;          // intussen een andere aankoop gekozen
  voorstelFase = null;
  if (u.status !== 'ok') {
    voorstelMelding = u.melding || VOORSTEL_FOUT[u.status] || VOORSTEL_FOUT.niet_bereikbaar;
    bouwStappen();
    const b = $('#knop-voorstel');
    if (b) b.focus();
    return;
  }
  // Alleen voorstellen met een vraag en een waarde die het scherm kent. De rest telt niet.
  const nieuw = new Map();
  (u.voorstellen || []).forEach((p) => {
    if (!p || !p.vraag) return;
    nieuw.set(sleutelVanVoorstel(p.vraag), { id: p.id, waarde: p.waarde, reden: p.reden || '', citaat: p.citaat || '' });
  });
  voorstellen = nieuw;
  voorstelIds = new Map([...nieuw].map(([sleutel, p]) => [sleutel, { id: p.id, waarde: String(p.waarde).toLowerCase() }]));
  // Voorstellen voor een vraag die niet op het scherm staat: niet stil weglaten, maar tellen.
  const opScherm = new Set(alleVragen().map((v) => v.sleutel));
  const buitenScherm = [...nieuw.keys()].filter((k) => !opScherm.has(k)).length;
  voorstelBron = { model: u.model, aanbieder: u.aanbieder, impact: u.impact || null, aantal: nieuw.size,
    nepmodel: !!u.nepmodel, afgekeurd: (u.weggegooid || []).length, buitenScherm };
  // Een voorstel dat zegt wat er al staat, of een waarde die de vraag niet kent, hoeft niet.
  alleVragen().forEach((v) => {
    const p = voorstellen.get(v.sleutel);
    if (!p) return;
    const optie = optieVanVoorstel(v, p.waarde);
    if (!optie || (v.beantwoord && v.gekozen === optie.sleutel)) voorstellen.delete(v.sleutel);
  });
  const n = zichtbareVoorstellen().length;
  voorstelMelding = n ? '' : u.melding || (voorstellen.size
    ? 'Het model deed alleen voorstellen bij vragen die dit scherm nu niet stelt. Er is niets overgenomen.'
    : 'Het model vond in uw omschrijving geen antwoorden op de vragen. Liever niets dan gokken.');
  // Niets voorgesteld: geen kale melding, maar zeggen dat het model wel gelezen heeft, met een tip.
  if (!n && !voorstellen.size) {
    const duur = (u.impact && u.impact.duur_ms) || u.duur_ms;
    voorstelLeeg = { duurMs: typeof duur === 'number' ? duur : null, weggegooid: (u.weggegooid || []).length };
    voorstelMelding = '';
    openStap = 'aanschaf';
  }
  if (n) openStap = null;               // alle vragen dicht: dan staan de voorstellen in beeld
  bouwStappen();
  if (voorstelLeeg) {
    const leeg = $('#voorstel-leeg');
    if (leeg) { leeg.scrollIntoView({ block: 'nearest' }); leeg.focus({ preventScroll: true }); }
    return;
  }
  const balk = $('#voorstel-balk');
  // Het eerste voorstel in beeld: het kan onder een rij beantwoorde vragen staan.
  const eerste = document.querySelector('#stappen .voorstel');
  if (eerste) eerste.parentElement.scrollIntoView({ block: 'nearest' });
  if (n && balk) balk.focus({ preventScroll: true }); else { const b = $('#knop-voorstel'); if (b) b.focus(); }
}

/* ---------- overnemen ---------- */

// Wat de inkoper met een voorstel deed, gaat naar de lokale logboek-database van de server
// (POST /api/voorstel/keuze). Dat is alleen een logboek: lukt het niet, dan werkt het scherm
// gewoon door en staat de fout in de console.
function meldKeuze(sleutel, actie, eindWaarde) {
  const bekend = voorstelIds.get(sleutel);
  if (!bekend || bekend.id === undefined || bekend.id === null) return;
  const body = { voorstel_id: bekend.id, actie };
  if (eindWaarde !== undefined) body.eind_waarde = eindWaarde;
  fetch('/api/voorstel/keuze', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
    .then((r) => (r.ok ? null : r.text().then((t) => { throw new Error(r.status + ' ' + t.slice(0, 200)); })))
    .catch((fout) => console.warn('De keuze bij voorstel ' + bekend.id + ' is niet vastgelegd:', fout.message || fout));
}

function zetAntwoord(v, optie) {
  if (v.soort === 'toets') invoer.antwoorden = Object.assign({}, invoer.antwoorden, { [v.id]: optie.sleutel });
  else invoer.scope = Object.assign({}, invoer.scope, { [v.vlag]: optie.waarde });
  voorstellen.delete(v.sleutel);
  overgenomen.add(v.sleutel);
}

// Eén voorstel overnemen: vanaf nu is het een gewoon antwoord en rekent de motor ermee.
async function voorstelOvernemen(sleutel) {
  const v = alleVragen().find((x) => x.sleutel === sleutel);
  const p = v && voorstellen.get(sleutel);
  const optie = p && optieVanVoorstel(v, p.waarde);
  if (!optie) return;
  zetAntwoord(v, optie);
  meldKeuze(sleutel, 'overgenomen');
  delete cache[gekozen];
  verbergImpact();
  await reken();
  // Daarna hetzelfde als 'Volgende vraag': door naar de eerstvolgende open vraag. Staat daar
  // ook een voorstel, dan krijgt 'Overnemen' de focus.
  naarVolgende(v);
}

async function alleVoorstellenOvernemen() {
  zichtbareVoorstellen().forEach((v) => {
    const optie = optieVanVoorstel(v, voorstellen.get(v.sleutel).waarde);
    if (optie) { zetAntwoord(v, optie); meldKeuze(v.sleutel, 'overgenomen'); }
  });
  openStap = null;
  delete cache[gekozen];
  verbergImpact();
  await reken();
  const kop = $('#vragen-kop');
  if (kop) { kop.tabIndex = -1; kop.focus(); }
}

function voorstellenWeg() {
  [...voorstellen.keys()].forEach((sleutel) => meldKeuze(sleutel, 'genegeerd', null));
  voorstellen = new Map();
  verbergImpact();
  bouwStappen();
  const kop = $('#vragen-kop');
  if (kop) { kop.tabIndex = -1; kop.focus(); }
}

// De inkoper kiest zelf een antwoord: dan is het geen overgenomen voorstel (meer).
function eigenAntwoord(sleutel, optie) {
  // Deed het model bij deze vraag een voorstel, dan melden we wat de inkoper uiteindelijk koos:
  // hetzelfde (overgenomen), iets anders (aangepast, met de eindwaarde) of 'weet ik niet'
  // (genegeerd). Verandert hij later van gedachten, dan gaat er een nieuwe melding; de laatste telt.
  const bekend = voorstelIds.get(sleutel);
  if (bekend && optie) {
    const gekozenWaarde = String(optie.sleutel).toLowerCase();
    if (gekozenWaarde === bekend.waarde) meldKeuze(sleutel, 'overgenomen');
    else if (gekozenWaarde === 'ja' || gekozenWaarde === 'nee') meldKeuze(sleutel, 'aangepast', gekozenWaarde);
    else meldKeuze(sleutel, 'genegeerd', null);
  }
  voorstellen.delete(sleutel);
  overgenomen.delete(sleutel);
}

/* ---------- niets voorgesteld ---------- */

const TIP_OMSCHRIJVING = 'Schrijf erbij: wie beheert het (de leverancier of uzelf), cloud of eigen servers, ' +
  'welke gegevens erin staan, of er AI in zit, en of het gekoppeld is aan landelijke voorzieningen.';

function leegTekst() {
  const ms = voorstelLeeg.duurMs;
  const duur = ms && ms >= 50 ? ' (' + (ms / 1000).toFixed(1).replace('.', ',') + ' s)' : '';
  return 'Het model heeft uw omschrijving gelezen' + duur + ', maar vond geen antwoorden die het met uw tekst ' +
    'kan onderbouwen. Het gokt niet.';
}

// Zet de voorbeeldtekst (voorbeeld.json) in het veld. De inkoper past hem aan en verstuurt opnieuw.
async function voegVoorbeeldtekstIn() {
  let tekst = '';
  try {
    tekst = (await api('voorbeeld.json')).omschrijving || '';
  } catch (fout) {
    tekst = '';
  }
  if (!tekst) {
    voorstelMelding = 'De voorbeeldtekst kon niet geladen worden.';
    bouwStappen();
    return;
  }
  invoer.aanschaf = Object.assign({}, invoer.aanschaf, { omschrijving: tekst });
  if (uitkomst) uitkomst.aanschaf = Object.assign({}, uitkomst.aanschaf, { omschrijving: tekst });
  voorstelLeeg = null;
  voorstelMelding = 'De voorbeeldtekst staat in het veld. Pas hem aan en laat het model opnieuw voorstellen.';
  openStap = 'aanschaf';
  bouwStappen();
  const veld = $('#veld-aanschaf');
  if (veld) { veld.value = tekst; veld.focus(); veld.scrollTop = 0; veld.setSelectionRange(0, 0); }
}

/* ---------- tonen ---------- */

// Onder 'Wat ga je aanschaffen?': de knop, dan de bevestiging, dan de status.
function bouwVoorstelStart() {
  const blok = el('div', 'voorstel-start');
  const label = el('p', 'label-materiaal label-model');
  label.append(icoon('model'), document.createTextNode('Model stelt voor'));
  blok.append(label);

  if (voorstelFase === 'bevestig') {
    blok.append(el('p', 'voorstel-verstuurd', voorstelVerstuurd));
    blok.append(el('p', 'voorstel-waarschuwing', VOORSTEL_WAARSCHUWING));
    if (voorstelNep) blok.append(el('p', 'voorstel-zin', 'Het nepmodel staat aan: nu gaat er niets naar GreenPT.'));
    const knoppen = el('div', 'voorstel-knoppen');
    const ja = knop('utrecht-button knop-model', voorstelNep ? 'Voorstellen maken' : 'Versturen naar GreenPT', verstuurVoorstel);
    ja.id = 'knop-voorstel-versturen';
    knoppen.append(ja, knop('utrecht-button knop-model-rand', 'Niet versturen', annuleerVoorstel));
    blok.append(knoppen);
  } else if (voorstelFase === 'bezig') {
    const status = el('p', 'voorstel-status', 'Bezig: het model leest uw omschrijving…');
    status.id = 'voorstel-status';
    status.tabIndex = -1;
    status.setAttribute('role', 'status');
    blok.append(status);
  } else if (voorstelLeeg) {
    const leeg = el('div', 'voorstel-leeg');
    leeg.id = 'voorstel-leeg';
    leeg.tabIndex = -1;
    leeg.setAttribute('role', 'status');
    leeg.append(el('p', 'voorstel-leeg-kop', leegTekst()));
    if (voorstelLeeg.weggegooid > 0) {
      const w = voorstelLeeg.weggegooid;
      leeg.append(el('p', null, `${w} ${w === 1 ? 'voorstel ging' : 'voorstellen gingen'} niet door de controle (geen letterlijk citaat).`));
    }
    leeg.append(el('p', null, TIP_OMSCHRIJVING));
    blok.append(leeg);
    const knoppen = el('div', 'voorstel-knoppen');
    const vb = knop('utrecht-button knop-model', 'Voorbeeldtekst invoegen', voegVoorbeeldtekstIn);
    vb.id = 'knop-voorbeeldtekst';
    const b = knop('utrecht-button knop-model-rand', 'Opnieuw laten voorstellen', startVoorstel);
    b.id = 'knop-voorstel';
    knoppen.append(vb, b);
    blok.append(knoppen);
  } else {
    blok.append(el('p', 'voorstel-zin',
      'Niet verplicht. Het model leest uw omschrijving en stelt antwoorden voor. U beslist per antwoord.'));
    const b = knop('utrecht-button knop-model-rand', 'Laat het model antwoorden voorstellen', startVoorstel);
    b.id = 'knop-voorstel';
    blok.append(b);
  }
  const meld = el('p', 'voorstel-melding', voorstelFase ? '' : voorstelMelding);
  meld.setAttribute('role', 'status');
  blok.append(meld);
  return blok;
}

// Het voorstel bij één vraag. inOpen: de vraag staat al open, dus 'Aanpassen' hoeft niet.
function bouwVoorstelKaart(v, inOpen) {
  const p = voorstellen.get(v.sleutel);
  const optie = p && optieVanVoorstel(v, p.waarde);
  if (!optie) return null;
  const kaart = el('div', 'voorstel');

  const bron = el('button', 'voorstel-bron');
  bron.type = 'button';
  bron.id = 'bron-' + v.sleutel;
  bron.append(el('span', 'voorstel-merk', 'Voorgesteld'),
    document.createTextNode(' ' + voorstelDoor().replace(/^Voorgesteld /, '')));
  koppelImpact(bron);
  kaart.append(bron);

  const zin = el('p', 'voorstel-waarde');
  zin.append(el('strong', null, optie.label));
  if (p.reden) zin.append(document.createTextNode(' — ' + p.reden));
  kaart.append(zin);
  if (p.citaat) {
    const citaat = el('p', 'voorstel-citaat');
    citaat.append(el('span', 'sr-only', 'Uit uw omschrijving: '), document.createTextNode('“' + p.citaat + '”'));
    kaart.append(citaat);
  }

  const knoppen = el('div', 'voorstel-knoppen');
  const ja = knop('utrecht-button knop-model knop-overnemen', 'Overnemen', () => voorstelOvernemen(v.sleutel));
  ja.id = 'overnemen-' + v.sleutel;
  ja.setAttribute('aria-label', `Overnemen: ${optie.label} bij de vraag ${v.vraag}`);
  knoppen.append(ja);
  if (!inOpen) {
    const pasAan = knop('utrecht-button knop-model-rand', 'Aanpassen', () => openVraag(v.sleutel));
    pasAan.setAttribute('aria-label', `Aanpassen: zelf antwoorden op de vraag ${v.vraag}`);
    knoppen.append(pasAan);
  }
  kaart.append(knoppen);
  return kaart;
}

// De balk boven de vragen: hoeveel voorstellen er staan, en de twee knoppen voor alles tegelijk.
function bouwVoorstelBalk() {
  const balk = $('#voorstel-balk');
  if (!balk) return;
  const n = invoer ? zichtbareVoorstellen().length : 0;
  balk.textContent = '';
  balk.classList.toggle('verborgen', !n);
  if (!n) return;
  const elders = voorstellen.size - n;
  balk.append(el('p', 'voorstel-balk-tekst',
    (n === 1 ? 'Het model stelt 1 antwoord voor. Het telt pas mee na overnemen.'
      : `Het model stelt ${n} antwoorden voor. Ze tellen pas mee na overnemen.`) +
    (elders > 0 ? ` (${elders} ${elders === 1 ? 'voorstel hoort' : 'voorstellen horen'} bij een vraag die nu niet gesteld wordt.)` : '')));
  const knoppen = el('div', 'voorstel-balk-knoppen');
  knoppen.append(
    knop('utrecht-link-button utrecht-link-button--html-button', 'Alle voorstellen overnemen', alleVoorstellenOvernemen),
    knop('utrecht-link-button utrecht-link-button--html-button', 'Voorstellen weggooien', voorstellenWeg));
  balk.append(knoppen);
}

/* ---------- de impact, achter een hover of focus ---------- */

function impactTekst() {
  const b = voorstelBron;
  if (!b) return '';
  const n = b.aantal;
  const kop = n === 1 ? 'Dit voorstel kwam uit één aanroep' : `Deze ${n} voorstellen kwamen uit één aanroep`;
  const impact = window.Export.impactZin(b.impact);
  // Voorstellen die de controle van de server weggooide (onbekende vraag, citaat staat niet in
  // de omschrijving): de inkoper ziet ze niet, maar het aantal staat er eerlijk bij.
  const af = b.afgekeurd
    ? ` ${b.afgekeurd} ${b.afgekeurd === 1 ? 'voorstel' : 'voorstellen'} afgekeurd door de controle.` : '';
  const buiten = b.buitenScherm
    ? ` ${b.buitenScherm} ${b.buitenScherm === 1 ? 'voorstel hoort' : 'voorstellen horen'} bij een vraag die niet op het scherm staat en ${b.buitenScherm === 1 ? 'is' : 'zijn'} niet getoond.` : '';
  return kop + (impact ? ' · ' + impact : '') + '.' + af + buiten + ' Model: ' + (b.model || 'onbekend') + '.';
}

function toonImpact(knopBron) {
  const tip = $('#impact-tip');
  if (!tip) return;
  tip.textContent = impactTekst();
  tip.hidden = false;
  knopBron.setAttribute('aria-describedby', 'impact-tip');
  // Vast op het scherm, bij de knop: zo valt het niet weg achter de rand van de vragenlijst
  // en wordt de pagina er niet hoger van.
  const r = knopBron.getBoundingClientRect();
  const breed = Math.min(360, window.innerWidth - 16);
  tip.style.width = breed + 'px';
  tip.style.left = Math.max(8, Math.min(r.left, window.innerWidth - breed - 8)) + 'px';
  const hoog = tip.offsetHeight;
  const boven = r.top - hoog - 6;
  tip.style.top = (boven >= 8 ? boven : Math.min(r.bottom + 6, window.innerHeight - hoog - 8)) + 'px';
}

function verbergImpact() {
  const tip = document.getElementById('impact-tip');
  if (tip) tip.hidden = true;
  document.querySelectorAll('[aria-describedby="impact-tip"]').forEach((k) => k.removeAttribute('aria-describedby'));
}

function koppelImpact(knopBron) {
  knopBron.addEventListener('mouseenter', () => toonImpact(knopBron));
  knopBron.addEventListener('mouseleave', verbergImpact);
  knopBron.addEventListener('focus', () => toonImpact(knopBron));
  knopBron.addEventListener('blur', verbergImpact);
  // Op een aanraakscherm is er geen hover: een tik opent en sluit.
  knopBron.addEventListener('click', () => {
    if ($('#impact-tip').hidden) toonImpact(knopBron); else verbergImpact();
  });
}

/* ---------- voor het document ---------- */

// Wat de export over de voorstellen moet weten: welke antwoorden zo zijn ontstaan en wat de
// ronde kostte. Niets overgenomen en geen ronde gedaan: null, en dan staat er niets in.
function voorstelVoorExport() {
  if (!voorstelBron && !overgenomen.size) return null;
  const ids = alleVragen().filter((v) => overgenomen.has(v.sleutel)).map((v) => (v.soort === 'toets' ? v.id : v.vlag));
  const b = voorstelBron || {};
  return { overgenomen: ids, aantal: b.aantal || 0, model: b.model || null,
    aanbieder: b.nepmodel ? null : (b.aanbieder || null),
    impact: b.impact || null };
}

// Escape sluit de impact. Bij scrollen in de vragenlijst schuift hij mee met zijn knop, anders
// blijft hij hangen op een plek waar de knop niet meer staat.
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') verbergImpact(); });
document.addEventListener('scroll', () => {
  const k = document.querySelector('[aria-describedby="impact-tip"]');
  if (k) toonImpact(k);
}, true);
