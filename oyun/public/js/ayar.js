// Oyuncunun bu cihazdaki tercihleri. Oyun kaydından ayrıdır.
const AD = 'caglar-ayar';
export const VARSAYILAN = { efekt: 0.8, muzik: 0.35, ortam: 0.5, kalite: 'yuksek', bulut: true, sarsinti: true, isik: 'gunduz', dil: 'tr'};
const TUR = { kalite: ['yuksek', 'orta', 'dusuk'], isik: ['gunduz', 'aksam', 'gece', 'saat'], dil: ['tr', 'en'] };
export const ayar = { ...VARSAYILAN };
try { const k = JSON.parse(localStorage.getItem(AD)) ?? {}; for (const a in ayar) if (typeof k[a] === typeof ayar[a] && (!TUR[a] || TUR[a].includes(k[a]))) ayar[a] = k[a]; } catch { /* bozuk kayıt: varsayılanlar */ }
const dinleyen = new Set();
export const ayarDinle = f => { dinleyen.add(f); return () => dinleyen.delete(f); };
export function ayarla(a, v) {
  if (!(a in ayar)) return; ayar[a] = typeof ayar[a] === 'number' ? Math.max(0, Math.min(1, +v || 0)) : v;
  try { localStorage.setItem(AD, JSON.stringify(ayar)); } catch { /* yer yok */ } for (const f of dinleyen) f(a, ayar[a]);
}
/** Çizim inceliği: ekran çarpanı ve parçacık oranı. */
export const kalite = () => ({ yuksek: { dpr: 2, parca: 1, asker: 1 }, orta: { dpr: 1.5, parca: 0.6, asker: 0.8 }, dusuk: { dpr: 1, parca: 0.3, asker: 0.6 } })[ayar.kalite];
