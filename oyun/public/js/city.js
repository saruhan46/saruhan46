import { BUILDINGS } from '/shared/data.js';
import { fits, freeSpot, openLand, owns, landBlock, surKonur, kopruYon } from '/shared/rules.js';
import { EMP_IDS } from '/shared/imparatorluk.js';
import { BASLANGIC, BOLGELER, BOLGE, DUNYA, SIRA, arazi, bolgeNo, bolgeYeri, kurulur } from '/shared/harita.js';
import { ERA, TW, TH, ZH, iso, poly, img, ready, preload, eraImages, drawBuilding, drawProp, drawVillager, drawWall } from './art.js';
import { ayar, ayarDinle, kalite } from './ayar.js';

const hash = (x, y) => { let h = (x * 374761393 + y * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Yumuşak gürültü, 0..1. */
const puruz = (x, y) => { const i = Math.floor(x), j = Math.floor(y), s = t => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };
export const gezegen = age => Math.max(0, age - 7);
// Çağın havası: dünyanın üstüne çarpılan renk. Karanlık bölgenin rengi gezegene göre değişir.
const HAVA = ['#ffe8cc', '#fff0d2', null, '#edf1f6', '#fff0e6', '#cdc6be', null, '#6f9fb0', null, null], KARA = ['7,11,18', '14,8,8', '9,5,26'];
// Görünüm ayarı: günün saati. Çarpılan renk ve bina çevresindeki ışık gücü.
const ISIK = { gunduz: null, aksam: ['#f2b48c', 0.35], gece: ['#5b6aa6', 0.8] };
export const gunIsigi = () => { const h = new Date().getHours(); return ISIK[ayar.isik === 'saat' ? (h < 6 || h > 20 ? 'gece' : h > 17 || h < 8 ? 'aksam' : 'gunduz') : ayar.isik]; };
const still = matchMedia('(prefers-reduced-motion: reduce)');

export class City {
  /** opts: getState, now, onSelect(building|null), onGhost() */
  constructor(canvas, opts) {
    this.cv = canvas; this.c = canvas.getContext('2d'); Object.assign(this, opts);
    this.zoom = innerWidth < 820 ? 0.62 : 1; this.px = 0; this.py = 0; this.selected = null; this.ghost = null; this.people = [];
    this.pointers = new Map(); this.alive = true; this.sur = null; this.birak = ayarDinle(a => { if (a === 'kalite') this.resize(); });
    this.resize = this.resize.bind(this); addEventListener('resize', this.resize); this.resize(); this.bind();
    const loop = t => { if (!this.alive) return; if (t - (this.last ?? -99) > 32) { this.draw(t); this.last = t; } requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }
  /** Şehri ekrana sığdırıp ortalar. */
  fit() {
    const k = this.getState().buildings.flatMap(b => { const n = BUILDINGS[b.type].size, [x, y] = iso(b.x, b.y); return [[x - n * 32, y - n * 24], [x + n * 32, y + n * 32]]; }), X = k.map(p => p[0]), Y = k.map(p => p[1]), a = Math.min(...X), b = Math.max(...X), c = Math.min(...Y), d = Math.max(...Y), phone = this.W < 820;
    this.zoom = Math.max(0.5, Math.min(phone ? 0.8 : 1.15, phone ? this.W / (b - a) * 1.1 : Math.min((this.W - 320) / (b - a), (this.H - 230) / (d - c)))); this.look((a + b) / 2, (c + d) / 2);
  }
  /** Ekranın ortasını dünyadaki bir noktaya getirir. */
  look(x, y) { this.px = -x * this.zoom; this.py = -y * this.zoom; }
  destroy() { this.alive = false; this.birak(); removeEventListener('resize', this.resize); }
  resize() { this.dpr = Math.min(kalite().dpr, devicePixelRatio || 1); this.W = this.cv.clientWidth; this.H = this.cv.clientHeight; this.cv.width = this.W * this.dpr; this.cv.height = this.H * this.dpr; }
  origin() { return [this.W / 2 + this.px, this.H / 2 + this.py]; }
  toGrid(sx, sy) { const [ox, oy] = this.origin(), a = (sx - ox) / this.zoom / (TW / 2), b = (sy - oy) / this.zoom / (TH / 2); return [(a + b) / 2, (b - a) / 2]; }
  startGhost(type, id = null) {
    const s = this.getState(), n = BUILDINGS[type].size, b = s.buildings.find(o => o.id === id); let best = b ? [b.x, b.y] : null;
    best ??= freeSpot(s, type, ...this.toGrid(this.W / 2, this.H / 2));
    if (!best) return false;
    this.land = null; this.ghost = { type, id, x: best[0], y: best[1], level: b?.level ?? s.age * 3 + 1 }; return true;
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
    const zoomAt = (k, x, y) => { const [gx, gy] = this.toGrid(x, y); this.zoom = Math.max(0.3, Math.min(2, this.zoom * k)); const [ox, oy] = this.origin(), [ix, iy] = iso(gx, gy); this.px += x - (ox + ix * this.zoom); this.py += y - (oy + iy * this.zoom); this.clamp(); };
    this.zoomBy = k => zoomAt(k, this.W / 2, this.H / 2);
    const moveGhost = p => { const g = this.ghost, n = BUILDINGS[g.type].size, m = DUNYA - n, [x, y] = this.toGrid(...p); g.x = Math.max(0, Math.min(m, Math.round(x - n / 2))); g.y = Math.max(0, Math.min(m, Math.round(y - n / 2))); this.onGhost(); };
    const karo = p => this.toGrid(...p).map(Math.floor);
    cv.addEventListener('pointerdown', e => {
      cv.setPointerCapture(e.pointerId); this.pointers.set(e.pointerId, at(e)); moved = 0; pinch = 0;
      if (this.sur) { if (this.pointers.size === 1) { this.sur.bas = karo(at(e)); this.surYolu(this.sur.bas); } else { this.sur.bas = null; this.sur.yol = []; this.onSur?.(); } return; }
      if (this.ghost && this.pointers.size === 1) { const [x, y] = this.toGrid(...at(e)), g = this.ghost, n = BUILDINGS[g.type].size; drag = x > g.x - 0.6 && x < g.x + n + 0.6 && y > g.y - 0.6 && y < g.y + n + 0.6; } else drag = false;
    });
    cv.addEventListener('pointermove', e => {
      const old = this.pointers.get(e.pointerId), p = at(e);
      if (!old) { if (this.ghost && e.pointerType === 'mouse') moveGhost(p); return; }
      this.pointers.set(e.pointerId, p); moved += Math.hypot(p[0] - old[0], p[1] - old[1]);
      if (this.pointers.size === 2) { const [a, b] = [...this.pointers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoomAt(d / pinch, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pinch = d; moved = 99; }
      else if (this.sur) { if (this.sur.bas) this.surYolu(karo(p)); } else if (drag) moveGhost(p); else if (moved > 6) { this.px += p[0] - old[0]; this.py += p[1] - old[1]; this.clamp(); }
    });
    const up = e => { const had = this.pointers.delete(e.pointerId); if (this.sur) { const y = this.sur.yol; this.sur.bas = null; if (had && e.type !== 'pointercancel' && y.length) this.onSurBitti(y); else { this.sur.yol = []; this.onSur?.(); } return; } if (!had || e.type === 'pointercancel' || moved > 6) return; if (this.ghost) moveGhost(at(e)); else { const l = this.hitLand(...at(e)); if (l != null) { this.land = l; this.selected = null; this.onLand(l); return; } this.land = null; const b = this.hit(...at(e)); this.selected = b?.id ?? null; this.onSelect(b ?? null); } };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', e => { e.preventDefault(); zoomAt(Math.exp(-e.deltaY * 0.0014), e.offsetX, e.offsetY); }, { passive: false });
  }
  /** Duvar döşeme kipi; tip: cit, sur, kapi, sil ya da null (kapat). */
  surKipi(tip) { this.sur = tip ? { tip, bas: null, yol: [] } : null; this.ghost = null; this.selected = null; this.land = null; }
  /** Başlanan karodan parmağın altına köşeli bir hat çizer. */
  surYolu([x, y]) {
    const s = this.getState(), [a, b] = this.sur.bas, out = [], ekle = (i, j) => { if (out.length < 80 && !out.some(p => p[0] === i && p[1] === j)) out.push([i, j]); }, dx = Math.sign(x - a), dy = Math.sign(y - b);
    if (this.sur.tip === 'kapi') ekle(x, y); else if (Math.abs(x - a) >= Math.abs(y - b)) { for (let i = a; i !== x + dx; i += dx || 1) { ekle(i, b); if (!dx) break; } for (let j = b; j !== y + dy; j += dy || 1) { ekle(x, j); if (!dy) break; } }
    else { for (let j = b; j !== y + dy; j += dy || 1) { ekle(a, j); if (!dy) break; } for (let i = a; i !== x + dx; i += dx || 1) { ekle(i, y); if (!dx) break; } }
    this.sur.yol = out.filter(([i, j]) => this.sur.tip === 'sil' ? s.surlar[`${i},${j}`] : surKonur(s, i, j, this.sur.tip) && s.surlar[`${i},${j}`] !== this.sur.tip); this.onSur?.();
  }
  /** Duvar parçalarını çizim sırasına ekler. */
  duvar(c, s, items) {
    const G = s.surlar, e = s.age, tip = (x, y) => G[`${x},${y}`];
    for (const k in G) {
      const [x, y] = k.split(',').map(Number), t = G[k], [X, Y] = iso(x + 0.5, y + 0.5), sx = tip(x + 1, y), sy = tip(x, y + 1), kara = o => o && o !== 'kopru', h = t === 'cit' ? 'c' : 's';
      if (t === 'kopru') { const yon = kopruYon(s, x, y); items.push([x + y + 0.4, () => drawWall(c, `kop${yon}${e}`, X, Y)]); continue; }
      if (t === 'kapi') { const yon = (kara(tip(x, y - 1)) ? 1 : 0) + (kara(sy) ? 1 : 0) > (kara(tip(x - 1, y)) ? 1 : 0) + (kara(sx) ? 1 : 0) ? 'y' : 'x'; items.push([x + y + 1, () => drawWall(c, `k${yon}${e}`, X, Y)]); } else items.push([x + y + 1, () => drawWall(c, `${h}d${e}`, X, Y)]);
      for (const [o, yon] of [[sx, 'x'], [sy, 'y']]) { if (!kara(o) || (o === 'kapi' && t === 'kapi')) continue; const m = (t === 'cit' || o === 'cit') ? 'c' : 's', yarim = t === 'kapi' ? 2 : o === 'kapi' ? 1 : 0; items.push([x + y + 1.5, () => drawWall(c, `${m}${yon}${e}`, X, Y, 1, yarim)]); }
    }
  }
  clamp() { const k = this.acik; if (!k) return; const z = this.zoom; this.px = -Math.max(k[0], Math.min(k[1], -this.px / z)) * z; this.py = -Math.max(k[2], Math.min(k[3], -this.py / z)) * z; }
  /** Açılabilir bölgelerin işaret yerleri (dünya pikseli). */
  marks(s) { const key = s.toprak.join(); if (this.mKey !== key) { this.mKey = key; this.mk = openLand(s).map(b => { let n = 0, X = 0, Y = 0; this.kareler(b, (x, y) => { n++; X += x + 0.5; Y += y + 0.5; }); return { b, p: iso(X / n + hash(b, 3) * 2 - 1, Y / n + hash(b, 8) * 2 - 1) }; }); } return this.mk; }
  kareler(b, f) { const [x0, y0] = bolgeYeri(b); for (let y = y0; y < y0 + BOLGE; y++) for (let x = x0; x < x0 + BOLGE; x++) if (kurulur(x, y)) f(x, y); }
  /** Bölgeyi seçip görünür yere getirir (telefonda panelin üstüne). */
  showLand(b) { const m = this.marks(this.getState()).find(k => k.b === b); if (!m) return false; this.land = b; this.look(m.p[0], m.p[1] + (this.W < 820 ? this.H * 0.29 / this.zoom : 0)); return true; }
  hitLand(sx, sy) { if (!this.onLand) return null; const [ox, oy] = this.origin(), z = this.zoom; let best = null, d = 26; for (const { b, p } of this.marks(this.getState())) { const q = Math.hypot(ox + p[0] * z - sx, oy + p[1] * z - sy); if (q < d) { d = q; best = b; } } if (best != null) return best; const [x, y] = this.toGrid(sx, sy), b = bolgeNo(Math.floor(x), Math.floor(y)); return this.mk.some(m => m.b === b) ? b : null; }

  /** Karanlık: açık toprağa uzaklığa göre koyulaşan, kenarı girintili örtü. Toprak açılınca yeniden hesaplanır. */
  fog(s, t) {
    const key = s.age + '|' + s.toprak.join(); if (this.fKey === key) return this.sis;
    const N = DUNYA * 4, ilk = !this.fKey, lit = new Set([...BASLANGIC, ...s.toprak]); this.fKey = key;
    // Yerleşilemeyen komşular (deniz, dağ) kendiliğinden görünür.
    for (let k = 0; k < 2; k++) for (const b of [...lit]) { const i = b / SIRA | 0, j = b % SIRA; for (let a = -1; a < 2; a++) for (let c = -1; c < 2; c++) { const n = (i + a) * SIRA + j + c; if (i + a >= 0 && j + c >= 0 && i + a < SIRA && j + c < SIRA && !BOLGELER[n]) lit.add(n); } }
    const D = new Float32Array(N * N).fill(1e4), k = [1e9, -1e9, 1e9, -1e9];
    for (const b of lit) { const [x0, y0] = bolgeYeri(b); for (let y = y0 * 4; y < (y0 + BOLGE) * 4; y++) D.fill(0, y * N + x0 * 4, y * N + (x0 + BOLGE) * 4); for (const [x, y] of [[0, 0], [6, 0], [0, 6], [6, 6]]) { const [a, c] = iso(x0 + x, y0 + y); k[0] = Math.min(k[0], a); k[1] = Math.max(k[1], a); k[2] = Math.min(k[2], c); k[3] = Math.max(k[3], c); } }
    this.acik = k;
    for (let y = 1; y < N; y++) for (let x = 1; x < N - 1; x++) { const i = y * N + x; D[i] = Math.min(D[i], D[i - 1] + 0.25, D[i - N] + 0.25, D[i - N - 1] + 0.354, D[i - N + 1] + 0.354); }
    for (let y = N - 2; y >= 0; y--) for (let x = N - 2; x > 0; x--) { const i = y * N + x; D[i] = Math.min(D[i], D[i + 1] + 0.25, D[i + N] + 0.25, D[i + N + 1] + 0.354, D[i + N - 1] + 0.354); }
    const cv = document.createElement('canvas'); cv.width = cv.height = N; const c = cv.getContext('2d'), im = c.createImageData(N, N), [R, G, B] = KARA[gezegen(s.age)].split(',').map(Number);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, d = D[i]; let a = 0.94;
      if (d < 34) { const u = Math.max(0, d + (puruz(x / 14, y / 14) - 0.5) * 3.4 + (puruz(x / 5, y / 5) - 0.5) * 1.3 - 0.6), e = 1 - Math.exp(-u / 8.5); a = d ? Math.min(0.94, e * 1.02) : Math.min(0.94, e * 0.5); }
      const ke = Math.max(0, Math.min(1, (Math.min(x, y, N - 1 - x, N - 1 - y) / 4 - 2 - 2.5 * puruz(x / 14, y / 14)) / 9)); a = 1 - (1 - a) * ke * ke * (3 - 2 * ke); // dünyanın ucu görünmez
      im.data[i * 4] = R; im.data[i * 4 + 1] = G; im.data[i * 4 + 2] = B; im.data[i * 4 + 3] = a * 255;
    }
    c.putImageData(im, 0, 0); this.uzak = (x, y) => D[Math.floor(y * 4) * N + Math.floor(x * 4)]; if (!ilk && !still.matches) { this.sisEski = this.sis; this.sisT = t; } this.gKey = null; return this.sis = cv;
  }
  /** Şehrin zemini: temeller, yollar ve ağaçların yeri. Yerleşim değişince bir kez çizilir. */
  ground(s) {
    const T = img(`doku/yol${s.age}`), ok = ready(T), key = ok + '|' + s.age + '|' + s.toprak.length + '|' + s.buildings.map(b => `${b.type}${b.x},${b.y}`).join(';') + '|' + Object.keys(s.surlar ?? {}).map(k => k + s.surlar[k][0]).join(); if (this.gKey === key) return this.gImg; this.gKey = key;
    const used = new Set(); this.used = used; const anah = (x, y) => x * 1000 + y, gecit = this.gecit = new Set(), bos = (x, y) => gecit.has(anah(x, y)) || kurulur(x, y) && owns(s, bolgeNo(x, y)) && !used.has(anah(x, y)); const duvar = new Set();
    for (const k in s.surlar) { const [x, y] = k.split(',').map(Number); if (s.surlar[k] === 'kopru') { gecit.add(anah(x, y)); continue; } duvar.add(anah(x, y)); if (s.surlar[k] !== 'kapi') used.add(anah(x, y)); }
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) used.add(anah(b.x + i, b.y + j)); }
    // Yollar: her binanın önünden var olan yola en kısa yürüyüş.
    const m = s.buildings.find(b => b.type === 'merkez'), road = new Set(); this.road = road; const cevre = b => { const n = BUILDINGS[b.type].size, o = []; for (let i = 0; i < n; i++) o.push([b.x + i, b.y + n], [b.x + n, b.y + i], [b.x + i, b.y - 1], [b.x - 1, b.y + i]); return o.filter(p => bos(...p)); }, kapi = [];
    for (const [x, y] of cevre(m)) if (y === m.y + 3 || x === m.x + 3) road.add(anah(x, y));
    for (const b of [...s.buildings].sort((p, q) => Math.hypot(p.x - m.x, p.y - m.y) - Math.hypot(q.x - m.x, q.y - m.y))) {
      if (b === m) continue; const n = BUILDINGS[b.type].size, bas = cevre(b).slice(0, n * 2), geldi = new Map(bas.map(p => [anah(...p), null])), q = [...bas]; let son = null;
      for (let i = 0; i < q.length && i < 1500; i++) { const [x, y] = q[i], k = anah(x, y); if (road.has(k)) { son = k; break; } for (const [a, c] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { const z = anah(x + a, y + c); if (!geldi.has(z) && bos(x + a, y + c)) { geldi.set(z, k); q.push([x + a, y + c]); } } }
      if (son == null) continue; let k = son; while (geldi.get(k) != null) { road.add(k); k = geldi.get(k); } road.add(k);
      const x = Math.floor(k / 1000), y = k % 1000; kapi.push([x, y, x < b.x ? 1 : x >= b.x + n ? -1 : 0, y < b.y ? 1 : y >= b.y + n ? -1 : 0]);
    }
    const kx = [...road, ...used].map(k => [Math.floor(k / 1000), k % 1000]), P = kx.map(p => iso(...p)), X0 = Math.min(...P.map(p => p[0])) - 80, X1 = Math.max(...P.map(p => p[0])) + 80, Y0 = Math.min(...P.map(p => p[1])) - 50, Y1 = Math.max(...P.map(p => p[1])) + 80, w = X1 - X0, h = Y1 - Y0, q = Math.min(1.75, 3600 / Math.max(w, h));
    const cv = document.createElement('canvas'); cv.width = w * q; cv.height = h * q; const c = cv.getContext('2d'); c.setTransform(32 * q, 16 * q, -32 * q, 16 * q, -X0 * q, -Y0 * q); c.lineCap = c.lineJoin = 'round';
    let tas = '#a08a68'; if (ok) { tas = c.createPattern(T, 'repeat'); tas.setTransform(new DOMMatrix([1 / 128, 0, 0, 1 / 128, 0, 0])); }
    const yol = new Path2D();
    for (const k of road) {
      if (gecit.has(k)) continue;
      const x = Math.floor(k / 1000), y = k % 1000, sal = (a, b) => [a + (hash(a * 7, b * 3) - 0.5) * 0.3, b + (hash(a * 5, b * 9) - 0.5) * 0.3], M = sal(x + 0.5, y + 0.5), kom = [[1, 0], [0, 1], [-1, 0], [0, -1]].filter(([a, b]) => road.has(anah(x + a, y + b))).map(([a, b]) => { const K = sal(x + a + 0.5, y + b + 0.5); return [(M[0] + K[0]) / 2, (M[1] + K[1]) / 2]; });
      for (const [gx, gy, a, b] of kapi) if (gx === x && gy === y) kom.push([x + 0.5 + a * 0.75, y + 0.5 + b * 0.75]);
      if (kom.length === 1) { yol.moveTo(...M); yol.lineTo(...kom[0]); } for (let i = 0; i < kom.length; i++) for (let j = i + 1; j < kom.length; j++) { yol.moveTo(...kom[i]); yol.quadraticCurveTo(...M, ...kom[j]); }
    }
    const koyu = s.age > 6 ? '10,10,26' : '60,44,26';
    for (const [W, a] of [[0.98, 0.10], [0.84, 0.16], [0.72, 0.26]]) { c.strokeStyle = `rgba(${koyu},${a})`; c.lineWidth = W; c.stroke(yol); }
    c.strokeStyle = tas; for (const [W, a] of [[0.66, 0.45], [0.58, 0.7], [0.5, 1]]) { c.globalAlpha = a; c.lineWidth = W; c.stroke(yol); } c.globalAlpha = 1;
    for (const b of s.buildings) { const n = BUILDINGS[b.type].size, kutu = (e, r) => { c.beginPath(); c.roundRect(b.x + e, b.y + e, n - 2 * e, n - 2 * e, r); c.fill(); }; c.fillStyle = `rgba(${koyu},.13)`; for (const e of [-0.16, -0.1, -0.03]) kutu(e, 0.6); c.fillStyle = tas; for (const [e, a] of [[0.0, 0.3], [0.06, 0.45], [0.12, 0.7]]) { c.globalAlpha = a; kutu(e, 0.5); } c.globalAlpha = 1; }
    // Ağaç ve kayalar: ormanda sık, ovada seyrek, çölde az.
    this.decor = []; const g = gezegen(s.age), sik = { a: [0.8, 0.13, 0.34][g], o: 0.07, c: 0.03, k: 0.02 };
    for (let y = 1; y < DUNYA - 1; y++) for (let x = 1; x < DUNYA - 1; x++) {
      const a = arazi(x, y), k = anah(x, y); if (!sik[a] || used.has(k) || duvar.has(k) || road.has(k) || this.uzak(x, y) > 18) continue; let yak = 0; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) yak += used.has(anah(x + i, y + j)); const koru = a === 'o' && puruz(x / 5 + 40, y / 5) > 0.68 ? 0.4 : 0;
      for (let n = 0; n < (a === 'a' && !g ? 2 : 1); n++) { if (hash(x + 31 + n * 57, y + 17) > (sik[a] + koru) * (yak ? 0.3 : 1)) continue; const t = hash(x + 5 + n * 13, y + 91), kaya = a === 'c' ? 0.55 : a === 'k' ? 0.6 : 0.09, era = a === 'c' && !g ? 1 : s.age, v = a === 'c' && !g ? 0 : t * 977 % 3 | 0; this.decor.push({ x: x + 0.15 + 0.7 * hash(x + n * 71, y + 40), y: y + 0.15 + 0.7 * hash(x + 40, y + n * 29), ad: t < kaya ? `kaya${era}${t * 50 % 2 | 0}` : `agac${era}${v}`, k: 0.74 + 0.4 * hash(x + 8 + n, y + 3) }); }
    }
    for (const d of this.decor) d.p = iso(d.x, d.y); this.gImg = { cv, x: X0, y: Y0, w, h }; return this.gImg;
  }
  walkers(s, dt) {
    const want = Math.min(26, 4 + s.buildings.length / 2 | 0), yol = [...this.road], free = (x, y) => this.gecit.has(x * 1000 + y) || kurulur(x, y) && owns(s, bolgeNo(x, y)) && !this.used.has(x * 1000 + y);
    while (this.people.length > want) this.people.pop();
    for (let i = 0; yol.length && this.people.length < want && i < 40; i++) { const k = yol[Math.random() * yol.length | 0], x = Math.floor(k / 1000), y = k % 1000; if (free(x, y)) this.people.push({ x, y, tx: x, ty: y, k: 1, t: Math.random() * 9, kadin: Math.random() * 2 | 0 }); }
    for (const w of this.people) { w.t += dt * 7; w.k += dt * 0.75; if (w.k >= 1) { w.x = w.tx; w.y = w.ty; w.k = 0; const o = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [w.x + a, w.y + b]).filter(([a, b]) => free(a, b)); if (!free(w.x, w.y) && !o.length) { this.people.splice(this.people.indexOf(w), 1); break; } const r = o.filter(([a, b]) => this.road.has(a * 1000 + b)); const n = (r.length && Math.random() < 0.8 ? r : o); if (n.length) [w.tx, w.ty] = n[Math.random() * n.length | 0]; } }
  }
  draw(t) {
    const s = this.getState(); if (!s || !this.W) return; const c = this.c, z = this.zoom, now = this.now(), dt = still.matches ? 0 : Math.min(0.1, (t - (this.last ?? t)) / 1000), T = still.matches ? 0 : t / 1000;
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    const sis = this.fog(s, t); this.world(c, s, T, z); const [ox, oy] = this.origin(); c.translate(ox, oy); c.scale(z, z);
    const G = this.ground(s); c.drawImage(G.cv, G.x, G.y, G.w, G.h);
    const items = [], gor = ([x, y], m) => { const a = ox + x * z, b = oy + y * z; return a > -m && b > -m * 0.4 && a < this.W + m && b < this.H + m; }; if (dt || !this.people.length) this.walkers(s, dt);
    for (const b of s.buildings) { if (this.ghost?.id === b.id) continue; const n = BUILDINGS[b.type].size; items.push([b.x + b.y + n, () => this.building(c, b, n, now, T)]); }
    this.duvar(c, s, items); for (const d of this.decor) if (gor(d.p, 90 * z)) items.push([d.x + d.y, () => drawProp(c, d.ad, ...d.p, d.k)]);
    for (const w of this.people) { const dx = w.tx - w.x, dy = w.ty - w.y, x = w.x + dx * w.k + 0.5, y = w.y + dy * w.k + 0.5; items.push([x + y, () => { let [a, b] = iso(x, y); if (this.gecit.has(Math.floor(x) * 1000 + Math.floor(y))) b -= 6; drawVillager(c, s.age, w.kadin, dx > 0 ? 0 : dy > 0 ? 1 : dx < 0 ? 2 : 3, Math.floor(w.t / 2.2) % 2, a, b); }]); }
    items.sort((a, b) => a[0] - b[0]).forEach(i => i[1]()); this.gunes(c, s, ox, oy, z);
    if (ayar.bulut) this.clouds(c, s, T, z, ox, oy); this.dark(c, s, sis, t, ox, oy, z);
    if (this.sur) for (const [x, y] of this.sur.yol) poly(c, [[x + 0.06, y + 0.06], [x + 0.94, y + 0.06], [x + 0.94, y + 0.94], [x + 0.06, y + 0.94]], this.sur.tip === 'sil' ? 'rgba(255,107,90,.55)' : 'rgba(143,224,138,.55)', '#fff');
    if (this.ghost) for (let y = this.ghost.y - 7; y < this.ghost.y + 9; y++) for (let x = this.ghost.x - 7; x < this.ghost.x + 9; x++) if (kurulur(x, y) && owns(s, bolgeNo(x, y)) && !this.used.has(x * 1000 + y)) { c.globalAlpha = Math.max(0, 0.3 - Math.hypot(x - this.ghost.x, y - this.ghost.y) * 0.035); poly(c, [[x + 0.04, y + 0.04], [x + 0.96, y + 0.04], [x + 0.96, y + 0.96], [x + 0.04, y + 0.96]], null, '#fff'); c.globalAlpha = 1; }
    if (!this.ghost && !this.sur && this.onLand) this.plaka(c, s, ox, oy, z);
    if (this.ghost) { const g = this.ghost, n = BUILDINGS[g.type].size, ok = this.ghostOk(); c.globalAlpha = 0.6; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) poly(c, [[g.x + i, g.y + j, 0], [g.x + i + 1, g.y + j, 0], [g.x + i + 1, g.y + j + 1, 0], [g.x + i, g.y + j + 1, 0]], ok ? '#8fe08a' : '#ff6b5a', '#fff'); c.globalAlpha = 0.88; drawBuilding(c, g.type, g.level, ...iso(g.x, g.y), 1, s.imp); c.globalAlpha = 1; }
  }
  /** Dünya görseli (görünen parçaları), üstünde akan su ve çağın havası. */
  world(c, s, T, z) {
    const g = gezegen(s.age), [ox, oy] = this.origin(); c.fillStyle = `rgb(${KARA[g]})`; c.fillRect(0, 0, this.W, this.H);
    for (let j = 0; j < 4; j++) for (let i = 0; i < 8; i++) { const x = ox + (i - 4) * 1024 * z, y = oy + j * 1024 * z, w = 1024 * z; if (x > this.W || y > this.H || x + w < 0 || y + w < 0) continue; const m = img(`dunya/${g}-${i}-${j}`); if (ready(m)) c.drawImage(m, x, y, w + 0.6, w + 0.6); }
    const su = img('doku/su2'), ms = img('dunya/su');
    if (!g && ayar.kalite !== 'dusuk' && ready(su) && ready(ms)) {
      const k = 0.5, W = Math.ceil(this.W * k), H = Math.ceil(this.H * k), o = this.suCv ??= document.createElement('canvas'); if (o.width !== W || o.height !== H) { o.width = W; o.height = H; } const d = o.getContext('2d'); d.setTransform(1, 0, 0, 1, 0, 0); d.globalCompositeOperation = 'copy'; const p = this.suDesen ??= d.createPattern(su, 'repeat'), kat = (b, x, y) => { p.setTransform(new DOMMatrix([b * z * k, 0, 0, b * z * k * 0.8, (ox + x * z) * k, (oy + y * z) * k])); d.fillStyle = p; d.fillRect(0, 0, W, H); };
      kat(0.62, T * 7, T * 3.4); d.globalCompositeOperation = 'source-over'; d.globalAlpha = 0.5; kat(0.9, -T * 4.8, T * 4.2); d.globalAlpha = 1; d.globalCompositeOperation = 'destination-in'; d.drawImage(ms, (ox - 4096 * z) * k, oy * k, 8192 * z * k, 4096 * z * k); c.globalAlpha = 0.42; c.drawImage(o, 0, 0, this.W, this.H); c.globalAlpha = 1;
    }
    if (HAVA[s.age]) { c.globalCompositeOperation = 'multiply'; c.fillStyle = HAVA[s.age]; c.fillRect(0, 0, this.W, this.H); c.globalCompositeOperation = 'source-over'; }
  }
  /** Akşam ve gece: sahneye renk çarpar, binaların çevresine sıcak ışık bırakır. */
  gunes(c, s, ox, oy, z) {
    const I = gunIsigi(); if (!I) return; c.save(); c.globalCompositeOperation = 'multiply'; c.fillStyle = I[0]; c.fillRect(-ox / z, -oy / z, this.W / z, this.H / z); c.globalCompositeOperation = 'color-dodge';
    for (const b of s.buildings) { if (!b.level) continue; const n = BUILDINGS[b.type].size, [x, y] = iso(b.x + n * 0.62, b.y + n * 0.62), R = n * 30, q = c.createRadialGradient(x, y - 10, 0, x, y - 10, R), renk = s.age < 7 ? '255,168,84' : '96,170,255'; q.addColorStop(0, `rgba(${renk},${0.62 * I[1]})`); q.addColorStop(1, `rgba(${renk},0)`); c.fillStyle = q; c.fillRect(x - R, y - 10 - R, R * 2, R * 2); } c.restore();
  }
  clouds(c, s, T, z, ox, oy) {
    if (s.age > 7) return; c.save(); c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    for (let n = 0; n < 4; n++) { const b = img(`doku/bulut${n % 3}`), v = (0.9 + 0.7 * hash(n, 4)) * z, w = 520 * v, h = w / 2, en = this.W + w, boy = this.H + h * 2; if (!ready(b)) continue; const x = (((hash(n, 3) * en + T * 7 * z + ox) % en) + en) % en - w, y = (((hash(n, 5) * boy + oy) % boy) + boy) % boy - h * 1.5; c.globalAlpha = (s.age === 7 ? 0.08 : 0.26) * (gunIsigi()?.[1] > 0.5 ? 0.35 : 1); c.drawImage(b, x, y, w, h); } c.restore();
  }
  /** Açılmamış toprakların karanlığı; yeni bölge açılınca eskisi yavaşça silinir. */
  dark(c, s, sis, t, ox, oy, z) {
    const ort = (i, a) => { c.save(); c.globalAlpha = a; c.transform(8, 4, -8, 4, 0, 0); c.imageSmoothingEnabled = true; c.drawImage(i, 0, 0); c.restore(); }, k = this.sisEski ? Math.min(1, (t - this.sisT) / 1600) : 1;
    ort(sis, 1); if (k < 1) ort(this.sisEski, 1 - k); else this.sisEski = null;
    const N = DUNYA, u = -ox / z, v = -oy / z; c.beginPath(); c.rect(u, v, this.W / z, this.H / z); for (const [i, p] of [[0.6, 0.6], [N - 0.6, 0.6], [N - 0.6, N - 0.6], [0.6, N - 0.6]].entries()) i ? c.lineTo(...iso(...p)) : c.moveTo(...iso(...p)); c.closePath(); c.fillStyle = `rgb(${KARA[gezegen(s.age)]})`; c.fill('evenodd');
  }
  /** Açılabilir bölgelerin artı işaretleri ve seçili bölgenin alanı. */
  plaka(c, s, ox, oy, z) {
    const E = ERA[s.age].accent, kapali = landBlock(s), M = this.marks(s); if (this.land != null && !M.some(m => m.b === this.land)) this.land = null;
    if (this.land != null) { c.globalAlpha = 0.3; c.beginPath(); this.kareler(this.land, (x, y) => { [[0, 0], [1, 0], [1, 1], [0, 1]].forEach(([i, j], n) => c[n ? 'lineTo' : 'moveTo'](...iso(x + i, y + j))); c.closePath(); }); c.fillStyle = E; c.shadowColor = E; c.shadowBlur = 24; c.fill(); c.shadowBlur = 0; c.globalAlpha = 1; }
    for (const { b, p } of M) { const r = (b === this.land ? 17 : 13) / z; c.globalAlpha = kapali && b !== this.land ? 0.4 : 0.92; c.beginPath(); c.arc(p[0], p[1], r, 0, 7); c.fillStyle = '#23272c'; c.fill(); c.lineWidth = 2 / z; c.strokeStyle = E; c.stroke(); c.beginPath(); c.moveTo(p[0] - r * 0.45, p[1]); c.lineTo(p[0] + r * 0.45, p[1]); c.moveTo(p[0], p[1] - r * 0.45); c.lineTo(p[0], p[1] + r * 0.45); c.lineWidth = 2.6 / z; c.stroke(); } c.globalAlpha = 1;
  }
  building(c, b, n, now, T) {
    const [x, y] = iso(b.x, b.y), [mx, my] = iso(b.x + n / 2, b.y + n / 2);
    if (this.selected === b.id && !this.ghost) poly(c, [[b.x, b.y, 0], [b.x + n, b.y, 0], [b.x + n, b.y + n, 0], [b.x, b.y + n, 0]], 'rgba(255,255,255,.4)', '#fff');
    if (b.level) drawBuilding(c, b.type, b.level, x, y, 1, this.getState().imp);
    if (b.up) {
      const k = Math.max(0, Math.min(1, (now - b.up.start) / (b.up.end - b.up.start))); drawProp(c, `${b.level ? 'iskele' : 'temel'}${this.getState().age}${n}`, x, y);
      const w = 26 + n * 9, by = my - n * 30 - 12; c.fillStyle = '#23272c'; c.beginPath(); c.roundRect(mx - w / 2 - 2, by - 2, w + 4, 10, 5); c.fill(); c.fillStyle = ERA[this.getState().age].accent; c.beginPath(); c.roundRect(mx - w / 2, by, Math.max(6, w * k), 6, 3); c.fill();
    }
  }
}
/** Giriş ekranı: aynı şehir on çağdan geçer. */
export function introScene(canvas) {
  let tur = Math.random() * 6 | 0; const mk = age => ({ age, imp: EMP_IDS[tur % 6], toprak: [], surlar: {}, buildings: [['merkez', 4, 4], ['ev', 1, 4], ['gida', 4, 1], ['arastirma', 8, 4], ['kisla', 4, 8], ['altin', 1, 7], ['malzeme', 8, 1], ['ev', 1, 1], ['savunma', 8, 8], ['savunma', 11, 11], ['komuta', 9, 8], ['sosyal', 11, 1]].map(([type, x, y], id) => ({ id, type, x: x + 58, y: y + 58, level: age * 3 + 2, up: null })) });
  let s = mk(0); preload(eraImages(1, s.imp)); const city = new City(canvas, { getState: () => s, now: () => 0, onSelect() {}, onGhost() {} });
  city.zoom = Math.min(1.15, Math.max(0.5, innerWidth / 900)); city.look(0, 2090 + innerHeight * 0.2 / city.zoom); canvas.style.pointerEvents = 'none';
  const timer = setInterval(() => { if (s.age === 9) tur++; s = mk((s.age + 1) % 10); preload(eraImages((s.age + 1) % 10, s.age === 9 ? EMP_IDS[(tur + 1) % 6] : s.imp)); document.documentElement.style.setProperty('--cag', ERA[s.age].accent); }, 2600);
  return () => { clearInterval(timer); city.destroy(); };
}
