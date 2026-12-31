import { BUILDINGS } from '/shared/data.js';
import { gridSize, fits } from '/shared/rules.js';
import { ERA, TW, TH, ZH, iso, poly, img, ready, preload, eraImages, drawBuilding, drawProp, drawVillager } from './art.js';

const hash = (x, y) => { let h = (x * 374761393 + y * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const still = matchMedia('(prefers-reduced-motion: reduce)');

export class City {
  /** opts: getState, now, onSelect(building|null), onGhost() */
  constructor(canvas, opts) {
    this.cv = canvas; this.c = canvas.getContext('2d'); Object.assign(this, opts);
    this.zoom = innerWidth < 820 ? 0.62 : 1; this.px = 0; this.py = 0; this.selected = null; this.ghost = null; this.people = [];
    this.pointers = new Map(); this.alive = true;
    this.resize = this.resize.bind(this); addEventListener('resize', this.resize); this.resize(); this.bind();
    const loop = t => { if (!this.alive) return; if (t - (this.last ?? -99) > 32) { this.draw(t); this.last = t; } requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }
  /** Bütün adayı ekrana sığdırır; telefonda kenarlar biraz taşabilir. */
  fit() { const g = gridSize(this.getState()), phone = this.W < 820; this.px = 0; this.py = phone ? -20 : 0; this.zoom = phone ? this.W / (g * TW) * 1.35 : Math.min(1, (this.H - 150) / (g * TH + 60), (this.W - 130) / (g * TW)); }
  destroy() { this.alive = false; removeEventListener('resize', this.resize); }
  resize() { this.dpr = Math.min(2, devicePixelRatio || 1); this.W = this.cv.clientWidth; this.H = this.cv.clientHeight; this.cv.width = this.W * this.dpr; this.cv.height = this.H * this.dpr; }
  origin() { const g = gridSize(this.getState()); return [this.W / 2 + this.px, this.H / 2 + this.py - g * TH / 2 * this.zoom]; }
  toGrid(sx, sy) { const [ox, oy] = this.origin(), a = (sx - ox) / this.zoom / (TW / 2), b = (sy - oy) / this.zoom / (TH / 2); return [(a + b) / 2, (b - a) / 2]; }
  startGhost(type, id = null) {
    const s = this.getState(), n = BUILDINGS[type].size, b = s.buildings.find(o => o.id === id); let best = b ? [b.x, b.y] : null;
    if (!best) { const [cx, cy] = this.toGrid(this.W / 2, this.H / 2), g = gridSize(s); let d = 1e9;
      for (let y = 0; y <= g - n; y++) for (let x = 0; x <= g - n; x++) { const q = (x + n / 2 - cx) ** 2 + (y + n / 2 - cy) ** 2; if (q < d && fits(s, type, x, y)) { d = q; best = [x, y]; } } }
    if (!best) return false;
    this.ghost = { type, id, x: best[0], y: best[1], level: b?.level ?? s.age * 3 + 1 }; return true;
  }
  ghostOk() { const g = this.ghost; return g && fits(this.getState(), g.type, g.x, g.y, g.id); }
  hit(sx, sy) {
    const [gx, gy] = this.toGrid(sx, sy), [ox, oy] = this.origin();
    const tile = this.getState().buildings.find(b => { const n = BUILDINGS[b.type].size; return gx >= b.x && gx < b.x + n && gy >= b.y && gy < b.y + n; });
    if (tile) return tile;
    // Uzun binaların üst kısmına dokunmayı da say.
    return [...this.getState().buildings].sort((a, b) => b.x + b.y - a.x - a.y).find(b => {
      const n = BUILDINGS[b.type].size, [x, y] = iso(b.x + n / 2, b.y + n / 2), dx = (sx - ox) / this.zoom - x, dy = (sy - oy) / this.zoom - y;
      return Math.abs(dx) < n * 13 && dy < 0 && dy > -n * 26;
    });
  }
  bind() {
    const cv = this.cv, at = e => [e.offsetX, e.offsetY]; let moved = 0, drag = false, pinch = 0;
    const zoomAt = (k, x, y) => { const [gx, gy] = this.toGrid(x, y); this.zoom = Math.max(0.35, Math.min(2.2, this.zoom * k)); const [ox, oy] = this.origin(), [ix, iy] = iso(gx, gy); this.px += x - (ox + ix * this.zoom); this.py += y - (oy + iy * this.zoom); this.clamp(); };
    this.zoomBy = k => zoomAt(k, this.W / 2, this.H / 2);
    const moveGhost = p => { const g = this.ghost, n = BUILDINGS[g.type].size, m = gridSize(this.getState()) - n, [x, y] = this.toGrid(...p); g.x = Math.max(0, Math.min(m, Math.round(x - n / 2))); g.y = Math.max(0, Math.min(m, Math.round(y - n / 2))); this.onGhost(); };
    cv.addEventListener('pointerdown', e => {
      cv.setPointerCapture(e.pointerId); this.pointers.set(e.pointerId, at(e)); moved = 0; pinch = 0;
      if (this.ghost && this.pointers.size === 1) { const [x, y] = this.toGrid(...at(e)), g = this.ghost, n = BUILDINGS[g.type].size; drag = x > g.x - 0.6 && x < g.x + n + 0.6 && y > g.y - 0.6 && y < g.y + n + 0.6; } else drag = false;
    });
    cv.addEventListener('pointermove', e => {
      const old = this.pointers.get(e.pointerId), p = at(e);
      if (!old) { if (this.ghost && e.pointerType === 'mouse') moveGhost(p); return; }
      this.pointers.set(e.pointerId, p); moved += Math.hypot(p[0] - old[0], p[1] - old[1]);
      if (this.pointers.size === 2) { const [a, b] = [...this.pointers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoomAt(d / pinch, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pinch = d; moved = 99; }
      else if (drag) moveGhost(p); else if (moved > 6) { this.px += p[0] - old[0]; this.py += p[1] - old[1]; this.clamp(); }
    });
    const up = e => { const had = this.pointers.delete(e.pointerId); if (!had || e.type === 'pointercancel' || moved > 6) return; if (this.ghost) moveGhost(at(e)); else { const b = this.hit(...at(e)); this.selected = b?.id ?? null; this.onSelect(b ?? null); } };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', e => { e.preventDefault(); zoomAt(Math.exp(-e.deltaY * 0.0014), e.offsetX, e.offsetY); }, { passive: false });
  }
  clamp() { const g = gridSize(this.getState()) * TW / 2 * this.zoom; this.px = Math.max(-g, Math.min(g, this.px)); this.py = Math.max(-g * 0.7, Math.min(g * 0.7, this.py)); }

  /** Zemin adası; çağ, yerleşim veya yüklenen dokular değişince bir kez çizilir. */
  ground(s) {
    const g = gridSize(s), T = ['zemin', 'yol', 'ucurum'].map(k => img(`doku/${k}${s.age}`)), ok = T.every(ready), key = ok + '|' + s.age + '|' + s.buildings.map(b => `${b.type}${b.x},${b.y}`).join(';'); if (this.gKey === key) return this.gImg; this.gKey = key;
    const q = 1.75, M = 90, w = g * TW + M * 2, h = g * TH + M * 2 + 60, cv = document.createElement('canvas'); cv.width = w * q; cv.height = h * q; const c = cv.getContext('2d'); c.scale(q, q); c.translate(w / 2, M); c.lineJoin = c.lineCap = 'round';
    const uzay = s.age > 7, dep = uzay ? 2.1 : 0.62, E = ERA[s.age];
    const pat = (i, m, yedek) => { if (!ok) return yedek; const p = c.createPattern(T[i], 'repeat'); p.setTransform(new DOMMatrix(m)); return p; };
    const cim = pat(0, [0.5, 0, 0, 0.5, 0, 0], E.ground[0]), tas = pat(1, [0.25, 0.125, -0.25, 0.125, 0, 0], '#a08a68');
    if (!uzay) { // sığ su, köpük ve adanın gölgesi
      const kiyi = (d, k) => { c.beginPath(); for (const [x, y] of [[-d, -d], [g + d, -d], [g + d, g + d], [-d, g + d]]) { const [a, b] = iso(x, y, -dep); c.lineTo(a, b); } c.closePath(); if (k) { c.lineWidth = k; c.stroke(); } else c.fill(); };
      c.strokeStyle = s.age === 7 ? 'rgba(60,220,205,.10)' : 'rgba(150,235,215,.13)'; for (const k of [78, 62, 46, 32, 20]) kiyi(0, k);
      c.strokeStyle = s.age === 7 ? 'rgba(120,255,240,.35)' : 'rgba(255,255,255,.5)'; for (let i = 0; i < 4; i++) { c.setLineDash([14 + i * 9, 7 + i * 5, 30 - i * 4, 11]); c.lineDashOffset = i * 17; kiyi(0.05 + i * 0.09, 3.2 - i * 0.7); } c.setLineDash([]);
    }
    for (const side of [0, 1]) { // ön iki uçurum yüzü
      const n = g * 5, P = t => side ? [g, g - t] : [t, g], alt = [];
      for (let i = 0; i <= n; i++) { const t = i / 5, u = side ? 1 - t / g : t / g; alt.push([...P(t), uzay ? -dep * (0.35 + 0.85 * Math.sin(Math.PI * (0.12 + 0.62 * (side ? 1 - t / g * 0.75 : 0.25 + u * 0.75)))) * (0.78 + 0.44 * hash(i >> 1, side + 3)) : -dep - 0.04 * hash(i, side)]); }
      const yol = [[...P(0), 0], [...P(g), 0], ...alt.reverse()], [ax, ay] = iso(...P(0));
      poly(c, yol, pat(2, side ? [0.25, -0.125, 0, 0.27, ax, ay] : [0.25, 0.125, 0, 0.27, ax, ay], E.cliff[side])); const [, y0] = iso(g / 2, g, 0), gr = c.createLinearGradient(0, y0, 0, y0 + g * TH / 4 + dep * ZH); gr.addColorStop(0, side ? 'rgba(8,6,20,.42)' : 'rgba(10,8,20,.06)'); gr.addColorStop(1, side ? 'rgba(8,6,20,.62)' : 'rgba(10,8,20,.4)'); poly(c, yol, gr);
    }
    poly(c, [[0, 0], [g, 0], [g, g], [0, g]], cim);
    c.strokeStyle = cim; for (let i = 0; i < g * 26; i++) for (const side of [0, 1]) { const t = i / 26, [a, b] = side ? iso(g, t) : iso(t, g), L = 1.5 + 6 * hash(i, side + 60) ** 2; c.lineWidth = 2.6; c.beginPath(); c.moveTo(a, b - 1); c.lineTo(a + hash(i, 9) * 2 - 1, b + L); c.stroke(); }
    c.save(); c.beginPath(); for (const p of [[0, 0], [g, 0], [g, g], [0, g]]) c.lineTo(...iso(...p)); c.clip(); // geniş ışık lekeleri döşeme tekrarını gizler
    for (let i = 0; i < 16; i++) { const [a, b] = iso(hash(i, 70) * g, hash(i, 71) * g), R = 90 + 130 * hash(i, 72), k = c.createRadialGradient(0, 0, 0, 0, 0, R), v = i % 2 ? '255,246,214' : '12,18,30'; k.addColorStop(0, `rgba(${v},.13)`); k.addColorStop(1, `rgba(${v},0)`); c.save(); c.translate(a, b); c.scale(1, 0.5); c.fillStyle = k; c.fillRect(-R, -R, 2 * R, 2 * R); c.restore(); }
    c.restore();
    const used = new Set(); this.used = used;
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) used.add(`${b.x + i},${b.y + j}`); }
    // Merkeze giden yollar
    const m = s.buildings.find(b => b.type === 'merkez'), road = new Set(); this.road = road;
    for (const b of s.buildings) { if (b === m) continue; const n = BUILDINGS[b.type].size; let x = b.x, y = b.y + n; if (y >= g) y = b.y - 1; const tx = m.x + 1, ty = m.y + 3 < g ? m.y + 3 : m.y - 1; let k = 0; while (k++ < 60) { if (x >= 0 && y >= 0 && x < g && y < g && !used.has(`${x},${y}`)) road.add(`${x},${y}`); if (y !== ty) y += Math.sign(ty - y); else if (x !== tx) x += Math.sign(tx - x); else break; } }
    const yol = new Path2D(), kare = (x0, y0, x1, y1) => { [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].forEach((p, i) => i ? yol.lineTo(...iso(...p)) : yol.moveTo(...iso(...p))); yol.closePath(); };
    for (const r of road) { const [x, y] = r.split(',').map(Number), a = 0.2, b = 0.8, e = 0.02, dolu = k => road.has(k) || used.has(k); kare(x + a, y + a, x + b, y + b); if (road.has(`${x + 1},${y}`)) kare(x + b - 0.05, y + a, x + 1 + a + 0.05, y + b); if (road.has(`${x},${y + 1}`)) kare(x + a, y + b - 0.05, x + b, y + 1 + a + 0.05); if (used.has(`${x},${y - 1}`)) kare(x + 0.34, y - e, x + 0.66, y + a + 0.05); if (s.age < 2) for (let i = 0; i < 5; i++) { const u = hash(x * 9 + i, y), v = hash(x, y * 9 + i); if (dolu(`${x + (u > 0.5 ? 1 : -1)},${y}`)) kare(x + u * 0.8, y + v * 0.75, x + u * 0.8 + 0.22, y + v * 0.75 + 0.24); } }
    c.strokeStyle = uzay || s.age === 7 ? 'rgba(10,8,24,.5)' : 'rgba(58,40,22,.34)'; c.lineWidth = 6; c.stroke(yol); c.lineWidth = 3; c.stroke(yol); c.fillStyle = tas; c.fill(yol);
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size; for (const [e, a] of [[0.02, 0.35], [0.07, 0.5], [0.12, 0.6]]) { c.globalAlpha = a; poly(c, [[b.x + e, b.y + e], [b.x + n - e, b.y + e], [b.x + n - e, b.y + n - e], [b.x + e, b.y + n - e]], tas); } c.globalAlpha = 1; }
    this.decor = [];
    for (let y = 0; y < g; y++) for (let x = 0; x < g; x++) { const k = `${x},${y}`, v = hash(x + 31, y + 17), kenar = Math.min(x, y, g - 1 - x, g - 1 - y) === 0; if (!used.has(k) && !road.has(k) && v < (kenar ? 0.42 : 0.15)) { const t = hash(x + 5, y + 91); this.decor.push({ x: x + 0.32 + 0.36 * hash(x, y + 40), y: y + 0.32 + 0.36 * hash(x + 40, y), ad: t < 0.2 ? `kaya${s.age}${t < 0.1 ? 0 : 1}` : `agac${s.age}${t * 977 % 3 | 0}`, k: 0.78 + 0.34 * hash(x + 8, y + 3) }); } }
    this.gImg = { cv, w, h, M }; return this.gImg;
  }
  walkers(s, dt) {
    const g = gridSize(s), want = Math.min(16, 4 + s.buildings.length / 2 | 0), free = (x, y) => x >= 0 && y >= 0 && x < g && y < g && !this.used.has(`${x},${y}`);
    while (this.people.length > want) this.people.pop();
    for (let i = 0; this.people.length < want && i < 40; i++) { const x = Math.random() * g | 0, y = Math.random() * g | 0; if (free(x, y)) this.people.push({ x, y, tx: x, ty: y, k: 1, t: Math.random() * 9, kadin: Math.random() * 2 | 0 }); }
    for (const w of this.people) { w.t += dt * 7; w.k += dt * 0.75; if (w.k >= 1) { w.x = w.tx; w.y = w.ty; w.k = 0; const o = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [w.x + a, w.y + b]).filter(([a, b]) => free(a, b)); if (!free(w.x, w.y) && !o.length) { this.people.splice(this.people.indexOf(w), 1); break; } const r = o.filter(([a, b]) => this.road.has(`${a},${b}`)); const n = (r.length && Math.random() < 0.8 ? r : o); if (n.length) [w.tx, w.ty] = n[Math.random() * n.length | 0]; } }
  }
  draw(t) {
    const s = this.getState(); if (!s || !this.W) return; const c = this.c, z = this.zoom, now = this.now(), dt = still.matches ? 0 : Math.min(0.1, (t - (this.last ?? t)) / 1000), T = still.matches ? 0 : t / 1000;
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    this.back(c, s, T, z);
    const [ox, oy] = this.origin(); c.translate(ox, oy); c.scale(z, z);
    const G = this.ground(s); c.drawImage(G.cv, -G.w / 2, -G.M, G.w, G.h);
    const items = []; if (dt || !this.people.length) this.walkers(s, dt);
    for (const b of s.buildings) { if (this.ghost?.id === b.id) continue; const n = BUILDINGS[b.type].size; items.push([b.x + b.y + n, () => this.building(c, b, n, now, T)]); }
    for (const d of this.decor) items.push([d.x + d.y, () => drawProp(c, d.ad, ...iso(d.x, d.y), d.k)]);
    for (const w of this.people) { const dx = w.tx - w.x, dy = w.ty - w.y, x = w.x + dx * w.k + 0.5, y = w.y + dy * w.k + 0.5; items.push([x + y, () => { const [a, b] = iso(x, y); drawVillager(c, s.age, w.kadin, dx > 0 ? 0 : dy > 0 ? 1 : dx < 0 ? 2 : 3, Math.floor(w.t / 2.2) % 2, a, b); }]); }
    items.sort((a, b) => a[0] - b[0]).forEach(i => i[1]());
    if (this.ghost) { const g = this.ghost, n = BUILDINGS[g.type].size, ok = this.ghostOk(); c.globalAlpha = 0.6; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) poly(c, [[g.x + i, g.y + j, 0], [g.x + i + 1, g.y + j, 0], [g.x + i + 1, g.y + j + 1, 0], [g.x + i, g.y + j + 1, 0]], ok ? '#8fe08a' : '#ff6b5a', '#fff'); c.globalAlpha = 0.88; drawBuilding(c, g.type, g.level, ...iso(g.x, g.y)); c.globalAlpha = 1; }
  }
  /** Adanın çevresi: 0-7. çağlarda deniz ve bulut gölgesi, sonrasında uzay. */
  back(c, s, T, z) {
    const E = ERA[s.age], i = img(`doku/su${s.age}`), [ox, oy] = this.origin(); c.fillStyle = E.sky[1]; c.fillRect(0, 0, this.W, this.H); if (!ready(i)) return;
    if (s.age > 7) { const k = Math.max((this.W + 160) / i.naturalWidth, (this.H + 120) / i.naturalHeight), w = i.naturalWidth * k, h = i.naturalHeight * k, sx = (w - this.W) / 2, sy = (h - this.H) / 2, kis = (v, m) => Math.max(-m, Math.min(m, v)); c.drawImage(i, -sx + kis(this.px * 0.06, sx), -sy + kis(this.py * 0.06, sy), w, h); for (let n = 0; n < 40; n++) { c.globalAlpha = 0.35 + 0.35 * Math.sin(T * 1.6 + n * 2.4); c.fillStyle = n % 5 ? '#fff' : E.accent; c.fillRect(hash(n, 1) * this.W + this.px * 0.06, hash(n, 2) * this.H + this.py * 0.06, 1.8, 1.8); } c.globalAlpha = 1; return; }
    if (this.suImg !== i) { this.suImg = i; this.su = c.createPattern(i, 'repeat'); }
    const kat = (k, x, y, a) => { this.su.setTransform(new DOMMatrix([k * z, 0, 0, k * z * 0.8, ox + x * z, oy + y * z])); c.globalAlpha = a; c.fillStyle = this.su; c.fillRect(0, 0, this.W, this.H); };
    kat(0.55, T * 5, T * 2.4, 1); kat(0.83, -T * 3.4, T * 3.1, 0.5); c.globalAlpha = 1;
    for (let n = 0; n < 5; n++) { const b = img(`doku/bulut${n % 3}`), v = 0.8 + 0.5 * hash(n, 4), w = 420 * v, h = w / 2, x = ((hash(n, 3) * (this.W + 900) + T * 6 * v + this.px * 0.35 + 9000) % (this.W + 900)) - 450, y = (n % 2 ? 0.02 : 0.8) * this.H + hash(n, 5) * 90 - h / 2 + this.py * 0.35; if (!ready(b)) continue; c.globalAlpha = s.age === 7 ? 0.14 : s.age === 5 ? 0.4 : 0.55; c.drawImage(b, x, y, w, h); } c.globalAlpha = 1;
  }
  building(c, b, n, now, T) {
    const [x, y] = iso(b.x, b.y), [mx, my] = iso(b.x + n / 2, b.y + n / 2);
    if (this.selected === b.id && !this.ghost) poly(c, [[b.x, b.y, 0], [b.x + n, b.y, 0], [b.x + n, b.y + n, 0], [b.x, b.y + n, 0]], 'rgba(255,255,255,.4)', '#fff');
    if (b.level) drawBuilding(c, b.type, b.level, x, y);
    if (b.up) {
      const k = Math.max(0, Math.min(1, (now - b.up.start) / (b.up.end - b.up.start))); const e = this.getState().age, m = e > 5 ? 2 : 1; drawProp(c, (b.level ? `iskele${m}` : `temel${e < 3 ? 0 : m}`) + n, x, y);
      const w = 26 + n * 9, by = my - n * 30 - 12; c.fillStyle = '#23272c'; c.beginPath(); c.roundRect(mx - w / 2 - 2, by - 2, w + 4, 10, 5); c.fill(); c.fillStyle = ERA[this.getState().age].accent; c.beginPath(); c.roundRect(mx - w / 2, by, Math.max(6, w * k), 6, 3); c.fill();
    }
  }
}
/** Giriş ekranı: aynı ada on çağdan geçer. */
export function introScene(canvas) {
  const mk = age => ({ age, buildings: [['merkez', 4, 4], ['ev', 1, 4], ['gida', 4, 1], ['arastirma', 8, 4], ['kisla', 4, 8], ['altin', 1, 7], ['malzeme', 8, 1], ['ev', 1, 1], ['savunma', 8, 8], ['savunma', 10, 10], ['komuta', 9, 7]].map(([type, x, y], id) => ({ id, type, x, y, level: age * 3 + 2, up: null })) });
  let s = mk(0); preload(eraImages(1)); const city = new City(canvas, { getState: () => s, now: () => 0, onSelect() {}, onGhost() {} });
  city.zoom = Math.min(1.15, Math.max(0.5, innerWidth / 900)); city.py = -innerHeight * 0.2; canvas.style.pointerEvents = 'none';
  const timer = setInterval(() => { s = mk((s.age + 1) % 10); preload(eraImages((s.age + 1) % 10)); document.documentElement.style.setProperty('--cag', ERA[s.age].accent); }, 2600);
  return () => { clearInterval(timer); city.destroy(); };
}
