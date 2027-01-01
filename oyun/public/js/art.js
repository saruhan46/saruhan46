// Oyunun bütün görselleri araclar/gorsel içindeki Blender sahnelerinden çekilir; burada yüklenip yerleştirilir.
import { BUILDINGS } from '/shared/data.js';
import { eraOf } from '/shared/rules.js';
import { GORSEL } from './gorsel.js';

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

const imgs = new Map();
/** Görseli bir kez ister; hazır olana kadar çizenler boş geçer. */
export function img(ad) { let i = imgs.get(ad); if (!i) { i = new Image(); i.decoding = 'async'; i.src = `/img/${ad}.webp`; imgs.set(ad, i); } return i; }
export const ready = i => i.complete && i.naturalWidth > 0;
export const preload = adlar => Promise.all(adlar.map(a => img(a).decode().catch(() => {})));
const IMP0 = 'osmanli';
/** Görsel anahtarı: taş devri yapıları ortaktır, sonrası imparatorluğa göre değişir. */
export const binaKey = (type, era, imp) => era ? `${imp ?? IMP0}-${type}${era}` : type + era;
export const birlikKey = (cls, age, imp) => `${imp ?? IMP0}-${cls}${age}`;
export const eraImages = (a, imp) => [`doku/yol${a}`, ...['3-1', '4-1', '3-2', '4-2'].map(k => `dunya/${Math.max(0, a - 7)}-${k}`)].concat([0, 1, 2].map(v => `doga/agac${a}${v}`), [0, 1].map(v => `doga/kaya${a}${v}`), `doga/koylu${a}`, Object.keys(BUILDINGS).map(t => `bina/${binaKey(t, a, imp)}`));

export function poly(c, pts, fill, stroke) { c.beginPath(); pts.forEach((p, i) => { const [a, b] = iso(...p); i ? c.lineTo(a, b) : c.moveTo(a, b); }); c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = 1.4; c.stroke(); } }
/** Tek kareli doğa görselini kökü (x, y) olacak biçimde çizer. */
export function drawProp(c, ad, x, y, k = 1) { const i = img(`doga/${ad}`), [w, h, ox, oy] = GORSEL.doga[ad]; if (ready(i)) c.drawImage(i, x - ox * k, y - oy * k, w * k, h * k); }
/** Köylü: yon 0 sağ-aşağı, 1 sol-aşağı, 2 sol-yukarı, 3 sağ-yukarı. */
export function drawVillager(c, age, kadin, yon, adim, x, y) {
  const i = img(`doga/koylu${age}`), [w, h, ox, oy] = GORSEL.doga[`koylu${age}`]; if (!ready(i)) return; const W = i.naturalWidth / 8, f = kadin * 4 + (yon > 1 ? 2 : 0) + adim;
  c.save(); c.translate(x, y); if (yon === 1 || yon === 2) c.scale(-1, 1); c.drawImage(i, f * W, 0, W, i.naturalHeight, -ox, -oy, w, h); c.restore();
}
/** Bina görseli ve ölçüleri. Çağ içindeki her seviye binayı biraz büyütür. */
export function buildingSprite(type, level, imp) { const era = eraOf(Math.max(1, level)), key = binaKey(type, era, imp), [w, h, ox, oy] = GORSEL.bina[key]; return { img: img(`bina/${key}`), w, h, ox, oy, n: BUILDINGS[type].size, k: 0.92 + 0.04 * ((Math.max(1, level) - 1) % 3) }; }
/** (x, y): binanın arka köşesinin ekrandaki yeri. */
export function drawBuilding(c, type, level, x, y, z = 1, imp) { const s = buildingSprite(type, level, imp), m = s.n * TH / 2, k = s.k * z; if (ready(s.img)) c.drawImage(s.img, x - s.ox * k, y + m * z - (s.oy + m) * k, s.w * k, s.h * k); }
export const buildingURL = (type, level, imp) => `/img/bina/${binaKey(type, eraOf(Math.max(1, level)), imp)}.webp`;
export const unitURL = (cls, age, imp) => `/img/birlik/${birlikKey(cls, age, imp)}-on.webp`;
/** 2.-7. çağın komutanları her imparatorlukta başka kişidir. */
const KENDI = new Set(['inanna', 'leon', 'alaca', 'ferro', 'nevra', 'atlas']);
export const portraitURL = (id, imp) => `/img/portre/${imp && KENDI.has(id) ? `${imp}-` : ''}${id}.webp`;
export const rulerURL = imp => `/img/portre/${imp}-hukumdar.webp`;
/** Birlik; ayakları (x, y) noktasında. dir: 1 sağa, -1 sola. kare: 0 hazır, 1-2 yürüyüş, 3 vuruş (yoksa 0). */
export function drawUnit(c, cls, age, x, y, s, dir, imp, kare = 0) {
  const key = birlikKey(cls, age, imp), i = img(`birlik/${key}`), [w, h, ox, oy, n] = GORSEL.birlik[key]; if (!ready(i)) return; const W = i.naturalWidth / n;
  c.save(); c.translate(x, y); c.scale(dir * s, s); c.drawImage(i, (kare < n ? kare : 0) * W, 0, W, i.naturalHeight, -ox, -oy, w, h); c.restore();
}
export const strikes = (cls, age, imp) => GORSEL.birlik[birlikKey(cls, age, imp)][4] > 3;
/** Çit, sur ve kapı parçası; (x, y) karonun ortası. yarim: 1 yalnız ilk yarısı, 2 yalnız ikinci yarısı. */
export function drawWall(c, ad, x, y, k = 1, yarim = 0) {
  const i = img(`sur/${ad}`), [w, h, ox, oy] = GORSEL.sur[ad]; if (!ready(i)) return;
  if (!yarim) return c.drawImage(i, x - ox * k, y - oy * k, w * k, h * k);
  const sag = ad[1] === 'x', orta = x + (sag ? 16 : -16) * k; c.save(); c.beginPath(); c.rect((yarim === 1) === sag ? orta - 400 : orta, y - 400, 400, 800); c.clip(); c.drawImage(i, x - ox * k, y - oy * k, w * k, h * k); c.restore();
}
