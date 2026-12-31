// İnternetsiz sürüm: sunucunun yaptığı işi cihazda yapar. /api isteklerini karşılar, kaydı localStorage'da tutar.
import * as R from '/shared/rules.js';
import { BUILDINGS, CLASSES, COMMANDERS } from '/shared/data.js';

const ANAHTAR = 'caglar1', HIZLAR = [1, 10, 60];
const RAKIP = [['Demirkent', 0], ['Akhisarlı', -1], ['Bozkurtlar', 0], ['Yelken', 1], ['Kızılova', -1], ['Göktepe', 0], ['Karaburun', 1]];
const zar = () => crypto.getRandomValues(new Uint32Array(1))[0];
class Hata extends Error { constructor(status, msg) { super(msg); this.status = status; } }

let k = null; try { k = JSON.parse(localStorage.getItem(ANAHTAR)); } catch { /* bozuk kayıt: yeniden başla */ }
if (!k?.s) k = { hiz: 10, s: R.newState(Date.now(), 10), raporlar: [], no: 1, rakip: {} };
R.migrate(k.s);
const yaz = () => { try { localStorage.setItem(ANAHTAR, JSON.stringify(k)); } catch { k.raporlar.length = Math.min(k.raporlar.length, 3); try { localStorage.setItem(ANAHTAR, JSON.stringify(k)); } catch { /* yer yok */ } } };

/** Bilgisayar rakibi: oyuncunun çağına yakın, orta güçte bir şehir. Oyuncu çağ atlayınca yenilenir. */
function rakip(i, now) {
  const age = Math.max(0, Math.min(R.MAX_AGE, k.s.age + RAKIP[i][1])); let f = k.rakip[i];
  if (!f || f.age !== age) {
    f = R.newState(now, 1); f.age = age; f.shield = 0; const L = age * 2 + 1 + i % 3;
    for (const b of f.buildings) b.level = L;
    for (const t of Object.keys(BUILDINGS)) while (f.buildings.filter(b => b.type === t).length < Math.min(R.limit(t, age), t === 'savunma' ? 1 + (i >> 1) : 2)) { const y = R.freeSpot(f, t); if (!y) break; f.buildings.push({ id: f.nextId++, type: t, x: y[0], y: y[1], level: L, up: null }); }
    ['piyade', 'menzilli', 'hizli'].forEach((c, n) => { f.units[`${c}:${age}`] = 3 + Math.round(age * (0.8 + i * 0.3)) + (i + n) % 3; });
    const c = COMMANDERS[Math.min(age, i % 3 + Math.max(0, age - 2))]; f.commanders = [{ id: c.id, level: 1 + (age >> 1), xp: 0 }]; f.defCommander = c.id;
    const cap = R.capacity(f); for (const r in f.res) f.res[r] = cap * 0.5; k.rakip[i] = f;
  }
  f.hiz = 1; R.advance(f, now); return f;
}
const durum = now => { R.advance(k.s, now); k.s.hiz = k.hiz; return { now, me: { id: 1, name: 'Oyuncu', x: 0, y: 0 }, unseen: k.raporlar.filter(r => !r.seen).length, state: k.s }; };
const rapor = (now, r) => { k.raporlar.unshift({ id: k.no++, at: now, seen: 1, ...r }); k.raporlar.length = Math.min(15, k.raporlar.length); return r; };
/** Kurallar yarıda hata verirse kayıt bozulmasın diye kopya üstünde çalışır. */
const dene = is => { const eski = JSON.stringify(k); try { return is(); } catch (e) { k = JSON.parse(eski); throw e; } };

const YOL = {
  durum: (b, now) => durum(now),
  kayit: (b, now) => durum(now), giris: (b, now) => durum(now), cikis: () => ({}),
  eylem: (b, now) => { durum(now); R.act(k.s, b, now); return durum(now); },
  sefer: (b, now) => { durum(now); const stage = k.s.stage, w = R.campaign(k.s, b, now, zar()), r = rapor(now, { kind: 'sefer', stage, ...w }); return { ...durum(now), battle: r }; },
  saldiri: (b, now) => { const i = b.target - 2; if (!RAKIP[i]) throw new Hata(404, 'Bu şehir bulunamadı.'); durum(now); const w = R.attack(k.s, rakip(i, now), b, now, zar()), r = rapor(now, { kind: 'saldiri', ...w, attacker: 'Oyuncu', defender: RAKIP[i][0] }); return { ...durum(now), battle: r }; },
  dunya: (b, now) => { durum(now); const kart = (id, name, x, y, s) => ({ id, name, x, y, age: s.age, score: R.score(s), shield: s.shield, wins: s.wins, me: id === 1, online: id === 1 });
    return { now, players: [kart(1, 'Oyuncu', 0, 0, k.s), ...RAKIP.map(([ad], i) => { const a = (i + 1) * 2.399963, d = 90 * Math.sqrt(i + 1.5); return kart(i + 2, ad, Math.round(Math.cos(a) * d), Math.round(Math.sin(a) * d), rakip(i, now)); })].sort((a, b) => b.score - a.score) }; },
  raporlar: () => { const reports = structuredClone(k.raporlar); for (const r of k.raporlar) r.seen = 1; return { reports }; },
};
const asil = window.fetch.bind(window);
window.fetch = async (url, o = {}) => {
  const m = /^\/api\/(\w+)$/.exec(url); if (!m) return asil(url, o);
  let status = 200, out;
  try { if (!Object.hasOwn(YOL, m[1])) throw new Hata(404, 'Bulunamadı.'); out = dene(() => YOL[m[1]](o.body ? JSON.parse(o.body) : {}, Date.now())); yaz(); }
  catch (e) { status = e instanceof Hata ? e.status : e instanceof R.RuleError ? 400 : 500; if (status === 500) console.error(e); out = { error: status === 500 ? 'Beklenmeyen bir hata oldu.' : e.message }; }
  return new Response(JSON.stringify(out), { status, headers: { 'content-type': 'application/json' } });
};
window.EventSource = class { addEventListener() {} close() {} };

// Çıkış düğmesinin yerinde oyun hızı durur: tek kişilik oyunda hesap yok.
const kok = document.documentElement, goster = () => kok.style.setProperty('--hiz', `"${k.hiz}x"`); goster();
document.head.insertAdjacentHTML('beforeend', '<style>.hesap [data-act=logout] svg{display:none}.hesap [data-act=logout]::after{content:var(--hiz);font-weight:800;font-size:15px}</style>');
addEventListener('click', e => {
  const b = e.target.closest?.('[data-act=logout]'); if (!b) return; e.stopImmediatePropagation(); e.preventDefault();
  durum(Date.now()); k.hiz = HIZLAR[(HIZLAR.indexOf(k.hiz) + 1) % HIZLAR.length]; k.s.hiz = k.hiz; yaz(); goster();
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = `Oyun hızı ${k.hiz}x. Yeni başlayan işlerde geçerli.`; document.getElementById('toasts').replaceChildren(t); setTimeout(() => t.remove(), 3000);
  document.dispatchEvent(new Event('visibilitychange'));
}, true);
new MutationObserver(() => { const b = document.querySelector('.hesap [data-act=logout]'); if (b && b.title !== 'Oyun hızı') { b.title = 'Oyun hızı'; b.setAttribute('aria-label', 'Oyun hızını değiştir'); } }).observe(document.getElementById('app'), { childList: true, subtree: true });
/** Android geri tuşu: açık bir şey varsa kapatır ve true döner. */
window.geri = () => { const s = document.querySelector('.savas'); if (s) { ([...s.querySelectorAll('button')].filter(b => b.offsetParent).at(-1))?.click(); return true; } if (document.querySelector('.panel, .yerles')) { dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); return true; } return false; };
