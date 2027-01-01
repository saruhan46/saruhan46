// Sesler araclar/ses/uret.py ile üretilir. Tarayıcı izin verene (ilk dokunuşa) kadar sessiz kalır.
import { ayar, ayarDinle } from './ayar.js';

let ctx = null; const kanal = {}, tampon = new Map(), son = new Map(); let acikMuzik = null, acikOrtam = null, istenen = { muzik: null, ortam: null };
const egri = v => v * v;
function kur() {
  if (ctx) return ctx; const A = window.AudioContext ?? window.webkitAudioContext; if (!A) return null;
  ctx = new A(); const sik = ctx.createDynamicsCompressor(); sik.threshold.value = -14; sik.ratio.value = 6; sik.connect(ctx.destination);
  for (const k of ['efekt', 'muzik', 'ortam']) { kanal[k] = ctx.createGain(); kanal[k].gain.value = egri(ayar[k]); kanal[k].connect(sik); }
  return ctx;
}
const yukle = ad => { if (!tampon.has(ad)) tampon.set(ad, fetch(`/ses/${ad}.mp3`).then(r => { if (!r.ok) throw new Error(ad); return r.arrayBuffer(); }).then(b => ctx.decodeAudioData(b)).catch(() => { tampon.delete(ad); return null; })); return tampon.get(ad); };
/** Kısa bir ses çalar. kuvvet 0-1, sag -1 sol … 1 sağ. Aynı ses üst üste binip gürültü yapmasın diye `ara` ms bekletilir. */
export async function cal(ad, { kuvvet = 1, hiz = 1, sag = 0, ara = 45 } = {}) {
  if (!ctx || ctx.state !== 'running' || !ayar.efekt || document.hidden) return; const t = performance.now(); if (t - (son.get(ad) ?? -1e9) < ara) return; son.set(ad, t);
  const b = await yukle(ad); if (!b || performance.now() - t > 700) return;
  const k = ctx.createBufferSource(), g = ctx.createGain(); k.buffer = b; k.playbackRate.value = hiz; g.gain.value = kuvvet; k.connect(g);
  if (sag && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, sag)); g.connect(p).connect(kanal.efekt); } else g.connect(kanal.efekt); k.start();
}
export const hazirla = adlar => { if (ctx) adlar.forEach(yukle); };
async function dongu(ad, tur, eski) {
  if (eski?.ad === ad) return eski; if (eski) { const g = eski.g.gain; g.cancelScheduledValues(ctx.currentTime); g.setTargetAtTime(0, ctx.currentTime, 0.5); eski.k.stop(ctx.currentTime + 2.5); }
  if (!ad) return null; const b = await yukle(ad); if (!b || istenen[tur] !== ad) return null;
  const k = ctx.createBufferSource(), g = ctx.createGain(); k.buffer = b; k.loop = true; g.gain.value = 0; g.gain.setTargetAtTime(1, ctx.currentTime, 0.8); k.connect(g).connect(kanal[tur]); k.start(); return { ad, k, g };
}
let isMuzik = Promise.resolve(), isOrtam = Promise.resolve();
const uygula = () => { if (!ctx) return; isMuzik = isMuzik.then(async () => { acikMuzik = await dongu(istenen.muzik, 'muzik', acikMuzik); }); isOrtam = isOrtam.then(async () => { acikOrtam = await dongu(istenen.ortam, 'ortam', acikOrtam); }); };
export function muzik(imp) { const a = imp ? `muzik_${imp}` : null; if (a !== istenen.muzik) { istenen.muzik = a; uygula(); } }
/** doga, kent, uzay, savas ya da null */
export function ortam(ad) { const a = ad ? `ortam_${ad}` : null; if (a !== istenen.ortam) { istenen.ortam = a; uygula(); } }
ayarDinle((a, v) => { if (kanal[a]) kanal[a].gain.setTargetAtTime(egri(v), ctx.currentTime, 0.05); });
const uyandir = () => { if (kur() && ctx.state !== 'running' && !document.hidden) ctx.resume().then(uygula, () => {}); else if (ctx) uygula(); hazirla(['tik', 'ac', 'kapat']); removeEventListener('pointerdown', uyandir, true); removeEventListener('keydown', uyandir, true); };
addEventListener('pointerdown', uyandir, true); addEventListener('keydown', uyandir, true);
document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) ctx.suspend(); else ctx.resume().catch(() => {}); });
/** Testler için: neyin çaldığı. */
export const sesDurumu = () => ({ durum: ctx?.state ?? 'yok', muzik: acikMuzik?.ad ?? null, ortam: acikOrtam?.ad ?? null, yuklu: [...tampon.keys()] });
window.sesDurumu = sesDurumu;
