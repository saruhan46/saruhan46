// Bütün görseller burada kodla çizilir; oyunda hiç resim dosyası yoktur.
import { BUILDINGS } from '/shared/data.js';
import { eraOf } from '/shared/rules.js';

export const TW = 64, TH = 32, ZH = 34;
export const iso = (x, y, z = 0) => [(x - y) * TW / 2, (x + y) * TH / 2 - z * ZH];

export const ERA = [
  { accent: '#ee9a4a', sky: ['#f3c98b', '#d98f5c'], ground: ['#a8ab5c', '#9fa255'], cliff: ['#8a6440', '#6e4d30'], tree: '#6c8a3c' },
  { accent: '#e6ad45', sky: ['#f6dfa6', '#dba860'], ground: ['#c2b06a', '#b9a660'], cliff: ['#a3784a', '#805a35'], tree: '#7f9a45' },
  { accent: '#ec7f66', sky: ['#bfe0ea', '#7fb6cf'], ground: ['#9dba6a', '#94b161'], cliff: ['#a58a68', '#85694b'], tree: '#64894a' },
  { accent: '#7fb0ea', sky: ['#a9cbe0', '#6a93b5'], ground: ['#7fa95a', '#76a052'], cliff: ['#7d7468', '#5f574d'], tree: '#3f7242' },
  { accent: '#e88fb4', sky: ['#ffd9b8', '#e7988a'], ground: ['#94b765', '#8bae5c'], cliff: ['#a07652', '#7f5a3d'], tree: '#4f8a4a' },
  { accent: '#e0a070', sky: ['#cfc4b4', '#8d8a8c'], ground: ['#8c9a62', '#84915b'], cliff: ['#6f5f55', '#54473f'], tree: '#55733f' },
  { accent: '#8ecb78', sky: ['#bfe6f5', '#6fb4dc'], ground: ['#86b56a', '#7dac61'], cliff: ['#8b8d8c', '#6b6d6d'], tree: '#46854a' },
  { accent: '#45d6c2', sky: ['#274a66', '#122438'], ground: ['#4f8f7c', '#488673'], cliff: ['#3b5563', '#2a3e4a'], tree: '#3fb08a' },
  { accent: '#a3c4ff', sky: ['#1c2340', '#0a0d1c'], ground: ['#b58a72', '#ab8069'], cliff: ['#7d5748', '#5e3f34'], tree: '#8c6656' },
  { accent: '#c7a2ff', sky: ['#33185c', '#0d0620'], ground: ['#5b4f94', '#54488a'], cliff: ['#3c3070', '#2a2054'], tree: '#c06ad0' },
];

export function shade(hex, k) {
  const n = parseInt(hex.slice(1), 16), f = c => Math.max(0, Math.min(255, Math.round(k < 0 ? c * (1 + k) : c + (255 - c) * k)));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}

class Painter {
  constructor(ctx) { this.c = ctx; }
  poly(pts, fill, stroke) {
    const c = this.c; c.beginPath();
    pts.forEach((p, i) => { const [a, b] = iso(...p); i ? c.lineTo(a, b) : c.moveTo(a, b); });
    c.closePath(); c.fillStyle = fill; c.fill();
    c.strokeStyle = stroke ?? fill; c.lineWidth = 0.7; c.stroke();
  }
  box(x, y, z, w, d, h, col, top) {
    const X = x + w, Y = y + d, Z = z + h;
    this.poly([[x, Y, z], [X, Y, z], [X, Y, Z], [x, Y, Z]], shade(col, -0.12));
    this.poly([[X, y, z], [X, Y, z], [X, Y, Z], [X, y, Z]], shade(col, -0.32));
    this.poly([[x, y, Z], [X, y, Z], [X, Y, Z], [x, Y, Z]], top ?? shade(col, 0.16));
  }
  gable(x, y, z, w, d, h, col, wall) {
    const e = 0.08; x -= e; w += 2 * e; y -= e; d += 2 * e;
    const X = x + w, Y = y + d, m = y + d / 2, Z = z + h;
    this.poly([[x, y, z], [X, y, z], [X, m, Z], [x, m, Z]], shade(col, -0.25));
    this.poly([[X - e, y + e, z], [X - e, Y - e, z], [X - e, m, Z - 0.04]], shade(wall, -0.36));
    this.poly([[x, Y, z], [X, Y, z], [X, m, Z], [x, m, Z]], col, shade(col, -0.18));
    const c = this.c; c.strokeStyle = shade(col, -0.16); c.lineWidth = 0.8;
    for (let i = 1; i < 4; i++) { const t = i / 4, a = iso(x, Y - (d / 2) * t, z + h * t), b = iso(X, Y - (d / 2) * t, z + h * t); c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
  }
  pyramid(x, y, z, w, d, h, col) {
    const X = x + w, Y = y + d, t = [x + w / 2, y + d / 2, z + h];
    this.poly([[x, y, z], [X, y, z], t], shade(col, -0.2)); this.poly([[x, y, z], [x, Y, z], t], shade(col, 0.1));
    this.poly([[x, Y, z], [X, Y, z], t], col); this.poly([[X, y, z], [X, Y, z], t], shade(col, -0.28));
  }
  grad(px, r, col) {
    const g = this.c.createLinearGradient(px - r, 0, px + r, 0);
    g.addColorStop(0, shade(col, 0.05)); g.addColorStop(0.35, shade(col, 0.2)); g.addColorStop(1, shade(col, -0.36)); return g;
  }
  cyl(x, y, z, r, h, col, top) {
    const c = this.c, [px, py] = iso(x, y, z), R = r * 45, q = R / 2, H = h * ZH;
    c.fillStyle = this.grad(px, R, col); c.beginPath(); c.ellipse(px, py, R, q, 0, 0, Math.PI); c.lineTo(px - R, py - H); c.ellipse(px, py - H, R, q, 0, Math.PI, 0, true); c.closePath(); c.fill();
    c.fillStyle = top ?? shade(col, 0.22); c.beginPath(); c.ellipse(px, py - H, R, q, 0, 0, 7); c.fill();
  }
  cone(x, y, z, r, h, col) {
    const c = this.c, [px, py] = iso(x, y, z), R = r * 45;
    c.fillStyle = this.grad(px, R, col); c.beginPath(); c.moveTo(px, py - h * ZH); c.lineTo(px + R, py); c.ellipse(px, py, R, R / 2, 0, 0, Math.PI); c.closePath(); c.fill();
  }
  dome(x, y, z, r, col, alpha = 1) {
    const c = this.c, [px, py] = iso(x, y, z), R = r * 45;
    c.save(); c.globalAlpha *= alpha; c.fillStyle = this.grad(px, R, col);
    c.beginPath(); c.ellipse(px, py, R, R / 2, 0, 0, Math.PI); c.ellipse(px, py, R, R * 0.92, 0, Math.PI, 0); c.fill();
    c.globalAlpha *= 0.5; c.fillStyle = '#fff'; c.beginPath(); c.ellipse(px - R * 0.35, py - R * 0.5, R * 0.16, R * 0.26, 0.6, 0, 7); c.fill(); c.restore();
  }
  ball(x, y, z, r, col, glow) {
    const c = this.c, [px, py] = iso(x, y, z), R = r * 45, g = c.createRadialGradient(px - R / 3, py - R / 3, R / 8, px, py, R);
    g.addColorStop(0, shade(col, 0.55)); g.addColorStop(0.5, col); g.addColorStop(1, shade(col, -0.45));
    c.save(); if (glow) { c.shadowColor = glow; c.shadowBlur = 18; } c.fillStyle = g; c.beginPath(); c.arc(px, py, R, 0, 7); c.fill(); c.restore();
  }
  ring(x, y, z, r, col, w = 2.5, half) {
    const c = this.c, [px, py] = iso(x, y, z);
    c.save(); c.strokeStyle = col; c.lineWidth = w; c.shadowColor = col; c.shadowBlur = 8; c.beginPath(); c.ellipse(px, py, r * 45, r * 17, -0.15, half === 'back' ? Math.PI : 0, half === 'front' ? Math.PI : Math.PI * 2); c.stroke(); c.restore();
  }
  line(a, b, col, w = 2) { const c = this.c; c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(...iso(...a)); c.lineTo(...iso(...b)); c.stroke(); }
  /** Görünen iki yüzdeki pencereler. */
  windows(x, y, z, w, d, h, nx, nz, col, only) {
    const face = (f, len) => { const n = Math.max(1, Math.round(nx * len)); for (let i = 0; i < n; i++) for (let j = 0; j < nz; j++) {
      const a = (i + 0.25) / n * len, b = (i + 0.75) / n * len, lo = z + h * (j + 0.28) / nz, hi = z + h * (j + 0.78) / nz; f(a, b, lo, hi, (i * 7 + j * 3) % 4 === 0); } };
    if (only !== 'r') face((a, b, lo, hi, k) => this.poly([[x + a, y + d, lo], [x + b, y + d, lo], [x + b, y + d, hi], [x + a, y + d, hi]], k ? shade(col, 0.3) : col), w);
    if (only !== 'l') face((a, b, lo, hi, k) => this.poly([[x + w, y + a, lo], [x + w, y + b, lo], [x + w, y + b, hi], [x + w, y + a, hi]], k ? col : shade(col, -0.25)), d);
  }
  door(x, y, z, w, h, col) { this.poly([[x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h]], col); }
  flag(x, y, z, h, col, s = 1) {
    this.line([x, y, z], [x, y, z + h], '#4a3a2c', 2);
    const c = this.c, [a, b] = iso(x, y, z + h);
    c.fillStyle = col; c.beginPath(); c.moveTo(a, b); c.quadraticCurveTo(a + 8 * s, b - 4 * s, a + 18 * s, b + 1 * s); c.lineTo(a + 14 * s, b + 6 * s); c.lineTo(a + 18 * s, b + 12 * s); c.quadraticCurveTo(a + 8 * s, b + 7 * s, a, b + 11 * s); c.fill();
  }
  tree(x, y, z, s, col, fruit) {
    const c = this.c, [a, b] = iso(x, y, z);
    this.line([x, y, z], [x, y, z + 0.35 * s], '#6b4a30', 3 * s);
    c.fillStyle = shade(col, -0.18); c.beginPath(); c.arc(a + 3 * s, b - 17 * s, 9 * s, 0, 7); c.fill();
    c.fillStyle = col; c.beginPath(); c.arc(a - 3 * s, b - 19 * s, 9 * s, 0, 7); c.fill();
    c.fillStyle = shade(col, 0.18); c.beginPath(); c.arc(a - 5 * s, b - 22 * s, 4 * s, 0, 7); c.fill();
    if (fruit) { c.fillStyle = fruit; for (const [i, j] of [[-6, -15], [2, -20], [6, -14], [-2, -25]]) { c.beginPath(); c.arc(a + i * s, b + j * s, 1.8 * s, 0, 7); c.fill(); } }
  }
  rock(x, y, z, s, col) {
    const c = this.c, [a, b] = iso(x, y, z);
    const tri = (p, f) => { c.fillStyle = f; c.beginPath(); p.forEach(([i, j], n) => n ? c.lineTo(a + i * s, b + j * s) : c.moveTo(a + i * s, b + j * s)); c.fill(); };
    tri([[-14, 2], [-9, -12], [1, -18], [4, 6]], shade(col, 0.12)); tri([[1, -18], [12, -9], [15, 1], [4, 6]], shade(col, -0.25)); tri([[-9, -12], [1, -18], [12, -9], [2, -6]], shade(col, 0.28));
  }
  field(x, y, w, d, col, n = 5) {
    this.box(x, y, 0, w, d, 0.05, '#8a6238');
    for (let i = 0; i < n; i++) { const yy = y + d * (i + 0.5) / n; for (let k = 0; k < 7; k++) { const xx = x + w * (k + 0.5) / 7; this.line([xx, yy, 0.05], [xx, yy, 0.24], shade(col, (k % 3) * 0.12 - 0.1), 3); } }
  }
  crate(x, y, z, s, col = '#b98a52') { this.box(x, y, z, s, s, s * 0.9, col); }
  fire(x, y, z, s) {
    const c = this.c, [a, b] = iso(x, y, z);
    for (const [r, col] of [[1, '#e4572e'], [0.68, '#f6a13a'], [0.38, '#ffe27a']]) { c.fillStyle = col; c.beginPath(); c.moveTo(a, b - 26 * s * r); c.quadraticCurveTo(a + 13 * s * r, b - 8 * s * r, a, b + 2); c.quadraticCurveTo(a - 13 * s * r, b - 8 * s * r, a, b - 26 * s * r); c.fill(); }
  }
  coin(x, y, z, r) { const c = this.c, [a, b] = iso(x, y, z); c.fillStyle = '#b57b17'; c.beginPath(); c.arc(a + 1.5, b + 1, r, 0, 7); c.fill(); c.fillStyle = '#f7c948'; c.beginPath(); c.arc(a, b, r, 0, 7); c.fill(); c.strokeStyle = '#fff0b8'; c.lineWidth = r / 6; c.beginPath(); c.arc(a, b, r * 0.62, 0, 7); c.stroke(); }
  awning(x, y, w, d, col) {
    for (const [i, j] of [[0, 0], [w, 0], [0, d], [w, d]]) this.line([x + i, y + j, 0], [x + i, y + j, 0.42], '#5e4630', 2);
    const n = 5; for (let i = 0; i < n; i++) { const a = x + w * i / n, b = x + w * (i + 1) / n, f = i % 2 ? '#f6efe0' : col; this.poly([[a, y, 0.58], [b, y, 0.58], [b, y + d, 0.4], [a, y + d, 0.4]], f); this.poly([[a, y + d, 0.4], [b, y + d, 0.4], [b, y + d, 0.32], [a, y + d, 0.32]], typeof f === 'string' && f[0] === '#' ? shade(f, -0.15) : f); }
  }
  dish(x, y, z, s) { const c = this.c; this.line([x, y, z], [x, y, z + 0.3 * s], '#8b949b', 3); const [a, b] = iso(x, y, z + 0.45 * s); c.save(); c.translate(a, b); c.rotate(-0.6); c.fillStyle = '#e9eef1'; c.beginPath(); c.ellipse(0, 0, 14 * s, 6 * s, 0, 0, 7); c.fill(); c.fillStyle = '#aab6bd'; c.beginPath(); c.ellipse(0, -1, 11 * s, 4 * s, 0, 0, 7); c.fill(); c.strokeStyle = '#5b666d'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -12 * s); c.stroke(); c.restore(); }

  tent(x, y, s, col, h = 1) {
    this.cone(x, y, 0, 0.42 * s, h * s, col);
    const c = this.c, [a, b] = iso(x, y, 0), S = s;
    c.fillStyle = '#3c2517'; c.beginPath(); c.moveTo(a - 5 * S, b + 9 * S); c.lineTo(a - 1 * S, b - 7 * S); c.lineTo(a + 5 * S, b + 9 * S); c.fill();
    c.strokeStyle = '#5a3c25'; c.lineWidth = 1.6; const t = b - h * s * ZH; c.beginPath(); c.moveTo(a + 1, t + 3); c.lineTo(a - 5, t - 7); c.moveTo(a - 1, t + 3); c.lineTo(a + 5, t - 7); c.stroke();
  }
  /** Çağın mimarisiyle bir yapı gövdesi. */
  hall(e, x, y, w, d, h, tint) {
    switch (e) {
      case 0: this.tent(x + w / 2, y + d / 2, Math.min(w, d) * 1.05, tint ?? '#c08a58', Math.max(0.85, h)); break;
      case 1: this.box(x, y, 0, w, d, h, '#d8ac72'); this.box(x, y, h, w, d, 0.07, '#c4955b', '#e6c48f'); this.windows(x, y, h * 0.35, w, d, h * 0.55, 2, 1, '#6d4526');
        for (let i = 0; i < 4; i++) this.line([x + w * (i + 0.5) / 4, y + d, h * 0.86], [x + w * (i + 0.5) / 4, y + d + 0.08, h * 0.86], '#6d4526', 2.5); this.door(x + w * 0.38, y + d, 0, w * 0.24, h * 0.5, '#5a371e'); break;
      case 2: this.box(x, y, 0, w, d, 0.1, '#d9d2c2'); this.box(x + 0.1, y + 0.1, 0.1, w - 0.2, d - 0.2, h - 0.1, '#e9e3d5');
        for (let i = 0; i < 5; i++) { const t = x + 0.06 + (w - 0.12) * i / 4; this.line([t, y + d, 0.1], [t, y + d, h], '#fffdf5', 4.5); this.line([t + 0.03, y + d, 0.1], [t + 0.03, y + d, h], '#cfc6b2', 1.2); }
        this.gable(x, y, h, w, d, 0.38 * d, tint ?? '#c8603d', '#efe9db'); break;
      case 3: this.box(x, y, 0, w, d, h * 0.45, '#8f8d88'); this.box(x, y, h * 0.45, w, d, h * 0.55, '#e4d3b0');
        for (let i = 0; i <= 3; i++) { this.line([x + w * i / 3, y + d, h * 0.45], [x + w * i / 3, y + d, h], '#5d4029', 2.4); this.line([x + w, y + d * i / 3, h * 0.45], [x + w, y + d * i / 3, h], '#4a3220', 2.4); }
        this.windows(x, y, h * 0.52, w, d, h * 0.42, 2, 1, '#e9b04a'); this.door(x + w * 0.4, y + d, 0, w * 0.2, h * 0.42, '#4b3020'); this.gable(x, y, h, w, d, 0.62 * d, tint ?? '#4a6484', '#e4d3b0'); break;
      case 4: this.box(x, y, 0, w, d, h, '#f0d3a2'); this.box(x - 0.04, y - 0.04, h * 0.5, w + 0.08, d + 0.08, 0.05, '#fff3dc'); this.windows(x, y, 0.05, w, d, h - 0.05, 3, 2, '#4d6a7c'); this.door(x + w * 0.41, y + d, 0, w * 0.18, h * 0.38, '#6e3b24'); this.pyramid(x - 0.08, y - 0.08, h, w + 0.16, d + 0.16, 0.42 * d, tint ?? '#c4553a'); break;
      case 5: this.box(x, y, 0, w, d, h, '#a5533c'); this.windows(x, y, 0, w, d, h, 3, Math.max(2, Math.round(h * 2)), '#f0cf86'); this.box(x - 0.04, y - 0.04, h, w + 0.08, d + 0.08, 0.07, '#5d3a30', '#4b4a4d'); break;
      case 6: this.box(x, y, 0, w, d, h, '#d7dadb'); this.windows(x, y, 0, w, d, h, 3, Math.max(2, Math.round(h * 2.6)), '#4f8fb5'); this.box(x + w * 0.2, y + d * 0.2, h, w * 0.35, d * 0.35, 0.14, '#aeb4b6'); break;
      case 7: this.box(x, y, 0, w, d, h, '#24465e', '#3fae93'); this.windows(x, y, 0, w, d, h, 4, Math.max(2, Math.round(h * 3)), '#49d9cf');
        this.line([x, y + d, h], [x + w, y + d, h], '#a8fff2', 2.2); this.line([x + w, y + d, h], [x + w, y, h], '#a8fff2', 2.2); this.tree(x + w * 0.35, y + d * 0.4, h, 0.5, '#45b57f'); break;
      case 8: this.cyl(x + w / 2, y + d / 2, 0, Math.min(w, d) * 0.62, h * 0.55, '#e6eaf0'); { const c = this.c, [a, b] = iso(x + w / 2, y + d / 2, h * 0.28), r = Math.min(w, d) * 0.62 * 45; c.strokeStyle = '#ef8a3c'; c.lineWidth = 4; c.beginPath(); c.ellipse(a, b, r, r / 2, 0, 0.05, Math.PI - 0.05); c.stroke(); }
        this.dome(x + w / 2, y + d / 2, h * 0.55, Math.min(w, d) * 0.56, tint ?? '#8fb8e8'); break;
      case 9: { const cx = x + w / 2, cy = y + d / 2, r = Math.min(w, d) / 2; this.cyl(cx, cy, 0, r * 0.9, 0.08, '#6b5bb8', '#8f7ee0'); this.ring(cx, cy, 0.16, r * 0.9, '#ffd76a', 2); const z = 0.3, s = r * 0.62;
        this.poly([[cx - s, cy + s, z + h * 0.45], [cx + s, cy + s, z + h * 0.45], [cx, cy, z]], '#7b5fd6'); this.poly([[cx + s, cy + s, z + h * 0.45], [cx + s, cy - s, z + h * 0.45], [cx, cy, z]], '#5a41ad');
        this.poly([[cx - s, cy + s, z + h * 0.45], [cx + s, cy + s, z + h * 0.45], [cx, cy, z + h * 1.35]], tint ? shade(tint, 0.15) : '#b9a2ff'); this.poly([[cx + s, cy + s, z + h * 0.45], [cx + s, cy - s, z + h * 0.45], [cx, cy, z + h * 1.35]], tint ? shade(tint, -0.2) : '#8b6df0');
        this.line([cx + s, cy + s, z + h * 0.45], [cx, cy, z + h * 1.35], '#fff2c4', 1.6); } break;
    }
  }
}

const ROLE = {
  merkez(p, e, k) {
    if (e === 0) {
      p.tent(0.75, 0.75, 1.1, '#b57f50', 1.2); p.tent(2.2, 0.8, 0.85, '#c79563'); p.tent(0.8, 2.2, 0.85, '#a87245');
      p.line([2.65, 1.5, 0], [2.65, 1.5, 1.3 * k], '#7a4b2a', 8); p.line([2.65, 1.5, 0.95], [2.65, 1.5, 1.1], '#e4572e', 9); p.line([2.65, 1.5, 0.5], [2.65, 1.5, 0.62], '#f2e2b8', 9);
      for (let i = 0; i < 9; i++) p.rock(1.75 + Math.cos(i * 0.7) * 0.42, 1.85 + Math.sin(i * 0.7) * 0.42, 0, 0.3, '#9a958c');
      p.line([1.55, 1.7, 0.02], [1.95, 2, 0.1], '#5a3c25', 5); p.line([1.95, 1.65, 0.02], [1.55, 2, 0.1], '#6a472c', 5); p.fire(1.75, 1.85, 0.05, 1.25); return;
    }
    if (e < 8) p.box(0.12, 0.12, 0, 2.76, 2.76, 0.12, ['', '#c9995e', '#d6cdb9', '#8d8a84', '#d9c4a0', '#7c706a', '#b9bec0', '#2f5068'][e]);
    const T = (x, y, h, s = 0.5) => {
      if (e === 3) { p.cyl(x, y, 0.1, s * 0.5, h, '#9b9994'); p.cone(x, y, h + 0.1, s * 0.62, 0.6, '#3f5f8c'); }
      else if (e === 4) { p.box(x - s / 2, y - s / 2, 0.1, s, s, h, '#f3dcb2'); p.windows(x - s / 2, y - s / 2, h * 0.6, s, s, 0.4, 3, 1, '#4d6a7c'); p.dome(x, y, h + 0.1, s * 0.6, '#4f8f86'); }
      else p.hall(e, x - s / 2, y - s / 2, s, s, h);
    };
    if (e === 8) { p.hall(8, 0.2, 0.2, 1.2, 1.2, 1); p.hall(8, 1.6, 0.3, 1.1, 1.1, 0.7); p.hall(8, 0.3, 1.6, 1.1, 1.1, 0.7); p.hall(8, 1.2, 1.2, 1.5, 1.5, 1.4 * k, '#f0b46a'); p.dish(0.8, 0.8, 1.3, 1); p.flag(2.5, 0.6, 0.6, 1, '#ef8a3c'); return; }
    if (e === 9) { for (const [x, y] of [[0.5, 0.5], [2.5, 0.5], [0.5, 2.5]]) p.hall(9, x - 0.4, y - 0.4, 0.8, 0.8, 0.8); p.ring(1.5, 1.5, 0.9, 1.35, '#ffd76a', 3, 'back'); p.hall(9, 0.6, 0.6, 1.8, 1.8, 1.9 * k); p.ring(1.5, 1.5, 0.9, 1.35, '#ffd76a', 3, 'front'); return; }
    const H = [0, 0.8, 0.95, 1.1, 1.1, 1.4, 1.9, 2.3][e] * k;
    T(0.55, 0.55, H * 1.2); T(2.45, 0.55, H * 0.95);
    p.hall(e, 0.65, 0.65, 1.7, 1.7, H);
    if (e === 1) p.hall(1, 1, 1, 1, 1, H + 0.55);
    if (e === 4) { p.cyl(1.5, 1.5, H + 0.35, 0.36, 0.3, '#f3dcb2'); p.dome(1.5, 1.5, H + 0.65, 0.38, '#4f8f86'); }
    if (e === 5) { p.box(1.25, 1.25, H, 0.5, 0.5, 0.9, '#a5533c'); const [a, b] = iso(1.5, 1.75, H + 0.62); p.c.fillStyle = '#f7ecd0'; p.c.beginPath(); p.c.arc(a - 4, b, 6, 0, 7); p.c.fill(); p.pyramid(1.2, 1.2, H + 0.9, 0.6, 0.6, 0.45, '#3f4b52'); }
    if (e === 6) p.dome(1.5, 1.5, H, 0.45, '#9fc0cf');
    if (e === 7) p.hall(7, 1.1, 1.1, 0.8, 0.8, H + 0.9);
    T(0.55, 2.45, H * 0.95); if (e === 3 || e === 1) T(2.45, 2.45, H * 0.8);
    p.flag(2.55, 2.6, 0.1, 1.2, ERA[e].accent, 1.1);
  },
  ev(p, e, k) {
    const h = [1, 0.62, 0.6, 0.72, 0.9, 1.25, 1.8, 1.9, 0.85, 0.9][e] * k;
    if (e === 0) { p.tent(0.62, 0.75, 0.95, '#c79563', 1 * k); p.tent(1.4, 1.2, 0.95, '#b57f50', 1.05 * k); p.line([0.7, 1.7, 0.05], [1.1, 1.75, 0.08], '#6a472c', 4); return; }
    if (e === 6 || e === 7) { p.hall(e, 0.2, 0.25, 0.85, 0.85, h); p.hall(e, 0.85, 0.85, 0.9, 0.9, h * 0.72); p.tree(0.4, 1.6, 0, 0.8, ERA[e].tree); return; }
    p.hall(e, 0.25, 0.25, 1.2, 0.85, h); p.hall(e, 0.65, 1, 1.1, 0.75, h * 0.78);
    if (e === 3 || e === 5) p.box(0.45, 0.35, h, 0.14, 0.14, 0.6, '#7d5a4b');
    if (e < 6) p.tree(1.7, 0.4, 0, 0.65, ERA[e].tree);
  },
  gida(p, e, k) {
    switch (e) {
      case 0: p.tent(0.55, 0.6, 0.8, '#b57f50'); for (const [x, y] of [[1.5, 0.45], [1.1, 1.05], [1.65, 1.15], [0.5, 1.55], [1.2, 1.65]]) p.tree(x, y, -0.18, 0.72 * k, '#7d9a3f', '#c93b3b'); return;
      case 1: p.hall(1, 0.12, 0.12, 0.8, 0.7, 0.5 * k); p.field(1.02, 0.1, 0.85, 0.8, '#e5bd45', 4); p.field(0.1, 1, 1.78, 0.85, '#edc84f'); return;
      case 2: p.hall(2, 0.12, 0.12, 0.85, 0.75, 0.55 * k); for (const [x, y] of [[1.35, 0.4], [1.75, 0.8], [0.4, 1.25], [1, 1.3], [1.6, 1.35], [0.6, 1.75], [1.2, 1.8]]) p.tree(x, y, 0, 0.68, '#8d9d63', '#4d3b57'); return;
      case 3: { p.field(1, 0.1, 0.85, 0.8, '#d9b742', 4); p.field(0.1, 1.05, 1.78, 0.82, '#88b04b'); p.cyl(0.55, 0.55, 0, 0.27, 0.95 * k, '#e9dfc9'); p.cone(0.55, 0.55, 0.95 * k, 0.32, 0.4, '#8a4a34'); const [a, b] = iso(0.72, 0.72, 1 * k), c = p.c; c.strokeStyle = '#5d4029'; c.fillStyle = '#f5ecd8'; c.lineWidth = 2; for (let i = 0; i < 4; i++) { c.save(); c.translate(a, b); c.rotate(i * Math.PI / 2 + 0.4); c.fillRect(1, 3, 6, 20); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 24); c.stroke(); c.restore(); } return; }
      case 4: p.hall(4, 0.12, 0.12, 0.85, 0.75, 0.6 * k); for (const [x, y, f] of [[1.35, 0.4, '#e4572e'], [1.75, 0.8, '#f6a13a'], [0.4, 1.3, '#f6a13a'], [1, 1.3, '#e4572e'], [1.6, 1.4, '#f6a13a'], [0.65, 1.8, '#e4572e'], [1.25, 1.85, '#f6a13a']]) p.tree(x, y, 0, 0.7, '#4f8a4a', f); return;
      case 5: p.hall(5, 0.15, 0.15, 1.1, 0.8, 0.75 * k); p.cyl(1.5, 0.45, 0, 0.13, 1.4 * k, '#8a4a38'); p.field(0.1, 1.1, 1.2, 0.78, '#c9a83c', 4); for (let i = 0; i < 3; i++) p.cyl(1.6, 1.15 + i * 0.26, 0, 0.1, 0.24, '#c3ccd0', '#e8a13c'); return;
      case 6: for (const y of [0.1, 0.72, 1.34]) { p.field(0.15, y, 1.7, 0.5, '#5fae4a', 2); p.c.globalAlpha = 0.72; p.box(0.15, y, 0, 1.7, 0.5, 0.3 * k, '#c4e6ea'); p.gable(0.15, y, 0.3 * k, 1.7, 0.5, 0.25, '#d9f3f2', '#c4e6ea'); p.c.globalAlpha = 1; } return;
      case 7: for (const [x, y, h] of [[0.2, 0.2, 2.1], [1, 0.9, 1.5]]) { for (let i = 0; i < h * 3 * k; i++) { p.box(x, y, i * 0.33, 0.8, 0.8, 0.2, '#24465e'); p.box(x + 0.04, y + 0.04, i * 0.33 + 0.2, 0.72, 0.72, 0.13, '#59d17a'); } } return;
      case 8: for (const [x, y, r] of [[0.6, 0.6, 0.42], [1.45, 0.75, 0.33], [0.7, 1.45, 0.33], [1.45, 1.5, 0.3]]) { p.cyl(x, y, 0, r + 0.05, 0.12, '#dfe4ea', '#6b4a36'); for (let i = 0; i < 4; i++) p.tree(x + Math.cos(i * 1.6) * r * 0.45, y + Math.sin(i * 1.6) * r * 0.45, 0.1, 0.45, '#59c46a'); p.dome(x, y, 0.12, r, '#a9dcf5', 0.45); } return;
      default: p.cyl(1, 1, 0, 0.72, 0.1, '#5a49a5', '#7a67cc'); p.cyl(1, 1, 0.1, 0.4, 0.08, '#ffd76a'); p.ring(1, 1, 1.05 * k, 0.72, '#8dffb0', 3, 'back'); p.ball(1, 1, 1.05 * k, 0.42, '#4fd987', '#8dffb0'); p.ring(1, 1, 1.05 * k, 0.72, '#8dffb0', 3, 'front');
    }
  },
  malzeme(p, e, k) {
    const logs = (x, y, n) => { for (let j = 0; j < n; j++) for (let i = 0; i < n - j; i++) { const yy = y + i * 0.17 + j * 0.085, z = 0.09 + j * 0.15; p.line([x, yy, z], [x + 0.75, yy, z], shade('#8a5a33', (i % 2) * 0.1), 7); const [a, b] = iso(x + 0.76, yy, z); p.c.fillStyle = '#e0b981'; p.c.beginPath(); p.c.ellipse(a, b, 2.6, 3.4, 0, 0, 7); p.c.fill(); } };
    const pile = (x, y, s, col, ore) => { p.rock(x - 0.3, y - 0.25, 0, s, col); p.rock(x + 0.3, y - 0.2, 0, s * 0.9, col); p.rock(x, y + 0.05, 0.05, s * 1.25, col); for (const [i, j] of [[-7, -5], [3, -9], [8, 1], [-1, 1]]) { const [a, b] = iso(x, y, 0.05); p.c.fillStyle = ore; p.c.beginPath(); p.c.arc(a + i * s, b + j * s, 2.3 * s, 0, 7); p.c.fill(); } };
    switch (e) {
      case 0: p.tree(0.35, 0.35, 0, 1.1, '#5f7d36'); p.tree(1, 0.3, 0, 1, '#6c8a3c'); p.tree(0.35, 0.95, 0, 1, '#6c8a3c'); p.cyl(1.55, 0.5, 0, 0.12, 0.16, '#7a4f2e', '#e0b981'); p.cyl(0.4, 1.6, 0, 0.11, 0.14, '#7a4f2e', '#e0b981'); logs(0.9, 1.05, 4); return;
      case 1: case 2: pile(0.7, 0.75, 1.55 * k, e === 1 ? '#a87b52' : '#77706c', e === 1 ? '#e8873a' : '#b34a32'); p.hall(e, 1.05, 1.05, 0.8, 0.7, 0.5); p.crate(0.3, 1.5, 0, 0.25, e === 1 ? '#d9823c' : '#6c6f75'); return;
      case 3: pile(0.6, 0.65, 1.6 * k, '#a3a19b', '#c9c7c1'); for (const [x, y, z] of [[1.1, 1.3, 0], [1.45, 1.3, 0], [1.28, 1.3, 0.28], [0.4, 1.55, 0]]) p.box(x, y, z, 0.33, 0.3, 0.27, '#c2bfb7'); p.line([1.7, 0.5, 0], [1.7, 0.5, 1.5], '#5d4029', 5); p.line([1.7, 0.5, 1.5], [1.05, 1.15, 1.35], '#5d4029', 4); p.line([1.05, 1.15, 1.35], [1.05, 1.15, 0.6], '#d8cba8', 1.4); return;
      case 4: p.hall(4, 0.15, 0.15, 1.3, 0.75, 0.65 * k); logs(0.15, 1.1, 4); for (let i = 0; i < 4; i++) p.box(1.15, 1.15, i * 0.09, 0.65, 0.5, 0.07, '#dcb27a'); return;
      case 5: p.cyl(0.4, 0.3, 0, 0.13, 2 * k, '#8a4a38'); p.cyl(0.95, 0.3, 0, 0.13, 1.75 * k, '#8a4a38'); p.hall(5, 0.15, 0.5, 1.65, 0.8, 0.8); p.box(0.3, 1.42, 0, 1.3, 0.35, 0.12, '#4a4a4d', '#f08a35'); return;
      case 6: for (const [x, y, r, h] of [[0.5, 0.45, 0.28, 0.6], [1.2, 0.4, 0.28, 0.6]]) p.cyl(x, y, 0, r, h, '#e6e9ea'); p.cyl(1.7, 0.85, 0, 0.09, 1.9 * k, '#c64b3a'); p.cyl(1.4, 1, 0, 0.12, 1.4 * k, '#aeb7bb'); p.hall(6, 0.2, 1.05, 0.85, 0.65, 0.5); p.line([0.5, 0.75, 0.35], [1.4, 1, 0.35], '#d9a23b', 4); p.cyl(1.5, 1.6, 0, 0.2, 0.35, '#d9a23b'); return;
      case 7: p.hall(7, 0.15, 0.15, 1.65, 0.9, 0.8 * k); for (const x of [0.4, 0.95, 1.5]) { p.cyl(x, 1.45, 0, 0.21, 0.75, '#dfe9ec'); p.ring(x, 1.45, 0.42, 0.22, '#45d6c2', 2, 'front'); } return;
      case 8: p.ball(0.95, 0.75, 0.62 * k, 0.6, '#7b6a62'); for (const [i, j, r] of [[-10, -4, 5], [8, 6, 4], [2, -14, 3.5]]) { const [a, b] = iso(0.95, 0.75, 0.62 * k); p.c.fillStyle = '#54463f'; p.c.beginPath(); p.c.ellipse(a + i, b + j, r, r * 0.8, 0.3, 0, 7); p.c.fill(); } p.line([1.6, 1.4, 0], [1.05, 0.9, 1.05], '#ef8a3c', 5); p.hall(8, 1.15, 1.15, 0.7, 0.7, 0.5); return;
      default: p.cyl(1, 1, 0, 0.74, 0.1, '#443583', '#5a49a5'); p.ring(1, 1, 1 * k, 0.78, '#ff8ad4', 4, 'back'); p.ball(1, 1, 1 * k, 0.44, '#1a1030', '#d05cff'); p.ring(1, 1, 1 * k, 0.78, '#ff8ad4', 4, 'front');
    }
  },
  altin(p, e, k) {
    if (e === 0) { p.tent(0.6, 0.6, 0.95, '#d3a262', 1.05 * k); p.box(0.75, 1.05, 0, 1, 0.65, 0.04, '#a63f33'); for (const [x, y, c] of [[0.95, 1.2, '#f7c948'], [1.25, 1.25, '#f0ead8'], [1.5, 1.5, '#7ab3a6'], [1.05, 1.5, '#e08a3c']]) p.cyl(x, y, 0.04, 0.08, 0.16, c); return; }
    if (e === 9) { p.hall(9, 0.2, 0.2, 1.6, 1.6, 1.15 * k, '#f7c948'); return; }
    if (e === 8) { p.hall(8, 0.2, 0.2, 1.5, 1.5, 0.9 * k, '#f7c948'); p.coin(1, 1, 1.75, 11); return; }
    const h = [0, 0.65, 0.7, 0.8, 0.95, 1.25, 1.5, 1.8][e] * k;
    p.hall(e, 0.2, 0.15, 1.45, 0.95, h, e === 2 ? '#d9a441' : e === 3 ? '#8c5a2e' : undefined);
    if (e < 6) { p.awning(0.2, 1.25, 0.7, 0.5, '#c94a3b'); p.awning(1.1, 1.25, 0.7, 0.5, '#2f8f7c'); } else for (let i = 0; i < 3; i++) p.tree(0.35 + i * 0.6, 1.55, 0, 0.65, ERA[e].tree);
    p.coin(0.92, 0.62, h + (e === 3 ? 1.1 : e === 4 || e === 2 ? 0.95 : 0.62), 10);
  },
  arastirma(p, e, k) {
    const b = '#5aa9ff';
    switch (e) {
      case 0: p.tent(0.85, 0.75, 1.35, '#7f6f9c', 1.25 * k); p.line([1.65, 1.1, 0], [1.65, 1.1, 0.8], '#7a4b2a', 6); p.ball(1.65, 1.1, 0.92, 0.12, '#f2e7cf'); p.ball(0.55, 1.65, 0.16, 0.13, b, b); return;
      case 1: p.hall(1, 0.15, 0.15, 1.6, 1.1, 0.6 * k, b); p.hall(1, 0.4, 0.35, 0.9, 0.65, 1.1 * k); for (let i = 0; i < 4; i++) p.box(0.25 + i * 0.4, 1.5, 0, 0.26, 0.08, 0.34, '#caa06a'); return;
      case 2: p.hall(2, 0.15, 0.25, 1.65, 1.2, 0.85 * k, '#4b84ad'); return;
      case 3: p.hall(3, 0.15, 0.15, 1.15, 0.9, 0.75 * k, '#2f7f86'); p.cyl(1.4, 1.35, 0, 0.3, 0.75, '#e4d9c0'); p.dome(1.4, 1.35, 0.75, 0.32, '#2fa0a0'); p.cyl(0.45, 1.5, 0, 0.09, 1.5 * k, '#e4d9c0'); p.cone(0.45, 1.5, 1.5 * k, 0.12, 0.35, '#2f7f86'); return;
      case 4: p.hall(4, 0.15, 0.5, 0.8, 1.1, 0.6); p.cyl(1.2, 0.95, 0, 0.42, 0.95 * k, '#f3dcb2'); p.dome(1.2, 0.95, 0.95 * k, 0.45, '#5c7f98'); p.line([1.25, 1.05, 1.2 * k], [1.62, 1.1, 1.85 * k], '#c99a3f', 6); return;
      case 5: p.hall(5, 0.15, 0.15, 1.6, 0.9, 1 * k); p.cyl(0.55, 1.5, 0, 0.12, 0.7, '#b57343'); p.ball(0.55, 1.5, 0.82, 0.17, '#e9c07a'); p.cyl(1.35, 1.5, 0, 0.12, 0.7, '#b57343'); p.ball(1.35, 1.5, 0.82, 0.17, '#e9c07a'); { const c = p.c, [a, y] = iso(0.6, 1.45, 0.85), [d, f] = iso(1.3, 1.5, 0.85); c.strokeStyle = '#bfe3ff'; c.lineWidth = 2; c.beginPath(); c.moveTo(a, y); for (let i = 1; i < 6; i++) c.lineTo(a + (d - a) * i / 6, y + (f - y) * i / 6 + (i % 2 ? -5 : 5)); c.lineTo(d, f); c.stroke(); } return;
      case 6: p.hall(6, 0.15, 0.15, 1.1, 1.1, 1.35 * k); p.hall(6, 1.1, 1.05, 0.7, 0.7, 0.6); p.dish(0.75, 0.75, 1.4 * k, 1.3); return;
      case 7: p.hall(7, 0.25, 0.25, 1.4, 1.4, 0.7); p.box(0.55, 0.55, 0.95, 0.8, 0.8, 0.85 * k, '#173a5e', '#5aa9ff'); p.windows(0.55, 0.55, 0.95, 0.8, 0.8, 0.85 * k, 5, 4, '#7ec8ff'); return;
      case 8: p.hall(8, 0.15, 0.15, 1.2, 1.2, 0.95 * k, b); p.cyl(1.45, 1.45, 0, 0.2, 0.4, '#dfe4ea'); p.dish(1.45, 1.45, 0.4, 1.5); return;
      default: for (const [x, y, h] of [[0.5, 0.5, 0.8], [1.5, 0.55, 0.65], [0.55, 1.5, 0.65]]) p.hall(9, x - 0.4, y - 0.4, 0.8, 0.8, h, b); p.hall(9, 0.75, 0.75, 1.1, 1.1, 1.5 * k, '#4fd0ff');
    }
  },
  kisla(p, e, k) {
    const red = '#b8372f';
    const h = [1, 0.6, 0.62, 0.75, 0.75, 0.8, 0.7, 0.8, 0.75, 0.8][e] * k;
    if (e === 0) { p.tent(0.6, 0.6, 1.05, '#9c5b3c', 1.05 * k); p.tent(1.45, 0.55, 0.75, '#b06a45'); }
    else p.hall(e, 0.15, 0.12, 1.65, 0.85, h, e === 8 || e === 9 ? red : e < 5 ? '#a33a30' : undefined);
    p.box(0.15, 1.1, 0, 1.7, 0.75, 0.04, e >= 7 ? '#3c4a5c' : '#c2a26c');
    if (e < 5) { for (const x of [0.4, 0.8]) { p.line([x, 1.3, 0], [x, 1.3, 0.5], '#6a472c', 3); p.line([x - 0.14, 1.3, 0.38], [x + 0.14, 1.3, 0.38], '#6a472c', 3); p.ball(x, 1.3, 0.55, 0.08, '#e0c48e'); } const [a, b] = iso(1.3, 1.45, 0.3); for (const [r, c] of [[9, '#f6efe0'], [6, red], [3, '#f7c948']]) { p.c.fillStyle = c; p.c.beginPath(); p.c.ellipse(a, b, r * 0.85, r, 0, 0, 7); p.c.fill(); } }
    else { const [a, b] = iso(1, 1.5, 0.05); drawUnit(p.c, 'agir', e, a, b + 3, 0.72, 1, '#c0392b'); }
    p.flag(1.82, 1.05, 0, 1.35, red, 1.05); p.flag(0.12, 1.05, 0, 1.15, red, 0.85);
  },
  savunma(p, e, k) {
    const c = 0.5, h = 1.15 * k;
    switch (e) {
      case 0: for (const [x, y] of [[0.3, 0.3], [0.7, 0.3], [0.3, 0.7], [0.7, 0.7]]) p.line([x, y, 0], [x, y, h], '#7a4f2e', 4); p.box(0.2, 0.2, h, 0.6, 0.6, 0.08, '#a06d40'); p.pyramid(0.15, 0.15, h + 0.35, 0.7, 0.7, 0.35, '#b99455'); return;
      case 1: p.box(0.2, 0.2, 0, 0.6, 0.6, h, '#d8ac72'); for (const [x, y] of [[0.2, 0.2], [0.62, 0.2], [0.2, 0.62], [0.62, 0.62]]) p.box(x, y, h, 0.18, 0.18, 0.16, '#c4955b'); return;
      case 2: p.box(0.15, 0.15, 0, 0.7, 0.7, h, '#d9d2c2'); p.windows(0.15, 0.15, h * 0.6, 0.7, 0.7, 0.3, 2, 1, '#5a4636'); p.pyramid(0.08, 0.08, h, 0.84, 0.84, 0.35, '#c8603d'); return;
      case 3: p.cyl(c, c, 0, 0.3, h * 1.15, '#9b9994'); p.cyl(c, c, h * 1.15, 0.36, 0.14, '#86847f'); p.cone(c, c, h * 1.15 + 0.14, 0.36, 0.55, '#3f5f8c'); return;
      case 4: p.box(0.1, 0.1, 0, 0.8, 0.8, 0.75 * k, '#c9a87e'); p.box(0.05, 0.05, 0.75 * k, 0.9, 0.9, 0.1, '#b08f66'); p.line([0.5, 0.5, 0.98 * k], [0.95, 0.75, 1.12 * k], '#3f3b38', 8); return;
      case 5: for (let i = 0; i < 6; i++) p.ball(0.5 + Math.cos(i * 1.05) * 0.33, 0.5 + Math.sin(i * 1.05) * 0.33, 0.12, 0.14, '#b7a27a'); p.box(0.3, 0.3, 0, 0.4, 0.4, 0.5 * k, '#6f6a5e'); p.line([0.5, 0.5, 0.65 * k], [0.98, 0.6, 0.75 * k], '#33363a', 5); return;
      case 6: p.box(0.12, 0.12, 0, 0.76, 0.76, 0.35, '#6f7f5a'); for (const y of [0.28, 0.5, 0.72]) p.line([0.3, y, 0.5], [0.8, y, 1.25 * k], '#e6e9ea', 6); return;
      case 7: p.box(0.2, 0.2, 0, 0.6, 0.6, h, '#24465e'); p.line([0.5, 0.8, 0.1], [0.5, 0.8, h], '#45d6c2', 3); p.ball(c, c, h + 0.18, 0.2, '#ff5d6c', '#ff5d6c'); return;
      case 8: p.cyl(c, c, 0, 0.3, 0.3, '#dfe4ea'); p.cyl(c, c, 0.3, 0.14, h * 0.7, '#aeb9c6'); p.ball(c, c, h + 0.25, 0.22, '#7fd0ff', '#7fd0ff'); return;
      default: p.cyl(c, c, 0, 0.32, 0.12, '#6b5bb8', '#ffd76a'); p.ball(c, c, 0.75, 0.12, '#ffe9a8', '#ffd76a'); p.dome(c, c, 0.06, 0.46, '#b9a2ff', 0.42);
    }
  },
  depo(p, e, k) {
    if (e === 0) { p.cyl(0.75, 0.7, 0, 0.42, 0.1, '#8a6238', '#3c2517'); p.cone(0.75, 0.7, 0.35, 0.5, 0.55 * k, '#b99455'); for (const [x, y] of [[0.4, 0.7], [1.1, 0.7], [0.75, 1.05]]) p.line([x, y, 0], [x, y, 0.38], '#6a472c', 3); }
    else if (e >= 8) p.hall(e, 0.15, 0.15, 1.3, 1.3, 0.75 * k, e === 8 ? '#f0b46a' : '#ff9fd0');
    else p.hall(e, 0.15, 0.15, 1.65, 1.0, [0, 0.55, 0.55, 0.6, 0.6, 0.7, 0.65, 0.75][e] * k, ['', '', '#a9713f', '#7a5231', '#8f5a34'][e]);
    const col = ['#b98a52', '#b5703c', '#c98a55', '#a5743f', '#a5743f', '#8d6a44', '#d9823c', '#45b8a8', '#e6eaf0', '#8f7ee0'][e];
    for (const [x, y, z] of [[0.35, 1.45, 0], [0.7, 1.5, 0], [0.52, 1.47, 0.27], [1.3, 1.42, 0]]) e === 1 || e === 2 ? p.cyl(x + 0.12, y + 0.1, z, 0.1, 0.27, col) : p.crate(x, y, z, 0.3, col);
  },
  komuta(p, e, k) {
    const h = [1.2, 0.75, 0.75, 0.9, 0.95, 1.1, 1.2, 1.3, 1, 1.15][e] * k, t = ['#8a3f33', '', '#8f2f2f', '#7a2f3b', '#5b3a78', '', '', '', '#e06a4f', '#ff8a6a'][e] || undefined;
    p.box(0.08, 0.08, 0, 1.84, 1.84, 0.08, e >= 7 ? '#3c4a5c' : '#b9a27c');
    if (e === 0) { p.tent(0.8, 0.8, 1.5, t, h); for (const [x, y] of [[1.7, 0.6], [0.6, 1.7]]) { p.line([x, y, 0], [x, y, 0.7], '#6a472c', 4); p.ball(x, y, 0.78, 0.11, '#f2e7cf'); } }
    else { p.hall(e, 0.25, 0.25, 1.3, 1.3, h, t); if (e === 6) p.dish(0.8, 0.8, h + 0.1, 1); if (e === 7) p.ring(0.9, 0.9, h + 0.45, 0.4, '#ff5d6c', 3); }
    p.flag(1.75, 1.75, 0.05, 1.7, '#d8a531', 1.25);
  },
};

const cache = new Map();
/** Binanın hazır çizimi: { img, ox, oy, scale }. (ox, oy) sol üstten kökene uzaklık. */
export function buildingSprite(type, level) {
  const era = eraOf(level), sub = (Math.max(1, level) - 1) % 3, key = `${type}${era}${sub}`;
  if (cache.has(key)) return cache.get(key);
  const n = BUILDINGS[type].size, scale = 2, w = n * TW + 40, up = 150, h = n * TH + up + 14;
  const img = document.createElement('canvas'); img.width = w * scale; img.height = h * scale;
  const c = img.getContext('2d'); c.scale(scale, scale); c.translate(w / 2, up); c.lineJoin = 'round';
  ROLE[type](new Painter(c), era, 1 + sub * 0.12);
  const s = { img, ox: w / 2, oy: up, scale, w, h, n };
  cache.set(key, s); return s;
}
const urls = new Map();
export function buildingURL(type, level) {
  const s = buildingSprite(type, level), key = type + level;
  if (urls.has(key)) return urls.get(key);
  // Boş kenarları kırp ki küçük resimlerde bina kutuyu doldursun.
  const { width: W, height: H } = s.img, d = s.img.getContext('2d').getImageData(0, 0, W, H).data;
  let x0 = W, x1 = 0, y0 = H, y1 = 0;
  for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) if (d[(y * W + x) * 4 + 3] > 20) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const c = document.createElement('canvas'); c.width = x1 - x0 + 4; c.height = y1 - y0 + 4;
  c.getContext('2d').drawImage(s.img, -x0 + 2, -y0 + 2);
  const u = c.toDataURL(); urls.set(key, u); return u;
}
export function painter(ctx) { return new Painter(ctx); }

// ---- Birlikler. (x, y) ayak hizası, s ölçek, dir yön, team giysi rengi, t adım evresi
export function drawUnit(c, cls, age, x, y, s, dir, team, t = 0) {
  c.save(); c.translate(x, y); c.scale(s * dir, s); c.lineCap = 'round'; c.lineJoin = 'round';
  c.fillStyle = 'rgba(0,0,0,.22)'; c.beginPath(); c.ellipse(0, 1, cls === 'agir' ? 26 : cls === 'hizli' ? 18 : 9, cls === 'agir' ? 6 : 4, 0, 0, 7); c.fill();
  const L = (x1, y1, x2, y2, col, w = 2) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
  const O = (a, b, r, col, r2 = r, rot = 0) => { c.fillStyle = col; c.beginPath(); c.ellipse(a, b, r, r2, rot, 0, 7); c.fill(); };
  const B = (a, b, w, h, col, r = 2) => { c.fillStyle = col; c.beginPath(); c.roundRect(a, b, w, h, r); c.fill(); };
  const P = (pts, col) => { c.fillStyle = col; c.beginPath(); pts.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.closePath(); c.fill(); };
  const glow = (col, f) => { c.save(); c.shadowColor = col; c.shadowBlur = 8; f(); c.restore(); };
  const step = Math.sin(t) * 3, dark = shade(team, -0.35), skin = '#d9a27a';
  const cloth = [ '#8a5a33', '#b5702f', team, '#9aa3ab', team, team, '#5d6b45', '#2b3f52', '#dfe5ec', '#5b46b0'][age];
  const hat = [() => { O(0, -25, 4.6, '#3a2417', 3); }, () => { P([[-5, -23], [5, -23], [0, -32]], '#c98a3a'); }, () => { O(0, -24.5, 5, '#b9bec4', 4); P([[-6, -27], [4, -27], [0, -34], [-6, -32]], team); }, () => { O(0, -23, 5.2, '#a9b2ba', 5.2); L(1, -22, 5, -22, '#222', 1.6); }, () => { O(0, -26, 8, '#3b2a20', 2.4); O(0, -28, 4, '#3b2a20', 3); L(-3, -29, -9, -33, team, 3); }, () => { B(-5, -32, 10, 8, '#22262b', 1.5); L(-5, -25, 7, -25, '#d8a531', 1.6); }, () => { O(0, -25, 6, '#4b5b32', 4.5); }, () => { O(0, -23.5, 5.6, '#1c2b3a', 5.6); L(0, -23, 5, -23, '#45d6c2', 2.4); }, () => { O(0, -23, 6.4, '#eef2f6', 6.4); O(2, -23, 4, '#f0a24a', 3.6); }, () => { O(0, -23, 5.8, '#3a1f6b', 6); L(1, -23, 5.4, -23, '#ffd76a', 2.6); }][age];
  const man = (weapon, legs = true, oy = 0) => {
    c.save(); c.translate(0, oy);
    if (legs) { L(-2, -9, -2 - step, 0, shade(cloth === team ? team : '#4a3a2c', -0.3), 3.4); L(2, -9, 2 + step, 0, '#4a3a2c', 3.4); }
    B(-5, -19, 10, 12, cloth, 3); B(-5, -12, 10, 2.6, team, 0);
    O(0, -23, 4.4, skin); hat(); weapon?.(); O(6, -14, 2, skin); c.restore();
  };
  const gun = (len, col, w = 2.6) => { L(1, -13, 6, -14, '#6b4427', 3.4); L(5, -14, 5 + len, -15.5, col, w); };
  const horse = col => { const k = Math.sin(t * 1.3) * 4; for (const [a, d] of [[-9, k], [-6, -k], [7, -k], [10, k]]) L(a, -9, a + d, 0, shade(col, -0.25), 3); O(0, -12, 13, col, 6); P([[8, -15], [15, -27], [20, -26], [22, -21], [16, -19], [12, -9]], col); L(10, -18, 15, -27, shade(col, -0.45), 3); L(-12, -13, -17, -5, shade(col, -0.45), 3); };
  const wheel = (a, r, spokes = true) => { O(a, -r, r, '#3a2a1e'); O(a, -r, r * 0.7, spokes ? '#a5743f' : '#8b949b'); if (spokes) for (let i = 0; i < 3; i++) { const q = t * 0.5 + i * 1.05; L(a - Math.cos(q) * r * 0.7, -r - Math.sin(q) * r * 0.7, a + Math.cos(q) * r * 0.7, -r + Math.sin(q) * r * 0.7, '#3a2a1e', 1.4); } };

  if (cls === 'piyade') man([
    () => { L(6, -14, 13, -27, '#7a4f2e', 4); O(13, -27, 3.4, '#6a4326'); },
    () => { L(3, -4, 9, -34, '#7a4f2e', 2); P([[7, -33], [12, -32], [10.5, -40]], '#e0a04a'); O(-5, -13, 5, '#b5702f', 6); },
    () => { L(6, -14, 15, -20, '#dfe4e8', 3); B(-10, -21, 7, 15, team, 2); O(-6.5, -13.5, 2, '#d8a531'); },
    () => { L(6, -14, 16, -28, '#e8edf0', 3); L(5, -18, 10, -14, '#8a6a2f', 2.4); P([[-10, -20], [-2, -20], [-2, -12], [-6, -6], [-10, -12]], team); },
    () => gun(15, '#4a4a4d'), () => { gun(16, '#33363a'); L(21, -15.5, 27, -16, '#dfe4e8', 1.6); }, () => { gun(11, '#22262b', 3.4); B(5, -13, 3, 5, '#22262b', 1); },
    () => { L(-6, -18, -6, -6, '#45d6c2', 1.6); gun(12, '#1c2b3a', 4); L(10, -15, 16, -15.6, '#45d6c2', 1.4); },
    () => { gun(12, '#8f9aa8', 4); glow('#ff5d6c', () => O(18, -15.6, 1.8, '#ff5d6c')); },
    () => glow('#7dffcf', () => L(7, -15, 18, -33, '#b8ffe6', 3)),
  ][age]);
  else if (cls === 'menzilli') man([
    () => { L(6, -14, 9, -24, '#7a4f2e', 1.6); O(9, -28, 2.6, '#8d8880'); c.strokeStyle = '#7a4f2e'; c.lineWidth = 1.2; c.beginPath(); c.arc(9, -26, 5, 0.6, 5.5); c.stroke(); },
    ...Array(1).fill(() => { c.strokeStyle = '#7a4f2e'; c.lineWidth = 2.4; c.beginPath(); c.arc(4, -15, 11, -1.2, 1.2); c.stroke(); L(8, -25, 8, -5, '#efe6d2', 0.9); L(2, -15, 16, -15, '#dfe4e8', 1.4); }),
    () => { for (const i of [0, 1]) L(-7 + i * 2, -30, -4 + i * 2, -8, '#7a4f2e', 1.4); L(-2, -20, 18, -26, '#8a5a33', 2); P([[17, -28], [18, -24], [24, -28]], '#c8ced3'); },
    () => { L(3, -13, 16, -15, '#6b4427', 3.4); L(14, -22, 15, -8, '#8b949b', 2.4); }, () => { O(8, -22, 3.6, '#2b2b2e'); L(9, -26, 11, -29, '#f6a13a', 1.6); },
    () => { gun(20, '#33363a', 2); L(8, -18, 14, -18.6, '#8a6a2f', 2); }, () => { L(-8, -20, 16, -24, '#4b5b32', 5.5); P([[16, -27], [16, -21], [23, -25]], '#c0392b'); },
    () => { B(4, -16, 6, 5, '#1c2b3a', 1); B(8, -42, 14, 4, '#33475a', 2); L(5, -43, 12, -43, '#a8d5e8', 1.6); L(18, -43, 25, -43, '#a8d5e8', 1.6); glow('#ff5d6c', () => O(15, -37, 1.8, '#ff5d6c')); },
    () => { B(0, -20, 20, 7, '#aeb9c6', 3); glow('#7fd0ff', () => O(21, -16.5, 3, '#bfe9ff')); }, () => glow('#ffd76a', () => { L(2, -12, 20, -24, '#ffe9a8', 2.4); O(21, -25, 3, '#fff6d8'); }),
  ][age]);
  else if (cls === 'hizli') {
    if (age === 0) { const k = step; for (const [a, d] of [[4, k], [7, -k], [16, -k], [18, k]]) L(a, -6, a + d, 0, '#565c63', 2.4); O(11, -8, 9, '#747c84', 4.4); P([[17, -9], [20, -16], [22, -13], [28, -10], [22, -6]], '#747c84'); L(3, -9, -2, -13, '#565c63', 3); c.translate(-9, 0); man(() => L(6, -14, 13, -10, '#caa06a', 1)); }
    else if (age === 1) { c.save(); c.translate(9, 0); horse('#8a5a33'); c.restore(); c.save(); c.translate(-14, 0); man(() => L(2, -6, 14, -32, '#7a4f2e', 2), false, -5); B(-7, -15, 15, 10, '#b5702f', 3); wheel(0, 7); c.restore(); }
    else if (age <= 5) { horse(['', '', '#a9764a', '#e6e2da', '#5a3a26', '#2f2a28'][age]); if (age === 3) P([[-9, -17], [9, -17], [11, -6], [-11, -6]], team); man([0, 0, () => { c.strokeStyle = '#dfe4e8'; c.lineWidth = 2.6; c.beginPath(); c.arc(4, -20, 12, -0.9, 0.5); c.stroke(); }, () => { L(-8, -13, 27, -20, '#8a6a3f', 2.6); P([[26, -23], [27, -17], [34, -21]], '#dfe4e8'); }, () => L(6, -14, 13, -17, '#4a4a4d', 3), () => gun(12, '#33363a')][age], false, -9); }
    else if (age === 6) { B(-19, -13, 38, 9, '#6f7f5a', 3); P([[-6, -13], [-3, -21], [7, -21], [12, -13]], '#8fb3c4'); L(-12, -13, -12, -20, '#33363a', 3); L(-14, -21, 2, -23, '#22262b', 3); wheel(-11, 5, false); wheel(12, 5, false); B(-19, -9, 38, 2, team, 0); }
    else { const col = ['#1c2b3a', '#e6eaf0', '#5b46b0'][age - 7], g = ['#45d6c2', '#ff8a4c', '#ffd76a'][age - 7]; const lift = age === 7 ? 0 : -5 + Math.sin(t) * 1.2; if (age === 7) { wheel(-13, 6, false); wheel(14, 6, false); glow(g, () => { L(-13, -6, -12.9, -6, g, 4); L(14, -6, 14.1, -6, g, 4); }); } c.translate(0, lift); P([[-18, -10], [-8, -13], [8, -13], [20, -8], [12, -5], [-14, -5]], col); glow(g, () => L(-14, -6, 14, -6, g, 2)); man(() => { L(5, -14, 12, -13, '#8f9aa8', 2.6); }, false, -5); }
  } else {
    if (age === 0 || age === 2) { const col = age ? '#8f8d92' : '#7a4a2a', k = step; for (const [a, d] of [[-15, k], [-8, -k], [8, -k], [14, k]]) L(a, -12, a + d, -1, shade(col, -0.22), 7); O(-2, -21, 20, col, 13); O(17, -25, 10, col, 10); c.strokeStyle = col; c.lineWidth = 5; c.beginPath(); c.moveTo(25, -24); c.quadraticCurveTo(33, -12, 28, -4); c.stroke(); c.strokeStyle = '#f5ecd6'; c.lineWidth = 2.6; c.beginPath(); c.moveTo(22, -18); c.quadraticCurveTo(32, -12, 37, -22); c.stroke(); O(12, -26, 5, shade(col, -0.15), 7); O(21, -28, 1.3, '#111'); if (age) { P([[-14, -31], [8, -31], [10, -17], [-16, -17]], team); B(-10, -40, 15, 9, '#8a5a33', 2); } else O(0, -32, 14, shade(col, -0.2), 5); c.translate(-3, 0); man(() => L(3, -8, 10, -30, '#7a4f2e', 2), false, age ? -25 : -22); }
    else if (age === 1) { for (const a of [-14, 14]) wheel(a, 6); B(-22, -16, 44, 6, '#8a5a33'); P([[-24, -17], [24, -17], [16, -32], [-16, -32]], '#a9764a'); P([[-24, -17], [24, -17], [23, -20], [-23, -20]], team); L(-10, -12, 33, -12, '#6a4326', 6); P([[31, -17], [31, -7], [40, -12]], '#e0a04a'); }
    else if (age === 3) { for (const a of [-14, 14]) wheel(a, 6); B(-22, -14, 44, 5, '#8a5a33'); L(-8, -12, 2, -30, '#6a4326', 4); L(12, -12, 2, -30, '#6a4326', 4); L(-24, -20, 18, -42, '#8a5a33', 4); O(19, -44, 5, '#9b9994'); B(-28, -20, 10, 9, '#5f574d', 1); L(2, -30, 2, -38, team, 3); }
    else if (age === 4) { P([[-22, -4], [-4, -14], [2, -8], [-18, 0]], '#8a5a33'); L(-10, -15, 24, -23, '#a8792f', 11); L(22, -22.5, 25, -23.2, '#6e4d1c', 12); O(-12, -14.5, 5.5, '#a8792f'); wheel(2, 9); L(-10, -15, -10, -15.1, team, 5); }
    else if (age === 5) { B(-24, -20, 46, 15, '#5b5550', 4); B(-10, -29, 20, 10, '#6e665f', 3); L(8, -25, 28, -26, '#33363a', 4.5); B(-20, -34, 5, 15, '#33302e', 1); O(-19, -38 + step * 0.4, 5, 'rgba(230,230,230,.55)'); for (const a of [-16, -4, 8, 18]) wheel(a, 5, false); B(-24, -13, 46, 2.4, team, 0); }
    else if (age === 6) { B(-26, -11, 52, 11, '#33363a', 5); for (let i = -20; i <= 20; i += 8) O(i, -5.5, 3.4, '#7b838a'); P([[-24, -11], [-20, -18], [20, -18], [28, -11]], '#5d6b45'); P([[-12, -18], [-8, -27], [9, -27], [13, -18]], '#6f7f5a'); L(10, -23, 40, -24, '#4b5b32', 4); B(-8, -22, 9, 3, team, 1); }
    else if (age === 7) { L(-7, -20, -10 - step, -1, '#33475a', 6); L(7, -20, 9 + step, -1, '#33475a', 6); B(-15 - step, -3, 11, 4, '#1c2b3a', 1); B(4 + step, -3, 11, 4, '#1c2b3a', 1); B(-14, -42, 28, 22, '#3f5870', 5); B(-14, -27, 28, 3, team, 0); glow('#45d6c2', () => B(-2, -38, 14, 5, '#45d6c2', 2)); L(-14, -36, -19, -24, '#33475a', 6); L(12, -32, 33, -33, '#1c2b3a', 6); glow('#7fd0ff', () => O(34, -33, 2.6, '#bfe9ff')); }
    else if (age === 8) { c.translate(0, -12 + Math.sin(t / 2) * 1.5); P([[-30, -8], [-22, -20], [12, -20], [36, -10], [12, -3], [-22, -3]], '#dfe5ec'); P([[-22, -20], [-28, -31], [-12, -20]], team); B(-10, -26, 16, 7, '#aeb9c6', 3); B(12, -14, 10, 4, '#7fb6e8', 2); L(-4, -4, 18, -1, '#6f7b88', 4); glow('#ff8a4c', () => O(-31, -11, 5, '#ffc08a', 3)); }
    else { c.translate(0, -14 + Math.sin(t / 2) * 2); P([[-32, -10], [-10, -24], [40, -10], [-10, 2]], '#6a52c8'); P([[-32, -10], [-10, -24], [40, -10]], '#8f76ee'); P([[-24, -12], [-30, -32], [-6, -21]], team); P([[-24, -8], [-30, 9], [-6, 0]], dark); glow('#ffd76a', () => { O(4, -13, 6, '#fff2c4', 3.6); O(-33, -10, 4, '#ff9fe0', 5); L(16, -10, 38, -10, '#ffd76a', 2); }); }
  }
  c.restore();
}
const uurl = new Map();
export function unitURL(cls, age) {
  const k = cls + age; if (uurl.has(k)) return uurl.get(k);
  const e = document.createElement('canvas'); e.width = 176; e.height = 144; const c = e.getContext('2d');
  const s = cls === 'agir' ? 1.95 : cls === 'hizli' ? 2.3 : 2.75;
  drawUnit(c, cls, age, cls === 'agir' ? 80 : cls === 'hizli' ? 82 : 76, 132, s, 1, '#3f7fd0', 0.6);
  const u = e.toDataURL(); uurl.set(k, u); return u;
}

// ---- Portreler
const purl = new Map();
export function portraitURL(p) {
  if (purl.has(p.id)) return purl.get(p.id);
  const e = document.createElement('canvas'); e.width = e.height = 160; const c = e.getContext('2d'), { skin, hair, hat, cloth, beard } = p.look;
  c.scale(1.6, 1.6);
  const O = (x, y, r, f, q = r) => { c.fillStyle = f; c.beginPath(); c.ellipse(x, y, r, q, 0, 0, 7); c.fill(); };
  const P = (d, f) => { c.fillStyle = f; c.fill(new Path2D(d)); };
  const long = !beard;
  if (long) P('M26 46 Q24 18 50 17 Q76 18 74 46 L77 78 Q50 88 23 78 Z', shade(hair, -0.15));
  P('M10 100 Q12 74 38 70 L62 70 Q88 74 90 100 Z', cloth); P('M38 70 L50 86 L62 70 L58 66 L42 66 Z', shade(cloth, -0.25)); P('M42 58 H58 V72 L50 80 L42 72 Z', shade(skin, -0.14));
  O(50, 44, 19, skin, 22);
  if (beard) P('M31 44 Q32 70 50 73 Q68 70 69 44 Q64 56 50 55 Q36 56 31 44 Z', hair);
  P('M30 42 Q28 20 50 19 Q72 20 70 42 Q66 30 56 29 Q42 33 34 31 Q31 36 30 42 Z', hair);
  if (hat !== 'vizor') { O(42, 43, 2.5, '#1d1a1a', 3); O(58, 43, 2.5, '#1d1a1a', 3); O(43, 42, 0.9, '#fff'); O(59, 42, 0.9, '#fff'); }
  c.strokeStyle = shade(hair, -0.2); c.lineWidth = 2.2; c.lineCap = 'round'; c.beginPath(); c.moveTo(38, 37.5); c.lineTo(45, 36.5); c.moveTo(55, 36.5); c.lineTo(62, 37.5); c.stroke();
  c.strokeStyle = shade(skin, -0.35); c.lineWidth = 1.8; c.beginPath(); c.moveTo(50, 44); c.lineTo(49, 50); c.lineTo(51.5, 50.5); c.stroke();
  c.strokeStyle = '#7c3b32'; c.beginPath(); c.moveTo(44, 57); c.quadraticCurveTo(50, 60.5, 56, 57); c.stroke();
  ({
    kemik() { c.strokeStyle = '#f2e7cf'; c.lineWidth = 5; c.beginPath(); c.moveTo(34, 24); c.lineTo(66, 16); c.stroke(); for (const [x, y] of [[33, 21], [32, 26], [67, 13], [69, 18]]) O(x, y, 4, '#f2e7cf'); },
    tac() { P('M31 30 L29 12 L40 21 L50 8 L60 21 L71 12 L69 30 Z', '#e0a04a'); O(50, 22, 3.4, '#3fa7a0'); },
    migfer() { P('M28 48 Q26 14 50 13 Q74 14 72 48 L65 48 L64 33 H36 L35 48 Z', '#c0a050'); P('M44 14 Q50 -2 78 8 Q80 26 74 34 Q72 14 50 14 Z', '#b8372f'); },
    bork() { P('M30 30 Q26 4 50 4 Q74 4 70 30 Z', '#f4efe4'); P('M29 32 Q50 22 71 32 L71 25 Q50 16 29 25 Z', '#c0392b'); O(50, 22, 3, '#d8a531'); },
    tuylu() { O(50, 24, 30, '#3a2a3e', 7); P('M34 24 Q34 8 50 8 Q66 8 66 24 Z', '#4b3650'); P('M60 20 Q76 -4 92 10 Q84 22 64 24 Z', '#f0c05a'); },
    kasket() { P('M28 28 Q30 10 50 10 Q70 10 72 28 Z', shade(cloth, -0.2)); P('M28 28 Q50 22 72 28 L74 34 Q50 28 30 35 Z', '#16181b'); O(50, 20, 4, '#d8a531'); },
    bere() { P('M28 28 Q24 8 52 9 Q82 10 78 26 Q60 22 28 28 Z', '#7d2f2f'); O(38, 21, 3.4, '#d8a531'); },
    vizor() { P('M29 38 Q50 32 71 38 L70 48 Q50 52 30 48 Z', '#10202e'); c.save(); c.shadowColor = '#45d6c2'; c.shadowBlur = 10; P('M34 41 Q50 37 66 41 L65 44 Q50 41 35 44 Z', '#7dfff0'); c.restore(); },
    cam() { c.save(); c.globalAlpha = 0.32; O(50, 43, 32, '#bfe3ff', 33); c.restore(); c.strokeStyle = '#f1f5f9'; c.lineWidth = 3.4; c.beginPath(); c.ellipse(50, 43, 32, 33, 0, 0, 7); c.stroke(); c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.arc(50, 43, 26, 3.5, 4.3); c.stroke(); },
    hale() { c.save(); c.shadowColor = '#ffd76a'; c.shadowBlur = 12; c.strokeStyle = '#ffe9a8'; c.lineWidth = 3; c.beginPath(); c.ellipse(50, 13, 21, 6, 0, 0, 7); c.stroke(); O(50, 29, 3, '#fff2c4'); c.restore(); },
    bant() { P('M30 33 Q50 24 70 33 L70 27 Q50 18 30 27 Z', '#e4572e'); },
    defne() { for (let i = 0; i < 7; i++) for (const d of [-1, 1]) { c.save(); c.translate(50 + d * (22 - i * 3), 34 - i * 2.7); c.rotate(d * (0.5 + i * 0.12)); O(0, 0, 2.6, '#7fa04a', 5.4); c.restore(); } },
    sarik() { O(50, 21, 25, '#f3ead7', 13); c.strokeStyle = '#cdbf9f'; c.lineWidth = 2; for (const k of [0, 6, 12]) { c.beginPath(); c.moveTo(27, 22 + k / 3); c.quadraticCurveTo(50, 5 + k, 73, 22 + k / 3); c.stroke(); } O(50, 9, 6, '#b8372f', 5); },
    silindir() { P('M34 24 L32 -4 H68 L66 24 Z', '#1e2226'); P('M33 20 L34 13 H66 L67 20 Z', '#b5702f'); O(50, 25, 28, '#16191c', 5); },
  })[hat]?.();
  const u = e.toDataURL(); purl.set(p.id, u); return u;
}
