import { COMMANDERS, ABILITIES } from '/shared/data.js';
import { EMPIRES, EMP_IDS, buildingNameOf, unitNameOf, commanderNameOf } from '/shared/imparatorluk.js';
import { ERA, TH, img, ready, preload, drawUnit, drawBuilding, drawWall, strikes, binaKey, birlikKey, portraitURL, rulerURL } from './art.js';
import { esc, icon, num } from './ui.js';
import { ayar, kalite } from './ayar.js';
import { cal, ortam, hazirla } from './ses.js';

let active = null;
export const battleOpen = () => !!active;
const still = matchMedia('(prefers-reduced-motion: reduce)'), rnd = (a, b) => a + Math.random() * (b - a), sec = a => a[Math.random() * a.length | 0], sinir = (v, a, b) => Math.max(a, Math.min(b, v)), yumusak = t => t * t * (3 - 2 * t);

// Önceden boyanmış yumuşak lekeler: duman, toz, ateş ve parıltı için.
const lekeler = {};
function leke(ad) {
  if (lekeler[ad]) return lekeler[ad]; const [r, k] = { duman: ['78,74,70', 0.5], koyu: ['34,31,30', 0.62], toz: ['190,164,124', 0.42], ates: ['255,150,48', 0.95], isik: ['255,236,190', 1], mavi: ['120,220,255', 1], mor: ['206,160,255', 1] }[ad], cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d');
  const top = (x, y, q, a) => { const g = c.createRadialGradient(x, y, 0, x, y, q); g.addColorStop(0, `rgba(${r},${a})`); g.addColorStop(0.5, `rgba(${r},${a * 0.45})`); g.addColorStop(1, `rgba(${r},0)`); c.fillStyle = g; c.fillRect(0, 0, 64, 64); };
  if (['duman', 'koyu', 'toz'].includes(ad)) for (let i = 0; i < 9; i++) { const a = i * 0.7; top(32 + Math.cos(a) * 11, 32 + Math.sin(a) * 11, 19 - i % 3 * 3, k * 0.5); } else top(32, 32, 32, k);
  return lekeler[ad] = cv;
}
const ISIK = ['ates', 'isik', 'mavi', 'mor'], AD_ISIK = age => age < 7 ? 'isik' : age < 9 ? 'mavi' : 'mor';
const barut = (cls, age) => age >= 4 || (cls === 'agir' && age >= 4), makine = (cls, age) => (cls === 'agir' && age >= 3) || (cls === 'hizli' && age >= 6), atici = (cls, age) => cls === 'menzilli' || cls === 'agir' || cls === 'kule' || age >= 4;

export function playBattle(r, onClose) {
  active?.();
  const imp = [r.imp?.[0] ?? EMP_IDS[0], r.imp?.[1] ?? EMP_IDS[1]], mine = r.kind !== 'savunma', won = mine ? r.win : !r.win, age = Math.max(...r.a.map(x => x.age), ...r.d.map(x => x.age), 0);
  const L = r.kind === 'sefer' ? 'Ordun' : esc(r.attacker), D = r.kind === 'sefer' ? `${EMPIRES[imp[1]].kisa} ordusu` : esc(r.defender), old = document.activeElement, E = ERA[age], K = kalite(), sakin = still.matches;
  const ad = (x, i) => x.cls === 'kule' ? buildingNameOf('savunma', x.age, imp[i]) : unitNameOf(x.cls, x.age, imp[i]);
  const taraf = (i, id, isim, renk) => `<div class="taraf t${i}"><img src="${id ? portraitURL(id, imp[i]) : rulerURL(imp[i])}" alt=""><div><h3>${isim}</h3><small class="soluk">${id ? commanderNameOf(id, imp[i]) : EMPIRES[imp[i]].kisa}</small><div class="cubuk"><i style="background:${renk}"></i></div></div></div>`;
  const el = document.createElement('div'); el.className = 'savas'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Savaş');
  el.innerHTML = `<header>${taraf(0, r.commander, L, '#6aa5ee')}<div class="orta"><button class="btn ikincil" data-hiz aria-label="Savaş hızı">1x</button><button class="btn ikincil" data-skip>Atla</button></div>${taraf(1, r.defCommander, D, '#ff8272')}</header><div class="sahne"><canvas></canvas><div class="duyuru" aria-live="polite"></div></div><div class="sonuc" hidden></div>`;
  document.body.append(el); el.querySelector('[data-skip]').focus();
  const cv = el.querySelector('canvas'), c = cv.getContext('2d'), bars = el.querySelectorAll('.cubuk i'), alan = img(`doga/savas${age}`), duy = el.querySelector('.duyuru');
  const duyur = (m, i) => { duy.innerHTML = `<p class="t${i}">${m}</p>`; };

  // ---- Askerler. Dünya: x 0..G (sağa), y 0..1 (arkadan öne); ekrana izdüşüm `yer` ile.
  const dar = innerWidth < 820, G = dar ? 620 : 960, N = r.rounds.length - 1, T = sinir(11 / Math.max(1, N), 1.15, 1.9), men = [], sum = a => a.reduce((x, y) => x + y, 0);
  ['a', 'd'].forEach((side, i) => {
    const S = r[side], tot = sum(S.map(x => x.start)), per = Math.max(1, tot / ((dar ? 24 : 42) * K.asker)), m = [];
    S.forEach((x, si) => { const n = Math.max(1, Math.round(x.start / per)); for (let j = 0; j < n; j++) m.push({ i, d: i ? -1 : 1, side, si, st: x, cls: x.cls, age: x.age, imp: imp[i], j, n, r: Math.random(), olum: null }); });
    const grup = { hizli: 0, piyade: 0, agir: 2, menzilli: 1, kule: 3 }; // önde yakın dövüş, arkada atıcılar
    for (const g of [0, 1, 2, 3]) {
      const q = m.filter(z => grup[z.cls] === g).sort(() => Math.random() - 0.5), rows = Math.max(1, Math.min(g === 2 ? 4 : g === 3 ? 3 : 7, q.length));
      q.forEach((z, k) => { const kol = Math.floor(k / rows), bu = Math.min(rows, q.length - kol * rows); z.y = sinir(((k % rows) + 0.5) / bu + rnd(-0.035, 0.035) + (kol % 2 ? 0.04 : -0.04), 0.02, 0.98); z.ev = (g === 3 ? 0.06 : [0.33, 0.21, 0.1, 0][g] - kol * 0.045) * G + rnd(-8, 8); });
    }
    for (const z of m) { z.ev = Math.max(-20, z.ev); if (i) z.ev = G - z.ev; z.x = z.cls === 'kule' ? z.ev : z.ev - z.d * G * 0.42; z.vur = rnd(0.2, 1.4); z.adim = rnd(0, 2); men.push(z); }
  });
  men.sort((a, b) => a.y - b.y);

  // ---- Parçacık, mermi, iz
  const P = [], M = [], yazilar = []; const iz = document.createElement('canvas'); iz.width = G; iz.height = 400; const izc = iz.getContext('2d'); let kamera = { x: G * 0.5, z: 1 }, sars = 0, zaman = 0, hiz = 1, ended = false, tur = -1, sira = [], son = 0, baslama = null, biten = null, parlama = 0;
  const pr = (ad, x, y, h, o = {}) => { if (P.length > 620 * K.parca) P.shift(); P.push({ ad, x, y, h, vx: 0, vh: 0, t: 0, s: 1, r: 8, b: 6, don: rnd(0, 6), ...o }); }, kac = n => Math.max(1, Math.round(n * K.parca));
  const toz = (x, y, n = 1, g = 1) => { for (let i = 0; i < kac(n); i++) pr(age > 7 ? 'duman' : 'toz', x + rnd(-8, 8), y, rnd(0, 4), { vx: rnd(-14, 14), vh: rnd(3, 13), s: rnd(0.5, 1.1), r: 5 * g, b: 15 * g, a: 0.5 }); };
  const kivilcim = (x, y, h, n = 5, renk = '#ffe2a0') => { for (let i = 0; i < kac(n); i++) pr('kivilcim', x, y, h, { renk, vx: rnd(-90, 90), vh: rnd(10, 110), g: 260, s: rnd(0.18, 0.42) }); };
  const govdeH = m => (m.cls === 'hizli' ? 30 : m.cls === 'agir' ? 24 : 20);
  function patlama(x, y, g = 1, a = age) {
    const mor = a >= 7; if (sesVar()) cal(mor ? 'plazma' : sec(['top0', 'top1']), { kuvvet: 0.35 + 0.3 * g, hiz: rnd(0.9, 1.15), sag: x / G * 2 - 1, ara: 110 }); sars = Math.min(9, sars + 3.2 * g);
    pr(mor ? AD_ISIK(a) : 'isik', x, y, 10, { s: 0.16, r: 34 * g, b: 46 * g, a: 1 }); pr('halka', x, y, 1, { s: 0.45, r: 4, b: 46 * g, renk: mor ? E.accent : '#ffe6bd' });
    for (let i = 0; i < kac(9 * g); i++) pr('ates', x + rnd(-8, 8) * g, y, rnd(2, 12), { vx: rnd(-40, 40) * g, vh: rnd(14, 78) * g, s: rnd(0.25, 0.6), r: 12 * g, b: 24 * g, a: 0.95 });
    for (let i = 0; i < kac(8 * g); i++) pr(sec(['duman', 'koyu']), x + rnd(-12, 12) * g, y, rnd(6, 22), { vx: rnd(-16, 16), vh: rnd(16, 46) * g, s: rnd(1.1, 2.6), r: 10 * g, b: 34 * g, a: 0.7, ge: 0.08 });
    for (let i = 0; i < kac(11 * g); i++) pr('parca', x, y, 4, { vx: rnd(-110, 110) * g, vh: rnd(50, 190) * g, g: 330, s: rnd(0.5, 1.1), renk: shadeOf(), r: rnd(1, 2.8) });
    izc.save(); izc.translate(x, y * 400); izc.scale(1, 1.25); const q = izc.createRadialGradient(0, 0, 0, 0, 0, 19 * g); q.addColorStop(0, 'rgba(22,17,13,.62)'); q.addColorStop(0.55, 'rgba(30,23,17,.36)'); q.addColorStop(1, 'rgba(30,23,17,0)'); izc.fillStyle = q; izc.beginPath(); izc.arc(0, 0, 19 * g, 0, 7); izc.fill(); izc.restore();
  }
  const shadeOf = () => sec([E.cliff[0], E.cliff[1], E.ground[1], '#2c2620']);
  let sesN = 0; const sesVar = () => !ended || biten; // bitişte yalnız son patlamalar
  const sesAt = (ad, m, k = 0.5, ara = 70) => cal(ad, { kuvvet: k * rnd(0.75, 1), hiz: rnd(0.92, 1.1), sag: m.x / G * 2 - 1, ara });

  /** Bir atıcının ateşi: mermi, namlu alevi, duman ve ses. */
  function ates(m, h) {
    const a = m.age, B = m.cls === 'agir' || m.cls === 'kule', H = m.cls === 'kule' ? 62 : m.cls === 'agir' ? (a >= 8 ? 46 : 22) : m.cls === 'hizli' ? 26 : 19, ux = m.x + m.d * (B ? 30 : 15), tas = a < 4, uz = Math.abs(h.x - m.x), hedef = { x: h.x + rnd(-9, 9), y: sinir(h.y + rnd(-0.03, 0.03), 0, 1) };
    M.push({ x0: ux, y0: m.y, h0: H, x1: hedef.x, y1: hedef.y, h1: B && a < 7 ? 2 : govdeH(h) * 0.6, t: 0, s: tas ? sinir(uz / 420, 0.35, 1.1) * (B ? 1.15 : 1) : a < 7 ? (B ? 0.34 : 0.16) : 0.2, yay: tas ? (B ? 105 : 46) * sinir(uz / 420, 0.4, 1) : B && a < 7 ? 22 : 0, tip: tas ? (B ? 'gulle' : a === 0 ? 'tas' : 'ok') : a < 7 ? (B ? 'top' : 'kursun') : 'isin', a, B, d: m.d, yanik: tas && B && a === 3 });
    if (!tas) { const A = a >= 7; pr(A ? AD_ISIK(a) : 'isik', ux, m.y, H, { s: 0.1, r: B ? 26 : 11, b: B ? 32 : 14, a: 1 }); if (!A) for (let i = 0; i < kac(B ? 6 : 2); i++) pr('duman', ux + m.d * i * 4, m.y, H, { vx: m.d * rnd(14, 46), vh: rnd(4, 16), s: rnd(0.7, 1.7), r: B ? 9 : 4, b: B ? 28 : 14, a: 0.55 }); m.tep = B ? 1 : 0.5; if (B) { toz(m.x - m.d * 12, m.y, 3); sars = Math.min(8, sars + 1.1); } }
    if (B) sesAt(tas ? 'kapi' : a < 7 ? sec(['top0', 'top1']) : 'plazma', m, 0.5, 160); else sesAt(tas ? sec(['ok0', 'ok1']) : a < 6 ? sec(['tufek0', 'tufek1']) : a < 7 ? 'makineli' : sec(['lazer0', 'lazer1']), m, a === 6 ? 0.35 : 0.5, a === 6 ? 240 : 75);
  }
  function dus(m, guclu) {
    m.olum = zaman; m.yon = -m.d * (Math.random() < 0.8 ? 1 : -1); if (makine(m.cls, m.age)) { patlama(m.x, m.y, 0.9, m.age); m.enkaz = true; } else { toz(m.x, m.y, 2); if (guclu) patlama(m.x, m.y, 0.6); if (sesN++ % 3 === 0) sesAt('vurus', m, 0.45, 120); }
  }
  /** Tur başında o turda düşecekleri ve ne zaman düşeceklerini belirler. */
  function turKur(k) {
    const R = r.rounds[k], O = r.rounds[k - 1]; sira = []; for (const side of ['a', 'd']) { let kay = 0; r[side].forEach((x, si) => { kay += O[side][si] - R[side][si]; const canli = men.filter(m => m.side === side && m.si === si && m.olum === null && !sira.some(z => z.m === m)), kalan = Math.ceil(R[side][si] / x.start * canliN(side, si) - 1e-9); canli.sort(() => Math.random() - 0.5).slice(0, Math.max(0, canli.length - kalan)).forEach(m => sira.push({ m, t: zaman + rnd(0.2, 0.92) * T })); }); if (kay > 0) yazilar.push({ x: side === 'a' ? G * 0.3 : G * 0.7, y: 0.1, t: 0, m: `−${num(kay)}`, renk: side === 'a' ? '#a9ccff' : '#ffb3a8' }); }
    const ab = (id, kosul) => { const q = id && COMMANDERS.find(z => z.id === id).ability; return q && kosul(q) ? ABILITIES[q] : null; }, alt = (S, k2) => sum(S[k2]) < sum(r.rounds[0][k2]) / 2;
    [[r.commander, 'a', 0], [r.defCommander, 'd', 1]].forEach(([id, side, i]) => { const q = ab(id, z => (k === 1 && ['baskin', 'kalkan', 'kusatma'].includes(z)) || (z === 'ofke' && alt(O, side) && !(k > 1 && alt(r.rounds[k - 2], side)))); if (q) { duyur(`<b>${commanderNameOf(id, imp[i])}: ${q[0]}</b><br>${q[1]}`, i); if (q === ABILITIES.ofke) cal('nara', { kuvvet: 0.6 }); } });
  }
  const canliN = (side, si) => men.find(m => m.side === side && m.si === si).n;

  // ---- İzdüşüm
  let W = 0, H = 0, S = 1, hz = 0; const yer = (x, y) => [x * S, hz + 26 * S * 0.6 + y * (H - hz - 46 * S * 0.6)], olc = y => (0.82 + y * 0.36) * S;
  const gecis = 3.1, hucum = gecis + 1.35; // intro bitişi, çarpışma başlangıcı
  function ilerle(dt) {
    zaman += dt; sars *= Math.exp(-dt * 6); parlama = Math.max(0, parlama - dt * 2);
    const el2 = zaman - hucum, k = ended ? N : sinir(Math.floor(el2 / T) + 1, 0, N); if (!ended && k !== tur && k > 0) for (let q = Math.max(1, tur + 1); q <= k; q++) turKur(q); if (k !== tur) tur = k;
    for (let i = sira.length; i--;) if (sira[i].t <= zaman) { const { m } = sira[i]; sira.splice(i, 1); if (m.olum === null) dus(m, !ended && men.some(z => z.i !== m.i && z.cls === 'agir' && z.age >= 4 && z.olum === null) && Math.random() < 0.3); }
    const can = [men.filter(m => !m.i && m.olum === null), men.filter(m => m.i && m.olum === null)], R = r.rounds[k], o0 = sum(R.a) / Math.max(1, sum(r.rounds[0].a)), o1 = sum(R.d) / Math.max(1, sum(r.rounds[0].d)), cephe = G * sinir(0.5 + (o0 - o1) * 0.13, 0.36, 0.62);
    // Yakın dövüşte aynı şeritteki askerler sıraya girer.
    const serit = [{}, {}], yakin = m => !atici(m.cls, m.age) || (m.cls !== 'menzilli' && m.cls !== 'agir' && m.cls !== 'kule' && (m.cls === 'hizli' || (m.r < 0.55)));
    for (const i of [0, 1]) for (const m of [...can[i]].filter(yakin).sort((a, b) => (b.x - a.x) * b.d)) { const q = Math.floor(m.y * (dar ? 7 : 9)); m.sir = serit[i][q] = (serit[i][q] ?? -1) + 1; }
    for (const m of men) {
      if (m.olum !== null) { const q = zaman - m.olum; if (!m.enkaz && q < 0.35) m.x += m.yon * 34 * dt; if (m.enkaz && Math.random() < dt * 5 * K.parca) pr(Math.random() < 0.6 ? 'koyu' : 'ates', m.x + rnd(-10, 10), m.y, rnd(8, 22), { vx: rnd(4, 14), vh: rnd(16, 34), s: rnd(0.7, 2), r: 7, b: 24, a: 0.6 }); if (!m.enkaz && q > 7) m.sil = true; continue; }
      m.tep = Math.max(0, (m.tep ?? 0) - dt * 5); let hedef = m.ev, v = m.cls === 'hizli' ? 190 : m.cls === 'agir' ? 90 : 125; const kazandi = ended && biten === (m.i ? 'd' : 'a');
      if (m.cls === 'kule') hedef = m.x; else if (ended && biten) { hedef = kazandi ? m.x : m.d > 0 ? -160 : G + 160; v = kazandi ? v : v * 1.15; } else if (zaman < gecis) v = G * 0.42 / (gecis - 0.35); else if (yakin(m)) hedef = cephe - m.d * (13 + (m.sir ?? 0) * 25 + m.r * 7); else if (m.cls !== 'agir') hedef = m.ev + m.d * G * 0.03;
      const dx = hedef - m.x, hareket = Math.abs(dx) > 3; if (hareket) m.x += Math.sign(dx) * Math.min(Math.abs(dx), v * dt); m.yuru = hareket; m.adim += dt * v / 21; m.donuk = ended && biten && !kazandi && hareket;
      if (hareket && Math.random() < dt * (m.cls === 'hizli' ? 6 : 1.8) * K.parca && m.age < 8) toz(m.x - m.d * 8, m.y, 1, m.cls === 'hizli' ? 1.2 : 0.8);
      m.darbe = Math.max(0, (m.darbe ?? 0) - dt); if (ended || zaman < gecis - 0.1) continue; const foes = can[1 - m.i]; if (!foes.length) continue; m.vur -= dt;
      const yd = yakin(m), on = yd && (m.sir ?? 9) < 2 && !hareket && zaman > hucum - 0.3; if (m.vur > 0) continue;
      if (on) { m.vur = rnd(0.55, 1.15); m.darbe = 0.3; const X = m.x + m.d * 15; kivilcim(X, m.y, rnd(14, 24), m.age < 7 ? 4 : 7, m.age < 7 ? '#ffe2a0' : E.accent); if (m.age < 5 || m.age > 8) sesAt(m.age === 0 ? 'vurus' : sec(['kilic0', 'kilic1', 'kilic2']), m, 0.42, 85); else sesAt('vurus', m, 0.4, 110); if (Math.random() < 0.3) toz(m.x, m.y, 1); }
      else if (atici(m.cls, m.age) && !(yd && hareket && m.cls !== 'hizli')) { m.vur = m.cls === 'agir' || m.cls === 'kule' ? rnd(1.5, 2.5) : rnd(0.9, 1.7); m.darbe = 0.3; ates(m, sec(foes)); } else m.vur = 0.15;
    }
    for (let i = M.length; i--;) { const m = M[i]; m.t += dt / m.s; if (m.tip === 'top' || m.yanik) { const [x, y, h] = mermi(m, Math.min(1, m.t)); if (Math.random() < dt * 40 * K.parca) pr(m.yanik ? 'ates' : 'duman', x, y, h, { s: 0.45, r: 4, b: 11, a: 0.5 }); } if (m.t < 1) continue; M.splice(i, 1); if (m.B) { if (m.a < 3) { toz(m.x1, m.y1, 6, 1.4); sars = Math.min(8, sars + 2); sesAt('vurus', { x: m.x1 }, 0.7, 120); } else patlama(m.x1, m.y1, m.a < 7 ? 1.05 : 0.9, m.a); } else if (m.tip === 'isin') kivilcim(m.x1, m.y1, m.h1, 6, E.accent); else if (m.tip === 'kursun') { if (Math.random() < 0.4) toz(m.x1, m.y1, 1, 0.8); } else if (m.tip === 'ok' && Math.random() < 0.5) { izc.strokeStyle = '#4a3626'; izc.lineWidth = 1; izc.beginPath(); izc.moveTo(m.x1, m.y1 * 400); izc.lineTo(m.x1 - m.d * 5, m.y1 * 400 - 16); izc.stroke(); } }
    for (let i = P.length; i--;) { const p = P[i]; p.t += dt; if (p.t > p.s) { P.splice(i, 1); continue; } p.x += p.vx * dt; p.h += p.vh * dt; if (p.g) p.vh -= p.g * dt; else { p.vx *= 1 - dt * 1.5; p.vh *= 1 - dt * 0.8; } if (p.h < 0) { p.h = 0; p.vh *= -0.3; p.vx *= 0.5; } }
    for (let i = yazilar.length; i--;) if ((yazilar[i].t += dt) > 1.5) yazilar.splice(i, 1);
    // Kamera: önce savunan, sonra saldıran, ardından cepheye yavaşça yaklaşır.
    let kx = G / 2, kz = 1; if (!sakin) { const e = zaman; if (e < 1.5) { kx = G * 0.74; kz = 1.38; } else if (e < gecis) { kx = G * 0.27; kz = 1.38; } else if (!ended) { const u = sinir((e - hucum) / (N * T), 0, 1); kx = cephe + Math.sin(e * 0.5) * G * 0.05; kz = e < hucum ? 1.1 : 1.16 + 0.16 * yumusak(u); } else { kx = biten === 'a' ? G * 0.42 : G * 0.58; kz = 1.22; } }
    const q = 1 - Math.exp(-dt * 2.6); kamera.x += (kx - kamera.x) * q; kamera.z += (kz - kamera.z) * q;
    if (!ended) { bars[0].style.width = 100 * o0 + '%'; bars[1].style.width = 100 * o1 + '%'; }
  }
  const mermi = (m, t) => [m.x0 + (m.x1 - m.x0) * t, m.y0 + (m.y1 - m.y0) * t, m.h0 + (m.h1 - m.h0) * t + Math.sin(t * Math.PI) * m.yay];

  // ---- Çizim
  function sancak(x, y, i, t) { const [X, Y] = yer(x, y), s = olc(y) * 1.1, R = EMPIRES[imp[i]], d = i ? -1 : 1; c.save(); c.translate(X, Y); c.scale(s, s); c.fillStyle = '#3a2a1c'; c.fillRect(-1, -74, 2, 74); c.fillStyle = '#d9b455'; c.beginPath(); c.arc(0, -75, 2.6, 0, 7); c.fill(); for (let n = 0; n < 14; n++) { const u = n / 14, w = a => Math.sin(t * 5 + a * 7 + x) * 3.2 * a; c.fillStyle = n % 5 === 4 ? R.ikinci : R.renk; c.beginPath(); c.moveTo(d * u * 34, -72 + w(u)); c.lineTo(d * (u + 0.085) * 34, -72 + w(u + 0.085)); c.lineTo(d * (u + 0.085) * 34, -50 + w(u + 0.085)); c.lineTo(d * u * 34, -50 + w(u)); c.fill(); c.fillStyle = `rgba(0,0,0,${0.12 + 0.12 * Math.sin(t * 5 + u * 7 + x)})`; c.fill(); } c.restore(); }
  function asker(m, t) {
    if (m.sil) return; const s = olc(m.y); let [X, Y] = yer(m.x, m.y); const q = m.olum === null ? 0 : sinir((zaman - m.olum) / 0.45, 0, 1);
    if (m.cls === 'kule') { c.save(); if (q && m.enkaz) c.globalAlpha = 0.92; c.translate(X, Y); if (q) { c.rotate(0.1 * q); c.scale(1, 1 - 0.3 * q); } drawBuilding(c, 'savunma', m.age * 3 + 3, 0, -TH * s, s * 1.25, m.imp); c.restore(); return; }
    c.save(); c.globalAlpha = 0.26 * (1 - q * 0.6); c.fillStyle = '#000'; c.beginPath(); c.ellipse(X, Y, (m.cls === 'agir' ? 30 : m.cls === 'hizli' ? 22 : 11) * s, (m.cls === 'agir' ? 9 : 5) * s, 0, 0, 7); c.fill(); c.globalAlpha = 1;
    if (!q) { c.strokeStyle = m.i ? '#ff8272' : '#6aa5ee'; c.globalAlpha = 0.5; c.lineWidth = 1.6 * s; c.beginPath(); c.ellipse(X, Y, (m.cls === 'agir' ? 32 : m.cls === 'hizli' ? 22 : 10) * s, (m.cls === 'agir' ? 11 : m.cls === 'hizli' ? 7 : 4) * s, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    let kare = 0, kay = 0, hop = 0; if (m.olum === null) { if (m.yuru) { kare = 1 + (Math.floor(m.adim) & 1); hop = m.cls === 'hizli' ? Math.abs(Math.sin(m.adim * 1.57)) * 4 : Math.abs(Math.sin(m.adim * 1.57)) * 1.4; } if (m.darbe > 0) { const v = Math.sin((1 - m.darbe / 0.3) * Math.PI); kare = 3; if (!atici(m.cls, m.age) || strikes(m.cls, m.age, m.imp)) kay = v * 9; } if (ended && biten === (m.i ? 'd' : 'a') && !m.yuru) { hop = Math.abs(Math.sin(t * 5 + m.r * 6)) * 7; kare = Math.sin(t * 5 + m.r * 6) > 0.4 ? 3 : 0; } }
    X += m.d * (kay - m.tep * (m.cls === 'agir' ? 7 : 2)) * s; c.translate(X, Y - hop * s);
    if (q && !m.enkaz) { c.globalAlpha = (zaman - m.olum > 5 ? Math.max(0, 1 - (zaman - m.olum - 5) / 2) : 1) * 0.94; c.rotate(m.yon * 1.45 * q * q); c.scale(1, 1 - 0.22 * q); } else if (q) { c.rotate(0.09 * m.yon * q); c.translate(0, 3 * s * q); }
    drawUnit(c, m.cls, m.age, 0, 0, s, m.donuk ? -m.d : m.d, m.imp, kare); c.restore();
  }
  function parcacik(p) {
    const [X, Y] = yer(p.x, p.y), s = olc(p.y), u = p.t / p.s, y = Y - p.h * s, R = (p.r + (p.b - p.r) * Math.sqrt(u)) * s;
    if (p.ad === 'kivilcim') { c.strokeStyle = p.renk; c.globalAlpha = 1 - u; c.lineWidth = 1.5 * s; c.beginPath(); c.moveTo(X, y); c.lineTo(X - p.vx * 0.045 * s, y + p.vh * 0.045 * s); c.stroke(); }
    else if (p.ad === 'parca') { c.fillStyle = p.renk; c.globalAlpha = 1 - u * u; c.fillRect(X, y, p.r * s * 1.6, p.r * s * 1.4); }
    else if (p.ad === 'halka') { c.strokeStyle = p.renk; c.globalAlpha = (1 - u) * 0.7; c.lineWidth = 2.5 * s * (1 - u) + 0.3; c.beginPath(); c.ellipse(X, y, R, R * 0.36, 0, 0, 7); c.stroke(); }
    else { c.globalAlpha = (p.a ?? 0.8) * Math.min(1, u * 9) * (1 - u) ** (ISIK.includes(p.ad) ? 0.8 : 1.2); c.globalCompositeOperation = ISIK.includes(p.ad) ? 'lighter' : 'source-over'; c.drawImage(leke(p.ad), X - R, y - R, R * 2, R * 2); c.globalCompositeOperation = 'source-over'; } c.globalAlpha = 1;
  }
  function mermiCiz(m) {
    const t = Math.min(1, m.t), A = mermi(m, t), B = mermi(m, Math.max(0, t - (m.tip === 'ok' ? 0.045 : m.tip === 'kursun' ? 0.5 : m.tip === 'isin' ? 0.32 : 0.03))), s = olc(A[1]), [X, Y0] = yer(A[0], A[1]), [X2, Y2] = yer(B[0], B[1]), Y = Y0 - A[2] * s, Yb = Y2 - B[2] * s; c.lineCap = 'round';
    if (m.tip === 'ok') { c.strokeStyle = '#3d2b1c'; c.lineWidth = 1.5 * s; c.beginPath(); c.moveTo(X2, Yb); c.lineTo(X, Y); c.stroke(); c.fillStyle = '#e9e2d0'; c.fillRect(X2 - 1.4 * s, Yb - 1.4 * s, 2.8 * s, 2.8 * s); }
    else if (m.tip === 'tas' || m.tip === 'gulle') { const R = (m.tip === 'tas' ? 2 : 5.5) * s; c.fillStyle = 'rgba(0,0,0,.22)'; c.beginPath(); c.ellipse(X, Y0, R * 1.3, R * 0.5, 0, 0, 7); c.fill(); c.fillStyle = '#5d554b'; c.beginPath(); c.arc(X, Y, R, 0, 7); c.fill(); c.fillStyle = '#9a8f80'; c.beginPath(); c.arc(X - R * 0.3, Y - R * 0.35, R * 0.45, 0, 7); c.fill(); }
    else if (m.tip === 'top') { c.fillStyle = '#1c1a18'; c.beginPath(); c.arc(X, Y, (m.a < 6 ? 3.6 : 2.6) * s, 0, 7); c.fill(); }
    else { const isin = m.tip === 'isin', g = c.createLinearGradient(X2, Yb, X, Y), renk = isin ? E.accent : '#ffd98a'; g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, renk); c.globalCompositeOperation = 'lighter'; for (const [w, a] of isin ? [[(m.B ? 11 : 6) * s, 0.35], [(m.B ? 4.5 : 2.4) * s, 1]] : [[1.5 * s, 0.9]]) { c.globalAlpha = a; c.strokeStyle = g; c.lineWidth = w; c.beginPath(); c.moveTo(X2, Yb); c.lineTo(X, Y); c.stroke(); } if (isin) { c.strokeStyle = '#fff'; c.lineWidth = s; c.globalAlpha = 0.9; c.beginPath(); c.moveTo((X + X2) / 2, (Y + Yb) / 2); c.lineTo(X, Y); c.stroke(); } c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; }
  }
  /** Ufukta iki tarafın yapıları; savunanın suru varsa sağda surlar. */
  const arka = [[0, 'kisla', 0.03, 0.62], [0, 'ev', 0.15, 0.5], [1, 'ev', 0.83, 0.52], [1, 'merkez', 0.93, 0.66], [1, 'savunma', 0.74, 0.5]];
  function ufuk() { for (const [i, t, x, k] of arka) { if (r.kind === 'sefer' && i === 0) continue; const n = { merkez: 3, savunma: 1 }[t] ?? 2; drawBuilding(c, t, age * 3 + 2, x * G * S, hz + 16 * S * 0.6 - n * TH * k * S, k * S, imp[i]); } }
  const surVar = r.sur != null; function surCiz() { const e = r.sur, k = 1.55 * S; for (let n = 0; n < 12; n++) { const x = G * 1.0 * S - n * 32 * k * 0.33, y = hz + 8 * S + n * 32 * k * 0.5; if (y > H + 60) break; drawWall(c, `sy${e}`, x, y, k); drawWall(c, `sd${e}`, x, y, k); } }
  function ciz(t) {
    const sahne = cv.parentElement, q = Math.min(K.dpr, devicePixelRatio || 1); W = sahne.clientWidth; H = sahne.clientHeight; if (cv.width !== (W * q | 0) || cv.height !== (H * q | 0)) { cv.width = W * q; cv.height = H * q; } S = W / G * (dar ? 1 : 1); hz = H * 0.34;
    const z = kamera.z, cx = sinir(kamera.x * S, W / 2 / z, W - W / 2 / z), cy = sinir(H * 0.6, H / 2 / z, H - H / 2 / z), sx = ayar.sarsinti && !sakin ? Math.sin(t * 61) * sars : 0, sy = ayar.sarsinti && !sakin ? Math.cos(t * 53) * sars * 0.7 : 0;
    c.setTransform(q, 0, 0, q, 0, 0); c.fillStyle = E.ground[0]; c.fillRect(0, 0, W, H); c.translate(W / 2 + sx, H / 2 + sy); c.scale(z, z); c.translate(-cx, -cy);
    if (ready(alan)) { const k = Math.max(W / alan.naturalWidth, H / alan.naturalHeight) * 1.04, w = alan.naturalWidth * k, h = alan.naturalHeight * k; c.drawImage(alan, (W - w) / 2, Math.max(H - h, Math.min(0, hz - 0.36 * h)), w, h); }
    ufuk(); { const [, a] = yer(0, 0), [, b] = yer(0, 1); c.drawImage(iz, 0, a, W, b - a); } if (surVar) surCiz();
    const L2 = [...men.map(m => [m.y + (m.olum !== null && !m.enkaz ? -0.05 : 0), () => asker(m, t)]), ...P.map(p => [p.y + 0.012, () => parcacik(p)]), ...M.map(m => [1.1, () => mermiCiz(m)]), ...[0.16, 0.52, 0.88].flatMap(y => [[y, () => sancak(G * 0.055 + sinir(zaman / gecis, 0, 1) * G * 0.07, y, 0, t)], [y, () => sancak(G * 0.945 - sinir(zaman / gecis, 0, 1) * G * 0.07, y, 1, t)]])].sort((a, b) => a[0] - b[0]); for (const i of L2) i[1]();
    for (const y of yazilar) { const [X, Y] = yer(y.x, y.y); c.globalAlpha = Math.min(1, (1.5 - y.t) * 2); c.font = `700 ${26 * sinir(S, 0.75, 1.3)}px Rowdies, sans-serif`; c.textAlign = 'center'; c.lineWidth = 5; c.strokeStyle = '#1b1d20'; c.lineJoin = 'round'; c.strokeText(y.m, X, Y - y.t * 34); c.fillStyle = y.renk; c.fillText(y.m, X, Y - y.t * 34); c.globalAlpha = 1; }
    c.setTransform(q, 0, 0, q, 0, 0); const g = c.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.45, W / 2, H / 2, Math.max(W, H) * 0.72); g.addColorStop(0, 'rgba(10,8,6,0)'); g.addColorStop(1, 'rgba(10,8,6,.5)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  const olaylar = [[0.05, () => { cal('boru', { kuvvet: 0.8 }); duyur(`<b>${D}</b><br>${EMPIRES[imp[1]].ad}`, 1); }], [0.3, () => cal('yuruyus', { kuvvet: 0.5 })], [1.55, () => duyur(`<b>${L}</b><br>${EMPIRES[imp[0]].ad}`, 0)], [1.9, () => men.some(m => m.cls === 'hizli' && m.age < 6) && cal('nal', { kuvvet: 0.5 })], [gecis, () => { cal('nara', { kuvvet: 0.9 }); duyur('<b>Hücum!</b>', 0); if (men.some(m => m.cls === 'menzilli' && m.age > 0 && m.age < 4)) cal('yaylim', { kuvvet: 0.7 }); }], [hucum + 1, () => cal('nara', { kuvvet: 0.4, hiz: 0.9 })]];
  let raf; function frame(t) {
    if (!el.isConnected) return; raf = requestAnimationFrame(frame); if (baslama === null) { son = t; return ciz(t / 1000); }
    let dt = Math.min(0.3, (t - son) / 1000) * (ended ? 1 : hiz); son = t; while (olaylar.length && !ended && olaylar[0][0] <= zaman) olaylar.shift()[1]();
    if (biten && zaman - bitisT < 0.5) dt *= 0.35; for (let q = dt; q > 1e-4; q -= 0.05) ilerle(Math.min(q, 0.05)); ciz(zaman); if (!ended && zaman - hucum > N * T + 0.15) son_(); else if (ended && el.querySelector('.sonuc').hidden && zaman - bitisT > 2.1) sonuc();
  }
  let bitisT = 0; /** Son darbe: kaybeden kaçar, kazanan sevinir. */
  function son_() { if (ended) return; ended = true; bitisT = zaman; biten = r.win ? 'a' : 'd'; for (const { m } of sira) if (m.olum === null) dus(m, false); sira = []; for (const side of ['a', 'd']) r[side].forEach((x, si) => { const can = men.filter(m => m.side === side && m.si === si && m.olum === null), kal = Math.ceil(r.rounds[N][side][si] / x.start * canliN(side, si) - 1e-9); can.slice(kal).forEach(m => dus(m, false)); }); [0, 1].forEach(i => { bars[i].style.width = 100 * sum(r.rounds[N]['ad'[i]]) / Math.max(1, sum(r.rounds[0]['ad'[i]])) + '%'; }); duyur(`<b>${won ? 'Zafer!' : 'Yenilgi'}</b>`, r.win ? 0 : 1); ortam(null); cal(won ? 'zafer' : 'yenilgi', { kuvvet: 0.9 }); }
  const rows = (Q, i) => `<table><thead><tr><th>Birlik</th><th class="r">Savaşan</th><th class="r">Kayıp</th></tr></thead><tbody>${Q.map(x => `<tr><td>${ad(x, i)}</td><td class="r num">${x.start}</td><td class="r num">${x.cls === 'kule' ? (x.end ? '0' : 'Hasarlı') : x.lost}</td></tr>`).join('') || '<tr><td colspan="3">Savunan yoktu</td></tr>'}</tbody></table>`;
  function sonuc() {
    const box = el.querySelector('.sonuc'); if (!box.hidden) return; el.querySelector('.orta').hidden = true; duy.innerHTML = ''; const loot = Object.entries(r.loot).filter(([, v]) => v > 0); box.hidden = false;
    box.innerHTML = `<h2 class="${won ? 'iyi' : 'kotu'}">${won ? 'Zafer!' : 'Yenilgi'}</h2>${loot.length ? `<p>${mine ? 'Kazandıkların' : 'Yağmalanan'}</p><div class="ucret">${loot.map(([k, v]) => `<span class="num">${icon(k)} ${num(v)}</span>`).join('')}</div>` : won && mine ? '<p class="soluk">Ganimet yok; depoların dolu olabilir.</p>' : ''}<div class="iki"><div><h3>${L}</h3>${rows(r.a, 0)}</div><div><h3>${D}</h3>${rows(r.d, 1)}</div></div><p class="kucuk soluk">Yaralıların bir bölümü iyileşip geri döndü; kayıplar kalıcı olanlardır.</p><div class="dugme"><button class="btn" data-close>Şehre dön</button></div>`; if (loot.length) setTimeout(() => cal('para'), 500); box.querySelector('[data-close]').focus({ preventScroll: true });
  }
  const atla = () => { if (baslama === null) basla(); if (!ended) { tur = N; son_(); } sonuc(); };
  const close = () => { if (!active) return; active = null; cancelAnimationFrame(raf); removeEventListener('keydown', key); el.remove(); old?.isConnected && old.focus(); onClose?.(); };
  const key = e => { const bitti = !el.querySelector('.sonuc').hidden; if (e.key === 'Escape') bitti ? close() : atla(); if (e.key === 'Tab') { e.preventDefault(); const b = [...el.querySelectorAll('button')].filter(x => x.offsetParent), i = b.indexOf(document.activeElement); b[(i + 1) % b.length]?.focus(); } };
  addEventListener('keydown', key); el.addEventListener('click', e => { if (e.target.closest('[data-skip]')) atla(); if (e.target.closest('[data-close]')) close(); const h = e.target.closest('[data-hiz]'); if (h) { hiz = hiz % 3 + 1; h.textContent = `${hiz}x`; cal('tik'); } });
  active = close; const basla = () => { if (baslama === null) { baslama = performance.now(); ortam('savas'); } };
  hazirla(['boru', 'nara', 'kilic0', 'kilic1', 'kilic2', 'vurus', 'ok0', 'ok1', 'yuruyus', ...(age > 3 ? ['tufek0', 'tufek1', 'top0', 'top1'] : []), ...(age > 6 ? ['lazer0', 'lazer1', 'plazma'] : []), won ? 'zafer' : 'yenilgi']);
  preload([`doga/savas${age}`, ...arka.map(([i, t]) => `bina/${binaKey(t, age, imp[i])}`), ...new Set(men.map(m => m.cls === 'kule' ? `bina/${binaKey('savunma', m.age, m.imp)}` : `birlik/${birlikKey(m.cls, m.age, m.imp)}`)), ...(surVar ? [`sur/sy${r.sur}`, `sur/sd${r.sur}`] : [])]).then(basla); setTimeout(basla, 4000); raf = requestAnimationFrame(frame);
}
