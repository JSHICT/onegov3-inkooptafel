/* Inkooptafel — wat het scherm en de twee stijlvarianten delen.
 *
 * Hier staat niets dat iets beslist. Alleen: welke toetsvragen het scherm toont, hoe je met de
 * server praat, en een paar kleine hulpjes. Uit app.js gehaald, zodat index.html,
 * variant-a.html en variant-b.html precies dezelfde vragen stellen en dezelfde API gebruiken.
 *
 * Gewoon script, geen module: de namen hieronder zijn daarna in app.js en variant.js te
 * gebruiken. Laad dit bestand dus vóór die twee.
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

// De antwoorden op een vraag uit de vragenboom (regels/vlaggen.yaml). In de scope:
// true, false of null.
const JA_NEE_WEET_NIET = [
  { waarde: true, sleutel: 'ja', label: 'Ja' },
  { waarde: false, sleutel: 'nee', label: 'Nee' },
  { waarde: null, sleutel: 'weet-ik-niet', label: 'Weet ik niet' }
];

/* ---------- kleine hulpjes ---------- */

function naamVan(data, terugval) {
  const a = data && data.aanschaf;
  if (a && a.kort) return a.kort;
  return terugval;
}

function getal(x) {
  return x === null || x === undefined ? 'onbekend' : x;
}

/* ---------- praten met de server ---------- */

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

/* ---------- vergelijken en exporteren: alleen tellen en benoemen ---------- */

// Waar een eis staat als hij blijft staan. Alles behalve weggelaten.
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

function tellerRegel(t) {
  return `${t.eisen} in het bestek · ${t.actielijst} zelf regelen · ${t.controleren} te controleren · ${t.weggelaten} weggelaten`;
}

function bestandsnaamVan(data) {
  const kort = naamVan(data, 'uitkomst').toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const niveau = data.niveau ? data.niveau.seal.toLowerCase() : 'niveau';
  return `eisen-${kort}-${niveau}.md`;
}

/* ---------- kruisverwijzing bij een eis ---------- */

// Het blok 'Sluit aan op …' onder de bronregel van een eis: per koppeling de plek in GIBIT
// 2025 of de VNG-handreiking, het citaat en de link, en de SOV-doelen. De woorden komen uit
// export.js (Export.kruisverwijzingVan), zodat scherm en document hetzelfde zeggen.
// Geen kruisverwijzing: null. Dan toont het scherm niets.
function bouwKruisverwijzing(item) {
  const kv = window.Export && window.Export.kruisverwijzingVan(item);
  if (!kv) return null;
  const maak = (tag, klas, tekst) => {
    const n = document.createElement(tag);
    if (klas) n.className = klas;
    if (tekst) n.textContent = tekst;
    return n;
  };
  const blok = maak('div', 'kruisverwijzing');
  kv.koppelingen.forEach((k) => {
    const koppeling = maak('div', 'koppeling');
    const kop = maak('p', 'koppeling-kop');
    kop.append(maak('strong', null, 'Sluit aan op: '),
      document.createTextNode(k.tekst.replace(/^Sluit aan op: /, '')));
    koppeling.append(kop);
    const citaat = maak('blockquote', 'koppeling-citaat', k.citaat);
    if (k.url) citaat.cite = k.url;
    koppeling.append(citaat);
    if (k.url) {
      const link = maak('a', 'koppeling-link', 'Bekijk de bron');
      link.href = k.url;
      link.target = '_blank';
      link.rel = 'noopener';
      link.append(maak('span', 'sr-only', ': ' + k.document + ' (opent in een nieuw venster)'));
      const p = maak('p', 'koppeling-bron');
      p.append(link);
      koppeling.append(p);
    }
    blok.append(koppeling);
  });
  if (kv.sov) blok.append(maak('p', 'koppeling-sov', kv.sov));
  return blok;
}
