// Dünya haritası: 128 x 128 kare, 6 x 6 karelik 21 x 21 bölge. Oyuncu ortadaki 13 bölgeyle başlar, komşu bölgeleri açar.
import { ARAZI } from './arazi.js';

export const DUNYA = 128, BOLGE = 6, SIRA = 21, ORTA = 64;
/** Karenin arazisi: o ova, a orman, c çöl, k kumsal, d dağ, n akarsu, g göl, s deniz. */
export const arazi = (x, y) => ARAZI[y]?.[x] ?? 's';
export const kurulur = (x, y) => 'oack'.includes(arazi(x, y));
/** Karenin bölge numarası; harita kenarındaki tek sıra kare bölgesizdir. */
export const bolgeNo = (x, y) => x > 0 && y > 0 && x < 127 && y < 127 ? Math.floor((x - 1) / BOLGE) * SIRA + Math.floor((y - 1) / BOLGE) : -1;
/** Bölgenin ilk (arka) karesi. */
export const bolgeYeri = b => [Math.floor(b / SIRA) * BOLGE + 1, b % SIRA * BOLGE + 1];
export const komsular = b => { const i = Math.floor(b / SIRA), j = b % SIRA; return [[i - 1, j], [i + 1, j], [i, j - 1], [i, j + 1]].filter(([a, c]) => a >= 0 && c >= 0 && a < SIRA && c < SIRA).map(([a, c]) => a * SIRA + c); };

export const BASLANGIC = new Set();
for (let i = 0; i < SIRA; i++) for (let j = 0; j < SIRA; j++) if (Math.abs(i - 10) + Math.abs(j - 10) <= 2) BASLANGIC.add(i * SIRA + j);

export const TURLER = {
  ova: { ad: 'Ova', res: 'gida' }, orman: { ad: 'Orman', res: 'malzeme' }, col: { ad: 'Çöl', res: 'altin' },
  kiyi: { ad: 'Kıyı', res: 'gida' }, etek: { ad: 'Dağ eteği', res: 'bilgi' },
};
/** Her bölgenin türü; deniz ve dağ gibi yerleşilemeyen bölgelerde null. */
export const BOLGELER = Array.from({ length: SIRA * SIRA }, (_, b) => {
  const i = Math.floor(b / SIRA), j = b % SIRA; if (Math.min(i, j) < 2 || Math.max(i, j) > SIRA - 3) return null; // dünyanın ucu hep karanlık
  const [x0, y0] = bolgeYeri(b), n = { o: 0, a: 0, c: 0, k: 0, d: 0, n: 0, g: 0, s: 0 };
  for (let y = 0; y < BOLGE; y++) for (let x = 0; x < BOLGE; x++) n[arazi(x0 + x, y0 + y)]++;
  if (n.o + n.a + n.c + n.k < 9) return null;
  if (n.d >= 6) return 'etek';
  if (n.k + n.s + n.g + n.n >= 8) return 'kiyi';
  return n.c >= n.o && n.c >= n.a ? 'col' : n.a > n.o ? 'orman' : 'ova';
});
