import { AGES, BUILDINGS, COMMANDERS, unitName } from '/shared/data.js';
import { ERA, drawUnit, buildingSprite, shade, painter } from './art.js';
import { esc, icon, num } from './ui.js';

const name = x => x.cls === 'kule' ? BUILDINGS.savunma.names[x.age] : unitName(x.cls, x.age);
const who = id => COMMANDERS.find(c => c.id === id)?.name;
let active = null;
export const battleOpen = () => !!active;

export function playBattle(r, onClose) {
  active?.();
  const mine = r.kind !== 'savunma', won = mine ? r.win : !r.win, age = Math.max(...r.a.map(x => x.age), ...r.d.map(x => x.age), 0);
  const L = r.kind === 'sefer' ? 'Ordun' : esc(r.attacker), D = r.kind === 'sefer' ? 'Düşman' : esc(r.defender), old = document.activeElement;
  const el = document.createElement('div'); el.className = 'savas'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Savaş');
  el.innerHTML = `<header><div><h3>${L}</h3><small class="soluk">${who(r.commander) ?? 'Komutansız'}</small><div class="cubuk"><i style="background:#6aa5ee"></i></div></div><button class="btn ikincil" data-skip>Atla</button><div><h3>${D}</h3><small class="soluk">${who(r.defCommander) ?? 'Komutansız'}</small><div class="cubuk"><i style="background:#ff8272"></i></div></div></header><canvas></canvas><div class="sonuc" hidden></div>`;
  document.body.append(el); el.querySelector('[data-skip]').focus();
  const cv = el.querySelector('canvas'), c = cv.getContext('2d'), bars = el.querySelectorAll('.cubuk i');
  const men = [];
  const setup = (side, S) => { const tot = S.reduce((t, x) => t + x.start, 0), per = Math.max(1, tot / 34); S.forEach((x, si) => { const n = Math.max(1, Math.round(x.start / per)); for (let i = 0; i < n; i++) men.push({ side, si, x, i, n, gone: null, r: Math.random() }); });
    const order = { kule: 0, menzilli: 1, agir: 2, piyade: 3, hizli: 4 }, m = men.filter(q => q.side === side).sort((a, b) => order[a.x.cls] - order[b.x.cls]), rows = m.length > 18 ? 5 : m.length > 8 ? 4 : 3, cols = Math.ceil(m.length / rows); m.forEach((q, i) => { q.u = (Math.floor(i / rows) + 0.5) / cols; q.v = (i % rows + 0.5) / rows + (Math.floor(i / rows) % 2 ? 0.05 : -0.05); }); };
  setup('a', r.a); setup('d', r.d); men.sort((a, b) => a.v - b.v);
  const T = Math.max(650, Math.min(1000, 7000 / r.rounds.length)), t0 = performance.now(), N = r.rounds.length - 1; let raf, ended = false;
  const sum = a => a.reduce((x, y) => x + y, 0);
  function frame(t) {
    const W = cv.clientWidth, H = cv.clientHeight, q = Math.min(2, devicePixelRatio || 1); if (cv.width !== (W * q | 0) || cv.height !== (H * q | 0)) { cv.width = W * q; cv.height = H * q; }
    c.setTransform(q, 0, 0, q, 0, 0); const E = ERA[age], el2 = ended ? 1e9 : t - t0 - 900, k = Math.max(0, Math.min(N, Math.floor(el2 / T) + 1)), into = (el2 % T) / T, R = r.rounds[el2 < 0 ? 0 : k], hz = H * 0.34;
    const g = c.createLinearGradient(0, 0, 0, hz); g.addColorStop(0, E.sky[1]); g.addColorStop(1, E.sky[0]); c.fillStyle = g; c.fillRect(0, 0, W, hz);
    c.fillStyle = shade(E.ground[1], -0.18); c.beginPath(); c.moveTo(0, hz); for (let i = 0; i <= 12; i++) c.lineTo(W * i / 12, hz - 14 - 22 * Math.abs(Math.sin(i * 1.7))); c.lineTo(W, hz); c.fill(); c.fillStyle = E.ground[0]; c.fillRect(0, hz, W, H - hz);
    c.fillStyle = shade(E.ground[0], -0.08); for (let i = 0; i < 26; i++) { c.beginPath(); c.ellipse((i * 0.75488 % 1) * W, hz + (i * 0.56984 % 1) * (H - hz), 40, 7, 0, 0, 7); c.fill(); }
    if (r.kind !== 'sefer') { const s = buildingSprite('merkez', r.d.length ? Math.max(...r.d.map(x => x.age)) * 3 + 2 : 2), z = Math.min(1.1, W / 700); c.drawImage(s.img, W - s.w * z * 0.8, hz - s.h * z + 50 * z, s.w * z, s.h * z); }
    bars[0].style.width = 100 * sum(R.a) / Math.max(1, sum(r.rounds[0].a)) + '%'; bars[1].style.width = 100 * sum(R.d) / Math.max(1, sum(r.rounds[0].d)) + '%';
    const S = Math.max(0.75, Math.min(1.9, Math.min(W / 640, H / 330))), live = { a: [], d: [] }, walk = Math.max(0, -el2 / 900);
    for (const m of men) { const left = R[m.side][m.si], alive = m.i < Math.ceil(left / m.x.start * m.n - 1e-9); if (alive) m.gone = null; else m.gone ??= t; const d = m.side === 'a' ? 1 : -1, base = W * (m.side === 'a' ? 0.05 + m.u * 0.38 : 0.95 - m.u * 0.38), attack = el2 > 0 && k < N + 1 && !ended && m.x.cls !== 'kule' ? Math.max(0, Math.sin((into + m.r * 0.4) * Math.PI * 2)) * (m.x.cls === 'menzilli' ? 3 : 13) * S : 0; m.px = base + d * attack - d * walk * W * 0.3 * (m.x.cls === 'kule' ? 0 : 1); m.py = hz + 34 * S + m.v * (H - hz - 50 * S); if (alive) live[m.side].push(m); }
    for (const m of men) { const d = m.side === 'a' ? 1 : -1, f = m.gone ? Math.min(1, (t - m.gone) / 600) : 0; if (f >= 1) continue; c.save(); c.globalAlpha = 1 - f; c.translate(m.px, m.py); if (f) c.rotate(-d * f * 1.4); if (m.x.cls === 'kule') { const s = buildingSprite('savunma', m.x.age * 3 + 1); c.drawImage(s.img, -s.ox * S, (-s.oy - 16) * S, s.w * S, s.h * S); } else drawUnit(c, m.x.cls, m.x.age, 0, 0, S, d, m.side === 'a' ? '#3f7fd0' : '#c9402f', walk || el2 > 0 && !ended ? t / 110 + m.r * 9 : 0); c.restore(); }
    if (el2 > 0 && !ended && k <= N) for (const side of ['a', 'd']) { const foes = live[side === 'a' ? 'd' : 'a']; if (foes.length) live[side].forEach((m, i) => { if (!['menzilli', 'agir', 'kule'].includes(m.x.cls) && m.x.age < 4) return; const f = (into * 1.6 + m.r) % 1.6; if (f > 1) return; const e = foes[(i * 7 + k) % foes.length], arc = m.x.age < 4 ? 60 : m.x.age < 6 ? 14 : 3, X = m.px + (e.px - m.px) * f, Y = m.py - 16 * S + (e.py - m.py) * f - Math.sin(f * Math.PI) * arc * S, col = m.x.age < 4 ? '#4a3626' : m.x.age < 7 ? '#ffd27a' : ERA[m.x.age].accent; c.strokeStyle = col; c.lineWidth = (m.x.cls === 'menzilli' ? 2 : 3.6) * S; c.lineCap = 'round'; const dx = Math.sign(e.px - m.px) * (m.x.age < 4 ? 8 : 15) * S; c.beginPath(); c.moveTo(X - dx, Y); c.lineTo(X, Y); c.stroke(); if (f > 0.93 && m.x.cls !== 'menzilli') { c.fillStyle = '#ffb347'; c.beginPath(); c.arc(X, Y, 9 * S, 0, 7); c.fill(); } }); }
    if (!ended && el2 > T * N + 700) finish(); if (el.isConnected) raf = requestAnimationFrame(frame);
  }
  const rows = S => `<table><thead><tr><th>Birlik</th><th class="r">Savaşan</th><th class="r">Kayıp</th></tr></thead><tbody>${S.map(x => `<tr><td>${name(x)}</td><td class="r num">${x.start}</td><td class="r num">${x.cls === 'kule' ? (x.end ? '0' : 'Hasarlı') : x.lost}</td></tr>`).join('') || '<tr><td colspan="3">Savunan yoktu</td></tr>'}</tbody></table>`;
  function finish() {
    if (ended) return; ended = true; el.querySelector('[data-skip]').hidden = true; const box = el.querySelector('.sonuc'), loot = Object.entries(r.loot).filter(([, v]) => v > 0); box.hidden = false;
    box.innerHTML = `<h2 class="${won ? 'iyi' : 'kotu'}">${won ? 'Zafer!' : 'Yenilgi'}</h2>${loot.length ? `<p>${mine ? 'Kazandıkların' : 'Yağmalanan'}</p><div class="ucret">${loot.map(([k, v]) => `<span class="num">${icon(k)} ${num(v)}</span>`).join('')}</div>` : won && mine ? '<p class="soluk">Ganimet yok; depoların dolu olabilir.</p>' : ''}<div class="iki"><div><h3>${L}</h3>${rows(r.a)}</div><div><h3>${D}</h3>${rows(r.d)}</div></div><p class="kucuk soluk">Yaralıların bir bölümü iyileşip geri döndü; kayıplar kalıcı olanlardır.</p><div class="dugme"><button class="btn" data-close>Şehre dön</button></div>`; box.querySelector('[data-close]').focus({ preventScroll: true });
  }
  const close = () => { if (!active) return; active = null; cancelAnimationFrame(raf); removeEventListener('keydown', key); el.remove(); old?.isConnected && old.focus(); onClose?.(); };
  const key = e => { if (e.key === 'Escape') ended ? close() : finish(); if (e.key === 'Tab') { e.preventDefault(); el.querySelector(ended ? '[data-close]' : '[data-skip]').focus(); } };
  addEventListener('keydown', key); el.addEventListener('click', e => { if (e.target.closest('[data-skip]')) finish(); if (e.target.closest('[data-close]')) close(); });
  active = close; raf = requestAnimationFrame(frame);
}
