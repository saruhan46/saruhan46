import { BUILDINGS } from '/shared/data.js';
import { gridSize, fits } from '/shared/rules.js';
import { ERA, TW, TH, iso, buildingSprite, painter, shade, drawUnit } from './art.js';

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
  resize() { this.dpr = Math.min(2, devicePixelRatio || 1); this.W = this.cv.clientWidth; this.H = this.cv.clientHeight; this.cv.width = this.W * this.dpr; this.cv.height = this.H * this.dpr; this.sky = null; }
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

  /** Zemin adası, çağ veya bina yerleşimi değişince bir kez çizilir. */
  ground(s) {
    const g = gridSize(s), key = s.age + '|' + s.buildings.map(b => `${b.type}${b.x},${b.y}`).join(';'); if (this.gKey === key) return this.gImg; this.gKey = key;
    const q = 1.5, w = g * TW + 40, h = g * TH + 150, cv = document.createElement('canvas'); cv.width = w * q; cv.height = h * q; const c = cv.getContext('2d'); c.scale(q, q); c.translate(w / 2, 40);
    const E = ERA[s.age], p = painter(c), dep = 1.7;
    // Ada: katmanlı uçurum
    const edge = (side, col1, col2) => { for (let i = 0; i < g; i++) { const d = dep * (0.62 + 0.38 * hash(i, side)) * (1 - 0.35 * Math.abs(i / g - 0.5)); const a = side ? [g, i] : [i, g], b = side ? [g, i + 1] : [i + 1, g]; p.poly([[...a, 0], [...b, 0], [...b, -d], [...a, -d]], col1); p.poly([[...a, 0], [...b, 0], [...b, -0.28], [...a, -0.28]], col2); if (hash(i, side + 5) > 0.5) p.poly([[...a, -0.6], [...b, -0.75], [...b, -0.9], [...a, -0.72]], shade(E.cliff[side], -0.14)); } };
    edge(0, E.cliff[0], shade(E.ground[0], -0.22)); edge(1, E.cliff[1], shade(E.ground[0], -0.36));
    for (let y = 0; y < g; y++) for (let x = 0; x < g; x++) p.poly([[x, y, 0], [x + 1, y, 0], [x + 1, y + 1, 0], [x, y + 1, 0]], shade(E.ground[(x + y) % 2], hash(x, y) * 0.06 - 0.03));
    const used = new Set(); this.used = used;
    const soil = E.ground[0], path = s.age < 5 ? '#c9a874' : s.age < 7 ? '#a7a39b' : s.age === 7 ? '#33586a' : s.age === 8 ? '#cbb3a2' : '#7c6cc0';
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) used.add(`${b.x + i},${b.y + j}`); }
    // Merkeze giden yollar
    const m = s.buildings.find(b => b.type === 'merkez'), road = new Set(); this.road = road;
    for (const b of s.buildings) { if (b === m) continue; const n = BUILDINGS[b.type].size; let x = b.x, y = b.y + n; if (y >= g) y = b.y - 1; const tx = m.x + 1, ty = m.y + 3 < g ? m.y + 3 : m.y - 1; let k = 0; while (k++ < 60) { if (x >= 0 && y >= 0 && x < g && y < g && !used.has(`${x},${y}`)) road.add(`${x},${y}`); if (y !== ty) y += Math.sign(ty - y); else if (x !== tx) x += Math.sign(tx - x); else break; } }
    for (const r of road) { const [x, y] = r.split(',').map(Number); p.poly([[x, y, 0], [x + 1, y, 0], [x + 1, y + 1, 0], [x, y + 1, 0]], shade(path, hash(x + 9, y) * 0.08 - 0.04)); if (s.age === 7 || s.age === 9) p.line([x + 0.35, y + 0.5, 0], [x + 0.65, y + 0.5, 0], E.accent, 1.6); }
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size, e = 0.04; p.poly([[b.x + e, b.y + e, 0], [b.x + n - e, b.y + e, 0], [b.x + n - e, b.y + n - e, 0], [b.x + e, b.y + n - e, 0]], shade(soil, -0.1)); }
    this.decor = [];
    for (let y = 0; y < g; y++) for (let x = 0; x < g; x++) { const k = `${x},${y}`, v = hash(x + 31, y + 17); if (!used.has(k) && !road.has(k) && v < 0.15) this.decor.push({ x, y, v }); else if (v > 0.8) { const [a, b] = iso(x + 0.5, y + 0.5); c.strokeStyle = shade(E.ground[0], 0.2); c.lineWidth = 1.4; for (const i of [-4, 0, 4]) { c.beginPath(); c.moveTo(a + i, b + 2); c.lineTo(a + i * 1.5, b - 4); c.stroke(); } } }
    this.gImg = { cv, w, h }; return this.gImg;
  }
  walkers(s, dt) {
    const g = gridSize(s), want = Math.min(16, 4 + s.buildings.length / 2 | 0), free = (x, y) => x >= 0 && y >= 0 && x < g && y < g && !this.used.has(`${x},${y}`);
    while (this.people.length > want) this.people.pop();
    for (let i = 0; this.people.length < want && i < 40; i++) { const x = Math.random() * g | 0, y = Math.random() * g | 0; if (free(x, y)) this.people.push({ x, y, tx: x, ty: y, k: 1, t: Math.random() * 9, c: ['#c94a3b', '#3f7fd0', '#e6ad45', '#7a5bb0', '#f1ece0'][Math.random() * 5 | 0] }); }
    for (const w of this.people) { w.t += dt * 7; w.k += dt * 0.75; if (w.k >= 1) { w.x = w.tx; w.y = w.ty; w.k = 0; const o = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [w.x + a, w.y + b]).filter(([a, b]) => free(a, b)); if (!free(w.x, w.y) && !o.length) { this.people.splice(this.people.indexOf(w), 1); break; } const r = o.filter(([a, b]) => this.road.has(`${a},${b}`)); const n = (r.length && Math.random() < 0.8 ? r : o); if (n.length) [w.tx, w.ty] = n[Math.random() * n.length | 0]; } }
  }
  draw(t) {
    const s = this.getState(); if (!s || !this.W) return; const c = this.c, z = this.zoom, E = ERA[s.age], now = this.now(), dt = still.matches ? 0 : Math.min(0.1, (t - (this.last ?? t)) / 1000), T = still.matches ? 0 : t / 1000;
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    if (!this.sky || this.skyAge !== s.age) { this.sky = c.createLinearGradient(0, 0, 0, this.H); this.sky.addColorStop(0, E.sky[1]); this.sky.addColorStop(1, E.sky[0]); this.skyAge = s.age; }
    c.fillStyle = this.sky; c.fillRect(0, 0, this.W, this.H);
    if (s.age >= 7) { for (let i = 0; i < 130; i++) { const x = hash(i, 1) * this.W + this.px * 0.08, y = hash(i, 2) * this.H + this.py * 0.08; c.globalAlpha = (s.age === 7 ? 0.3 : 0.85) * (0.6 + 0.4 * Math.sin(T * 1.4 + i)); c.fillStyle = i % 7 ? '#fff' : E.accent; c.fillRect(x, y, i % 9 ? 1.5 : 2.6, i % 9 ? 1.5 : 2.6); } c.globalAlpha = 1;
      if (s.age === 9) { const x = this.W * 0.8 + this.px * 0.1, y = this.H * 0.24 + this.py * 0.1; c.save(); c.translate(x, y); c.rotate(-0.4); for (let i = 0; i < 260; i++) { const a = i * 0.11 + T * 0.03, r = i * 0.6, q = i % 2 ? Math.PI : 0; c.globalAlpha = 0.8 - i / 340; c.fillStyle = i % 3 ? '#e2c9ff' : '#ffd9a0'; c.fillRect(Math.cos(a + q) * r, Math.sin(a + q) * r * 0.42, 2.2, 2.2); } c.restore(); } }
    else for (let i = 0; i < 7; i++) { const v = 0.6 + hash(i, 4), x = ((hash(i, 3) * (this.W + 400) + T * 7 * v) % (this.W + 400)) - 200, y = hash(i, 5) * this.H; c.globalAlpha = 0.32; c.fillStyle = '#fff'; for (const [a, b, r] of [[0, 0, 34], [36, 7, 26], [-36, 8, 24], [68, 13, 15]]) { c.beginPath(); c.ellipse(x + a * v, y + b * v, r * v * 1.3, r * v * 0.62, 0, 0, 7); c.fill(); } c.globalAlpha = 1; }
    const [ox, oy] = this.origin(); c.translate(ox, oy); c.scale(z, z);
    const G = this.ground(s); c.drawImage(G.cv, -G.w / 2, -40, G.w, G.h);
    const p = painter(c), items = []; if (dt || !this.people.length) this.walkers(s, dt);
    for (const b of s.buildings) { if (this.ghost?.id === b.id) continue; const n = BUILDINGS[b.type].size; items.push([b.x + b.y + n, () => this.building(c, p, b, n, now, T)]); }
    for (const d of this.decor) items.push([d.x + d.y + 1, () => { if (s.age === 9) p.ball(d.x + 0.5, d.y + 0.5, 0.18, 0.1 + d.v * 0.6, E.tree, E.tree); else if (d.v < 0.035 || s.age === 8) p.rock(d.x + 0.5, d.y + 0.55, 0, 0.5 + d.v * 3, s.age === 8 ? E.tree : '#9a958c'); else p.tree(d.x + 0.5, d.y + 0.5, 0, 0.75 + d.v * 3, E.tree); }]);
    for (const w of this.people) { const x = w.x + (w.tx - w.x) * w.k + 0.5, y = w.y + (w.ty - w.y) * w.k + 0.5; items.push([x + y, () => { const [a, b] = iso(x, y), h = Math.abs(Math.sin(w.t)) * 1.5; c.fillStyle = 'rgba(0,0,0,.2)'; c.beginPath(); c.ellipse(a, b, 4, 2, 0, 0, 7); c.fill(); c.fillStyle = s.age === 8 ? '#eef2f6' : w.c; c.beginPath(); c.roundRect(a - 2.8, b - 9 - h, 5.6, 8, 2.4); c.fill(); c.fillStyle = s.age === 9 ? '#a9e5dc' : '#d9a27a'; c.beginPath(); c.arc(a, b - 11 - h, 2.6, 0, 7); c.fill(); }]); }
    items.sort((a, b) => a[0] - b[0]).forEach(i => i[1]());
    if (this.ghost) { const g = this.ghost, n = BUILDINGS[g.type].size, ok = this.ghostOk(), sp = buildingSprite(g.type, g.level); c.globalAlpha = 0.6; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) p.poly([[g.x + i, g.y + j, 0], [g.x + i + 1, g.y + j, 0], [g.x + i + 1, g.y + j + 1, 0], [g.x + i, g.y + j + 1, 0]], ok ? '#8fe08a' : '#ff6b5a', '#fff'); c.globalAlpha = 0.88; const [a, b] = iso(g.x, g.y); c.drawImage(sp.img, a - sp.ox, b - sp.oy, sp.w, sp.h); c.globalAlpha = 1; }
  }
  building(c, p, b, n, now, T) {
    const [x, y] = iso(b.x, b.y), [mx, my] = iso(b.x + n / 2, b.y + n / 2);
    if (this.selected === b.id && !this.ghost) p.poly([[b.x, b.y, 0], [b.x + n, b.y, 0], [b.x + n, b.y + n, 0], [b.x, b.y + n, 0]], 'rgba(255,255,255,.45)', '#fff');
    if (b.level) { const s = buildingSprite(b.type, b.level); c.drawImage(s.img, x - s.ox, y - s.oy, s.w, s.h); }
    if (b.up) {
      const k = Math.max(0, Math.min(1, (now - b.up.start) / (b.up.end - b.up.start))), h = n * 0.55;
      if (!b.level) { p.box(b.x + 0.15, b.y + 0.15, 0, n - 0.3, n - 0.3, 0.1, '#b08a5a'); p.box(b.x + 0.3, b.y + 0.3, 0.1, n - 0.6, n - 0.6, h * k + 0.02, '#cdb48c'); }
      for (const [i, j] of [[0.1, n - 0.1], [n / 2, n - 0.1], [n - 0.1, n - 0.1], [n - 0.1, n / 2], [n - 0.1, 0.1]]) p.line([b.x + i, b.y + j, 0], [b.x + i, b.y + j, h], '#7a5632', 2.4);
      for (const q of [h * 0.5, h]) { p.line([b.x + 0.1, b.y + n - 0.1, q], [b.x + n - 0.1, b.y + n - 0.1, q], '#a87a48', 2.4); p.line([b.x + n - 0.1, b.y + n - 0.1, q], [b.x + n - 0.1, b.y + 0.1, q], '#8d6338', 2.4); }
      const w = 26 + n * 9, by = my - n * 30 - 12; c.fillStyle = '#23272c'; c.beginPath(); c.roundRect(mx - w / 2 - 2, by - 2, w + 4, 10, 5); c.fill(); c.fillStyle = ERA[this.getState().age].accent; c.beginPath(); c.roundRect(mx - w / 2, by, Math.max(6, w * k), 6, 3); c.fill();
    }
    const era = Math.floor((b.level - 1) / 3); let sm = null; // bacalar
    if (b.level && b.type === 'merkez' && era === 0) sm = [1.75, 1.85, 1.1]; else if (b.type === 'malzeme' && era === 5) sm = [0.4, 0.3, 2.1]; else if (b.type === 'gida' && era === 5) sm = [1.5, 0.45, 1.5]; else if (b.type === 'ev' && (era === 3 || era === 5)) sm = [0.5, 0.4, era === 3 ? 1.4 : 1.95]; else if (b.type === 'malzeme' && era === 6) sm = [1.7, 0.85, 2];
    if (sm) { const [a, q] = iso(b.x + sm[0], b.y + sm[1], sm[2]); for (let i = 0; i < 4; i++) { const k = (T * 0.28 + i / 4 + b.id * 0.13) % 1; c.fillStyle = `rgba(${era >= 5 ? '205,200,195' : '240,236,228'},${0.42 * (1 - k)})`; c.beginPath(); c.arc(a + Math.sin(k * 5 + i) * 4 + k * 9, q - k * 34, 3 + k * 7, 0, 7); c.fill(); } }
  }
}
/** Giriş ekranı: aynı ada on çağdan geçer. */
export function introScene(canvas) {
  const mk = age => ({ age, buildings: [['merkez', 4, 4], ['ev', 1, 4], ['gida', 4, 1], ['arastirma', 8, 4], ['kisla', 4, 8], ['altin', 1, 7], ['malzeme', 8, 1], ['ev', 1, 1], ['savunma', 8, 8], ['savunma', 10, 10], ['komuta', 9, 7]].map(([type, x, y], id) => ({ id, type, x, y, level: age * 3 + 2, up: null })) });
  let s = mk(0); const city = new City(canvas, { getState: () => s, now: () => 0, onSelect() {}, onGhost() {} });
  city.zoom = Math.min(1.15, Math.max(0.5, innerWidth / 900)); city.py = -innerHeight * 0.2; canvas.style.pointerEvents = 'none';
  const timer = setInterval(() => { s = mk((s.age + 1) % 10); document.documentElement.style.setProperty('--cag', ERA[s.age].accent); }, 2600);
  return () => { clearInterval(timer); city.destroy(); };
}
export { drawUnit };
