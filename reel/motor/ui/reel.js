// ---------- Kampagne (Paket reel) ----------
// Wird an app.js der Video-Pipeline angehängt und nutzt deren Bausteine (h, kommentierbar, eckdaten, entwurf ...).
const MEHRFACH = { painpoints: ['Painpoint', 'Painpoints'], ideen: ['Idee', 'Ideen'], skripte: ['Skript', 'Skripte'] };
const BEWUSST = { unbewusst: 'ahnt nichts vom Problem', problem: 'kennt das Problem', loesung: 'vergleicht Lösungen', produkt: 'kennt das Produkt' };
const REEL_ZIEL = { reichweite: 'Reichweite', vertrauen: 'Vertrauen', handlung: 'Handlung' };
const BELEG = { belegt: 'steht so in der Repo', verschoben: 'steht in der Datei, aber an anderer Zeile', fehlt: 'Fundstelle nicht gefunden', extern: 'Quelle im Netz', ungeprueft: 'ohne Wortlaut, nicht geprüft' };
const STAERKE = { muster: 'Muster', hinweis: 'Hinweis', gleich: 'Kein Unterschied', offen: 'Noch offen' };
const GRUPPE = { hook_art: 'Art des Einstiegs', format: 'Format', painpoint: 'Painpoint' };
const HOOK_ART = { aussage: 'klare Aussage', moment: 'mitten im Moment', gegenstand: 'ein Gegenstand', widerspruch: 'Widerspruch', vorfuehrung: 'Vorführung', verlust: 'Fehler oder Verlust', offen: 'offene Frage' };
Object.assign(NAMEN, {
  'konzept-schmerz-loesung': 'Schmerz und Lösung', 'konzept-beweis': 'Beweis', 'konzept-gegenstand': 'Ein Gegenstand', 'video-beleg': 'Belege',
  'video-markt': 'Markt', 'video-suche': 'Suche', 'video-verkauf': 'Verkauf', 'video-zahlen': 'Zahlen',
});

const istLink = t => /^https?:\/\/\S+$/.test(String(t).trim());
const quelle = t => istLink(t) ? h('a', { href: t.trim(), target: '_blank', rel: 'noreferrer' }, t.trim().replace(/^https?:\/\/(www\.)?/, '').slice(0, 60)) : h('span', {}, t);
const komma = n => Number(n).toLocaleString('de-DE');
const punkteListe = (werte, namen) => Object.entries(namen).map(([k, n]) => `${n} ${werte[k]}`).join(', ');
const abschnitt = (titel, ...inhalt) => h('section', { class: 'content-section' }, h('h2', {}, titel), ...inhalt);

function painpointTitel(id) {
  const versionen = zustand.projekt.schritte.find(s => s.id === 'painpoints').versionen, letzte = versionen[versionen.length - 1];
  const p = letzte && letzte.inhalt && letzte.inhalt.painpoints.find(x => String(x.id) === String(id));
  return p ? `${id}: ${p.titel}` : `Painpoint ${id}`;
}
function reelAuswahl() {
  const s = zustand.sicht, i = s.version.inhalt;
  const frei = darfKommentieren() && s.schritt.status === 'wartet';
  const gesendet = s.version.feedback && s.version.feedback.auswahl;
  if (frei && !entwurf().auswahl) entwurfSpeichern({ auswahl: i.empfehlung.map(String) });  // Empfehlung ist vorgewählt
  return { frei, ids: (gesendet || (frei ? entwurf().auswahl : i.empfehlung) || []).map(String) };
}
function reelWahl(id, titel, punkte, { frei, ids }) {
  const kasten = h('input', { type: 'checkbox', value: String(id), checked: ids.includes(String(id)), disabled: !frei, onchange: () => {
    const war = (entwurf().auswahl || []).filter(x => x !== String(id));
    entwurfSpeichern({ auswahl: kasten.checked ? [...war, String(id)] : war });
    leisteZeigen();
  } });
  return h('label', { class: 'variant-choice' }, kasten, h('span', {}, `${id}: ${titel}`), punkte !== undefined && h('span', { class: 'reel-punkte' }, `${punkte} von 100`));
}
const reelEmpfehlung = (i, punkte) => h('div', { class: 'recommendation' }, h('strong', {}, `Claude empfiehlt ${i.empfehlung.join(', ')}. `), i.begruendung,
  punkte && h('p', { class: 'small muted' }, 'Die Punkte helfen beim Sortieren. Aufrufe sagen sie nicht voraus.'));

Object.assign(INHALT, {
  produkt(i) {
    return [
      kommentierbar('Produkt', h('section', { class: 'content-section' }, h('p', { class: 'idea-text' }, i.einzeiler), eckdaten([
        ['Produkt', i.produkt], ['So löst es das Problem', i.mechanismus], ['Angebot', i.angebot], ['Aufruf', i.aufruf.text],
        ['Ziel', i.aufruf.ziel], ['Link', i.aufruf.link], ['Ton', i.ton], ['Nur dieses Produkt', i.kennzeichen]])), 'Produkt kommentieren'),
      abschnitt('Für wen', h('div', { class: 'variant-grid' }, i.segmente.map(s => kommentierbar(`Segment ${s.id}`, h('div', { class: 'variant-card' },
        h('h3', {}, `${s.id}: ${s.name}`), h('p', {}, s.situation), h('p', { class: 'small muted' }, `Heute: ${s.heute}`)))))),
      abschnitt('Was das Produkt nachweislich kann', h('div', { class: 'reel-tabelle' }, i.belege.map(b => kommentierbar(`Beleg ${b.id}`, h('div', { class: 'reel-zeile' },
        h('p', {}, h('strong', {}, `${b.id} `), b.aussage), h('p', { class: 'small muted' }, quelle(b.quelle), b.stand && h('span', { class: b.stand === 'belegt' ? 'good' : b.stand === 'fehlt' ? 'bad' : null }, `  ${BELEG[b.stand]}`))))))),
      abschnitt('Was sich zeigen lässt', h('ul', {}, i.zeigbar.map(t => h('li', {}, t)))),
      i.tabu.length > 0 && kommentierbar('Tabu', abschnitt('Was wir nicht behaupten', h('ul', {}, i.tabu.map(t => h('li', {}, t))))),
      i.luecken.length > 0 && kommentierbar('Lücken', abschnitt('Stand nicht in der Repo', h('p', { class: 'small muted' }, 'Weißt du es, schreib es hier dazu.'), h('ul', {}, i.luecken.map(t => h('li', {}, t))))),
    ];
  },
  painpoints(i) {
    const wahl = reelAuswahl();
    return [reelEmpfehlung(i, true), h('div', { class: 'reel-karten' }, i.painpoints.map(p => kommentierbar(`Painpoint ${p.id}`, h('section', { class: 'variant-card' },
      reelWahl(p.id, p.titel, p.punkte, wahl),
      h('p', { class: 'variant-hook' }, p.situation),
      h('div', { class: 'reel-paar' },
        h('div', {}, h('h4', {}, 'Schmerz'), h('p', {}, p.schmerz), h('p', { class: 'muted' }, p.folge)),
        h('div', {}, h('h4', {}, 'Lösung'), h('p', {}, p.loesung), h('p', { class: 'muted' }, `Beleg ${p.beleg}`))),
      p.zitate.length > 0 && h('div', {}, h('h4', {}, 'In ihren Worten'), p.zitate.map(z => h('blockquote', {}, `„${z.text}“ `, h('span', { class: 'small muted' }, quelle(z.quelle))))),
      h('p', { class: 'small muted' }, h('strong', { class: p.belegt ? 'good' : 'bad' }, p.belegt ? 'Belegt. ' : 'Vermutung, noch keine zwei Quellen. '),
        `Segment ${p.segment}, ${BEWUSST[p.bewusstsein]}. Heute: ${p.heute} `, punkteListe(p.werte, { haeufigkeit: 'Häufigkeit', schmerz: 'Schmerz', zahlung: 'Zahlungsnähe', zeigbar: 'Zeigbar' })))))) ];
  },
  ideen(i) {
    const wahl = reelAuswahl();
    const gruppen = [...new Set(i.ideen.map(x => x.painpoint))];
    return [reelEmpfehlung(i, true), ...gruppen.map(g => abschnitt(painpointTitel(g), h('div', { class: 'variant-grid reel-breit' }, i.ideen.filter(x => x.painpoint === g).map(x =>
      kommentierbar(`Idee ${x.id}`, h('section', { class: 'variant-card' },
        reelWahl(x.id, x.titel, x.punkte, wahl),
        h('p', { class: 'variant-hook' }, x.hook),
        h('p', {}, h('strong', {}, 'Erstes Bild: '), x.erstes_bild),
        h('p', {}, x.kern), h('ol', {}, x.ablauf.map(a => h('li', {}, a))),
        h('p', {}, h('strong', {}, 'Auflösung: '), x.aufloesung),
        h('p', {}, h('strong', {}, 'Wer schickt das weiter: '), x.sendegrund),
        h('p', {}, h('strong', {}, 'Als Reihe: '), x.reihe),
        h('p', { class: 'small muted' }, `${lesbar(x.format)}, Ziel ${REEL_ZIEL[x.ziel]}. ${x.warum} `,
          punkteListe(x.werte, { stopp: 'Stopp', bleiben: 'Bleiben', teilen: 'Teilen', produkt: 'Produktnähe', machbar: 'Machbar' }))))))))];
  },
  keywords(i) {
    return [
      h('p', { class: 'muted' }, `Suchvorschläge abgerufen am ${i.abgerufen}. Sie zeigen, was Leute eintippen, nicht wie oft.`),
      h('div', { class: 'reel-karten' }, i.keywords.map(k => kommentierbar(`Keyword ${k.idee}`, h('section', { class: 'variant-card' },
        h('p', { class: 'small muted' }, `Idee ${k.idee}${k.titel ? `: ${k.titel}` : ''}`),
        h('p', { class: 'variant-hook' }, k.haupt),
        eckdaten([['Gesprochen', k.gesprochen], ['Im Bild', k.bildtext], ['Beitragstext beginnt', k.caption_anfang], ['Auch gesucht', k.neben.join(', ')], ['Hashtags', k.hashtags.join(' ')]]),
        h('p', { class: 'small muted' }, 'Gefunden: ', quelle(k.quelle)))))),
    ];
  },
  skripte(i) {
    const wahl = reelAuswahl(), videos = zustand.projekt.videos || {}, v = zustand.sicht.version.v;
    return [reelEmpfehlung(i), h('div', { class: 'reel-karten' }, i.skripte.map(r => {
      const video = videos[`v${v}-${r.id}`], m = r.messwerte, start = {};
      let vorher = 0;
      r.saetze.forEach(s => { start[s.id] = vorher; vorher += s.text.split(/\s+/).length; });
      return kommentierbar(`Skript ${r.id}`, h('section', { class: 'variant-card' },
        reelWahl(r.id, r.titel, undefined, wahl),
        video && h('p', {}, h('a', { href: `#/${video}` }, 'Zum Video')),
        h('p', { class: 'small muted' }, `Idee ${r.idee}, Suchbegriff „${r.keyword}“. ${m.woerter} Wörter in ${sekunden(r.dauer_s)}, ${komma(m.tempo)} pro Sekunde. Produkt im Bild ab ${sekunden(m.produkt_ab_s)}, Ziel ${REEL_ZIEL[r.ziel]}.`),
        h('h4', {}, 'Einstiege zum Testen'),
        r.hooks.map(k => kommentierbar(`Skript ${r.id} Hook ${k.id}`, h('div', { class: 'reel-zeile' },
          h('p', { class: 'reel-hook' }, `${k.id}: ${k.gesprochen}`), h('p', { class: 'small' }, h('strong', {}, 'Text im Bild: '), k.bildtext), h('p', { class: 'small muted' }, `${k.bild} Art: ${HOOK_ART[k.art]}.`)))),
        h('h4', {}, 'Text'),
        h('ol', { class: 'script-lines' }, r.saetze.map(s => kommentierbar(`Skript ${r.id} Satz ${s.id}`, h('li', { class: 'script-line' },
          h('span', { class: 'sentence-number' }, zeitText(r.dauer_s * start[s.id] / vorher)), h('span', { class: 'sentence-function' }, s.funktion),
          h('span', { class: 'sentence-text' }, s.text), h('p', { class: 'small muted' }, s.bild))))),
        kommentierbar(`Skript ${r.id} Beitragstext`, h('div', {}, h('h4', {}, 'Text zum Beitrag'), h('p', { class: 'post-text' }, r.beitragstext))),
        h('p', { class: 'small muted' }, `Beim Hochladen: KI-Label ${r.kennzeichnung.ki ? 'an' : 'aus'}, Werbung ${r.kennzeichnung.werbung ? 'an' : 'aus'}. ${r.kennzeichnung.grund}`),
        r.hinweise_messung.length > 0 && h('div', {}, h('h4', {}, 'Vom Programm gemessen'), h('ul', { class: 'small' }, r.hinweise_messung.map(f => h('li', {}, `${f.ziel}: ${f.problem} ${f.vorschlag}`))))), 'Ganzes Skript kommentieren');
    }))];
  },
  auswertung(i) {
    const vergleiche = i.vergleiche.filter(v => v.gruppen.length > 1);
    const zelle = w => h('td', {}, w === null || w === undefined ? '–' : komma(w));
    return [
      h('div', { class: 'recommendation' }, i.urteil),
      abschnitt('Was die Zahlen hergeben', h('ul', {}, i.befunde.map(b => h('li', {}, h('strong', {}, `${STAERKE[b.staerke]}: `), b.text)))),
      vergleiche.length > 0 && abschnitt('Vergleiche', vergleiche.map(v => h('div', { class: 'reel-zeile' },
        h('p', {}, h('strong', {}, `${GRUPPE[v.feld]}, ${v.plattform}: `), v.gruppen.map(g => `${HOOK_ART[g.gruppe] || lesbar(g.gruppe)} ${komma(g.median)} (${anzahl(g.reels, 'Reel', 'Reels')})`).join(', ')),
        h('p', { class: 'small muted' }, `${STAERKE[v.staerke]}. `, v.fehlen ? `Für ein Urteil fehlen noch ${anzahl(v.fehlen, 'Reel', 'Reels')} je Gruppe.` : `Der Unterschied ist ${komma(v.faktor)}-fach.`))),
        h('p', { class: 'small muted' }, 'Median der Aufrufe, nur unbezahlte Reels, die mindestens sieben Tage alt sind.')),
      abschnitt('Nächste Runde', h('ol', {}, i.naechste_runde.map(t => h('li', {}, t)))),
      abschnitt('Reels', h('div', { class: 'reel-scroll' }, h('table', {},
        h('thead', {}, h('tr', {}, ['Reel', 'Aufrufe', 'Mal Median', 'Gesehen in %', 'Geteilt', 'Gespeichert', 'Neue Follower', 'Klicks'].map(t => h('th', { scope: 'col' }, t)))),
        h('tbody', {}, i.reels.map(r => h('tr', {}, h('th', { scope: 'row' }, r.titel || r.id), zelle(r.aufrufe), zelle(r.vielfaches), zelle(r.raten.gesehen_prozent),
          zelle(r.raten.geteilt_je_1000), zelle(r.raten.gespeichert_je_1000), zelle(r.raten.folgen_je_1000), zelle(r.raten.klicks_je_1000)))))),
        h('p', { class: 'small muted' }, 'Geteilt bis Klicks: je 1.000 Aufrufe.')),
    ];
  },
});

// Bei diesen Schritten hängt die Darstellung am Status (Auswahl frei oder gesperrt) und an angelegten Videos.
const basisInhalt = inhaltZeigen, basisLeiste = leisteZeigen, basisTeam = teamZeigen;
let reelStand = '';
inhaltZeigen = function () {
  const s = zustand.sicht;
  if (s && MEHRFACH[s.schritt.id]) {
    const stand = `${s.slug}/${s.schritt.id}/${s.schritt.status}/${Object.keys(zustand.projekt.videos || {}).length}`;
    if (stand !== reelStand) { reelStand = stand; schluessel.inhalt = null; }
  }
  if (s && s.schritt.id === 'auswertung' && s.schritt.status === 'offen' && zustand.projekt.schritte.find(x => x.id === 'skripte').status === 'freigegeben') {
    return neuWenn('inhalt', `reel-warten/${s.slug}`, () => {
      ziele = new Map(); medium = zeitNotizen = null;
      $('content').replaceChildren(h('p', { class: 'empty-message' }, 'Jetzt entstehen die Videos, sie stehen links in der Liste. Sind die ersten Reels draußen, schreib in Claude Code: /reel zahlen'));
    });
  }
  basisInhalt();
};
leisteZeigen = function () {
  basisLeiste();
  const s = zustand.sicht, knopf = $('knopf-freigabe');
  if (!s || !knopf || !MEHRFACH[s.schritt.id]) return;
  const n = (entwurf().auswahl || []).length;
  knopf.disabled = zustand.sendet || !n;
  knopf.textContent = n ? `${anzahl(n, ...MEHRFACH[s.schritt.id])} freigeben` : 'Erst etwas auswählen';
};
teamZeigen = function () {
  basisTeam();
  const s = zustand.sicht, formular = $('team').querySelector('form');
  if (!s || s.schritt.id !== 'ideen' || !formular || formular.querySelector('[name=skills]')) return;
  formular.prepend(h('h4', {}, 'Methoden'), h('p', { class: 'small muted' }, 'Jede liefert Ideen auf ihre Art.'), h('div', { class: 'options-list' }, zustand.optionen.skills.map(o =>
    h('label', { class: 'option-row' }, h('input', { type: 'checkbox', name: 'skills', value: o.name, checked: s.schritt.skills.includes(o.name) }), h('span', {}, lesbar(o.name), h('small', {}, o.beschreibung))))));
};
