// Saf oyun kuralları: durum + eylem + zaman -> yeni durum. Ağ ve veritabanı bilmez.
import { AGES, BUILDINGS, CLASSES, TECH_SLOTS, COMMANDERS, MANAGERS, unitName, techName } from './data.js';
import { fight, rng } from './battle.js';
import { EMPIRES, empBonus, empireFor, buildingNameOf } from './imparatorluk.js';
import { BASLANGIC, BOLGELER, TURLER, ORTA, DUNYA, arazi, bolgeNo, bolgeYeri, komsular, kurulur } from './harita.js';

export class RuleError extends Error {}
const fail = msg => { throw new RuleError(msg); };
const need = (ok, msg) => { if (!ok) fail(msg); };

export const MAX_AGE = AGES.length - 1;
export const HOUR = 3600e3;
export const STAGES = AGES.length * 5;
export const NEWBIE_SHIELD = 72 * HOUR;
export const DEFEAT_SHIELD = 6 * HOUR;
const PRODUCES = { gida: 'gida', malzeme: 'malzeme', altin: 'altin', arastirma: 'bilgi' };
/**
 * Sayı ölçeği. Bütün miktarlar (üretim, maliyet, depo, ödül) aynı bölenle küçülür: 1. seviyede 10, ortada 100,
 * 30. seviyede 1000. Böylece ilk çağda sayılar kesirleşmez, son çağda milyonlara çıkmaz; oranlar değişmez.
 */
const KUCUL = 1.172, KUCUL_CAG = KUCUL ** 3;
const BASE_RATE = { gida: 60, malzeme: 60, altin: 40, bilgi: 26 };
/** İnşaat, araştırma ve eğitim süreleri çarpanı. */
const SURE = 1.25;
const WORKERS = new Set(['gida', 'malzeme', 'altin', 'arastirma', 'kisla']);
export const ASSIGNABLE = new Set(['gida', 'malzeme', 'altin', 'arastirma', 'kisla', 'merkez']);
/** Elmas oyunda üretilmez: satın alınır ya da arada sırada küçük hediye olarak gelir. */
export const ELMAS_BASLANGIC = 20, HEDIYE = 8, HEDIYE_ARA = 48 * HOUR, CAG_ELMASI = 10, KALE_ELMASI = 3;
export const EKIP_UCRETI = [120, 240, 400, 600];
/** Geliştirici denemesinde (s.test) bedel ve nüfus sınırı yoktur, inşaat iki saniyede biter. */
const TEST_INSAAT = 2000;
const TECH_RES = { gida: 'tarim', malzeme: 'uretim', altin: 'ticaret', bilgi: 'bilim' };

// ---- Toprak
export const LAND_PER_AGE = 4;
export const LAND_BONUS = 0.02;
export const owns = (s, b) => BASLANGIC.has(b) || s.toprak.includes(b);
/** Şimdi sınır komşusu olan, yerleşilebilir bölgeler. */
export const openLand = s => [...new Set([...BASLANGIC, ...s.toprak].flatMap(komsular))].filter(b => BOLGELER[b] && !owns(s, b));
export const landLimit = s => LAND_PER_AGE * (s.age + 1);
export const landCost = s => { const v = nice(30 * (1.3 ** 0.75 / KUCUL_CAG ** 0.25) ** s.toprak.length * (1 - empBonus(s, 'toprak'))); return { malzeme: v, altin: v }; };
/** Neden toprak açılamaz? Açılabiliyorsa null. */
export const landBlock = s => s.toprak.length < landLimit(s) ? null : s.age < MAX_AGE ? 'Bu çağın toprak sınırına ulaştın; çağ atla.' : 'Açılabilecek bütün toprağı açtın.';
/** Bölgelerin üretime katkısı: { gida: 0.04, ... } */
export function landBonus(s) {
  const out = { gida: 0, malzeme: 0, altin: 0, bilgi: 0 };
  for (const b of s.toprak) out[TURLER[BOLGELER[b]].res] += LAND_BONUS;
  return out;
}
/** Eski kayıtları günceller: kare haritadaki şehirleri taşır, kaynakları yeni ölçeğe çevirir. */
export function migrate(s) {
  if (!s.toprak) {
    s.toprak = [];
    const all = s.buildings; s.buildings = [];
    for (const b of [...all].sort((p, q) => BUILDINGS[q.type].size - BUILDINGS[p.type].size)) {
      b.x += 57; b.y += 57;
      if (!fits(s, b.type, b.x, b.y)) { const y = freeSpot(s, b.type, b.x, b.y); if (y) [b.x, b.y] = y; }
      s.buildings.push(b);
    }
    s.buildings.sort((p, q) => p.id - q.id);
  }
  if ((s.v ?? 1) < 3) {
    const k = 10 * KUCUL_CAG ** (s.age + 0.5);
    for (const r in s.res) s.res[r] /= k;
    s.imp ??= null; s.surlar ??= {}; s.v = 3;
  }
  if (s.v < 4) {
    // Kışla ve araştırma kampüsü 3x3 oldu: sığmayanlar en yakın boş yere taşınır, yer yoksa komşu toprak bedelsiz açılır.
    const buyuk = s.buildings.filter(b => BUYUYEN.has(b.type)); s.buildings = s.buildings.filter(b => !BUYUYEN.has(b.type));
    for (const b of buyuk) {
      let y = [[0, 0], [-1, 0], [0, -1], [-1, -1]].map(([i, j]) => [b.x + i, b.y + j]).find(p => fits(s, b.type, ...p)) ?? freeSpot(s, b.type, b.x, b.y);
      while (!y) { const t = openLand(s)[0]; if (t === undefined) break; s.toprak.push(t); y = freeSpot(s, b.type, b.x, b.y); }
      if (y) [b.x, b.y] = y;
      s.buildings.push(b);
    }
    s.buildings.sort((p, q) => p.id - q.id);
    s.elmas = ELMAS_BASLANGIC; s.ekip = 0; s.hediye = s.t; s.v = 4;
  }
  return s;
}
const BUYUYEN = new Set(['kisla', 'arastirma']);
/** Yeni bina, kurulduğu çağın ilk seviyesinden başlar. */
export const startLevel = s => s.age * 3 + 1;
export const maxLevel = age => (age + 1) * 3;
export const eraOf = level => Math.min(MAX_AGE, Math.floor((Math.max(1, level) - 1) / 3));
export const buildingName = (b, imp) => buildingNameOf(b.type, eraOf(b.level), imp);
export function limit(type, age) {
  switch (type) {
    case 'ev': return 3 + age;
    case 'gida': case 'malzeme': return 2 + (age >> 1);
    case 'altin': return 1 + ((age + 1) >> 1);
    case 'arastirma': case 'kisla': case 'depo': return 1 + Math.floor(age / 3);
    case 'sosyal': return 1 + (age >> 1);
    case 'savunma': return 2 + age;
    default: return 1;
  }
}

export function newState(now, hiz = 1) {
  return {
    v: 4, imp: null, hiz, t: now, age: 0, nextId: 4,
    res: { gida: 40, malzeme: 40, altin: 20, bilgi: 12 },
    buildings: [
      { id: 1, type: 'merkez', x: 62, y: 62, level: 1, up: null },
      { id: 2, type: 'ev', x: 59, y: 62, level: 1, up: null },
      { id: 3, type: 'gida', x: 62, y: 59, level: 1, up: null },
    ],
    toprak: [], surlar: {}, techs: [], research: null,
    units: {}, train: [],
    commanders: [], defCommander: null, managers: [],
    stage: 0, wins: 0, shield: now + NEWBIE_SHIELD,
    elmas: ELMAS_BASLANGIC, ekip: 0, hediye: now + HEDIYE_ARA,
  };
}

// ---- Türetilen değerler
export const hasTech = (s, slot, age) => s.techs.includes(slot + age);
const techCount = (s, slot) => s.techs.reduce((n, t) => n + t.startsWith(slot), 0);
const byType = (s, type) => s.buildings.filter(b => b.type === type);
export const centre = s => s.buildings.find(b => b.type === 'merkez');
const scale = (cost, k) => Object.fromEntries(Object.entries(cost).map(([r, v]) => [r, nice(v * k)]));
function nice(v) {
  if (v < 100) return Math.max(1, Math.round(v));
  const p = 10 ** (Math.floor(Math.log10(v)) - 1);
  return Math.round(v / p) * p;
}

export const managerBonus = (m, type) =>
  (0.1 + 0.04 * m.level) * (MANAGERS.find(x => x.id === m.id).spec === type ? 2 : 1);
function bonusAt(s, b) {
  const m = s.managers.find(m => m.b === b.id);
  return m ? managerBonus(m, b.type) : 0;
}
const bonusSum = (s, type) => byType(s, type).reduce((t, b) => t + bonusAt(s, b), 0);

export const buildingRate = (type, level) => level ? BASE_RATE[PRODUCES[type]] * (1.3 / KUCUL) ** (level - 1) : 0;
/** Saatlik üretim. */
export function rates(s) {
  const c = 6 * (1.3 / KUCUL) ** (centre(s).level - 1);
  const out = { gida: c, malzeme: c, altin: c, bilgi: c / 3 };
  for (const b of s.buildings) {
    const r = PRODUCES[b.type];
    if (r) out[r] += buildingRate(b.type, b.level) * (1 + bonusAt(s, b));
  }
  const land = landBonus(s), mutlu = mutluluk(s);
  land.altin += gecitBonus(s);
  for (const r in out) out[r] *= (1 + land[r] + mutlu + empBonus(s, r)) * (1 + 0.1 * techCount(s, TECH_RES[r])) * s.hiz;
  return out;
}
/** Sosyal alanlar halkı mutlu eder: her biri bütün üretimi artırır, toplamda en çok +%20. */
export const mutlulukOf = level => level ? 0.02 + 0.001 * level : 0;
export const mutluluk = s => Math.min(0.2, byType(s, 'sosyal').reduce((t, b) => t + mutlulukOf(b.level), 0));
export const storeOf = level => level ? 150 * (1.42 / KUCUL) ** (level - 1) : 0;
export const capacity = s => nice(storeOf(centre(s).level) + byType(s, 'depo').reduce((t, b) => t + storeOf(b.level), 0));
export const housing = (type, level) => !level ? 0 : type === 'ev' ? 12 + 6 * (level - 1) : type === 'merkez' ? 10 + 5 * level : 0;
export const workers = (type, level) => WORKERS.has(type) ? 4 + level : 0;
export function population(s) {
  let max = 0, work = 0, army = 0;
  for (const b of s.buildings) {
    max += housing(b.type, b.level);
    work += workers(b.type, b.up ? b.up.to : b.level);
  }
  for (const k in s.units) army += s.units[k] * CLASSES[parseUnit(k).cls].pop;
  for (const q of s.train) army += q.left * CLASSES[parseUnit(q.unit).cls].pop;
  max = Math.round(max * (1 + empBonus(s, 'nufus')));
  return { max, work, army, free: s.test ? 1e6 : max - work - army };
}
export const crews = s => 2 + (s.age >= 4) + (s.age >= 7) + (s.ekip ?? 0);
export const upgradeCost = (type, level) => scale(BUILDINGS[type].cost, 0.1 * (1.42 / KUCUL) ** level);
/**
 * Yeni binanın bedeli: kurulduğu seviyeye tek tek yükseltmekle aynı toplam. Böylece yıkıp yeniden kurmak
 * hiçbir zaman yükseltmekten ucuz olmaz; süresi de üç seviye yükseltmekten uzundur.
 */
export function buildCost(type, to) {
  const out = {};
  for (let l = 0; l < to; l++) for (const [r, v] of Object.entries(upgradeCost(type, l))) out[r] = (out[r] ?? 0) + v;
  return scale(out, 1);
}
export function buildTime(s, type, to) {
  let t = 0;
  for (let l = 0; l < to; l++) t += upgradeTime(s, type, l);
  return s.test ? TEST_INSAAT : Math.round(Math.max(upgradeTime(s, type, to - 1), t * 0.65));
}
/** Yıkım işçiliği; binanın malzemesi geri gelmez. */
export const demolishCost = b => ({ altin: nice(0.3 * Object.values(upgradeCost(b.type, Math.max(0, b.level - 1))).reduce((x, y) => x + y, 0)) });
export const upgradeTime = (s, type, level) => s.test ? TEST_INSAAT :
  Math.round(SURE * BUILDINGS[type].time * 1000 * 1.36 ** level / (1 + bonusSum(s, 'merkez') + empBonus(s, 'insaat')) / s.hiz);
export const techCost = (slot, age) => {
  const k = TECH_SLOTS[slot].cost * (2.75 / KUCUL_CAG) ** age;
  return { bilgi: nice(5 * k), altin: nice(4 * k) };
};
export const techTime = (s, slot, age) => s.test ? 0 :
  Math.round(SURE * 25e3 * TECH_SLOTS[slot].cost * 1.95 ** age / (1 + bonusSum(s, 'arastirma') + empBonus(s, 'arastirma')) / s.hiz);
/** Çağ atlamak için bu çağın seferlerinden kazanılması gereken. */
export const SEFER_SARTI = 3;
const enYuksek = (s, type) => s.buildings.reduce((m, b) => b.type === type ? Math.max(m, b.level) : m, 0);
/** Sonraki çağın bedeli ve on şartı; son çağda null. */
export function ageUp(s) {
  if (s.age >= MAX_AGE) return null;
  const v = nice(1.25 * 150 * (1.42 / KUCUL) ** (3 * s.age + 2) * Math.min(1.4, 0.35 + 0.15 * s.age));
  const level = maxLevel(s.age), sefer = s.age * 5 + SEFER_SARTI;
  const sart = [
    { tur: 'bina', bina: 'merkez', n: level, ok: centre(s).level >= level },
    ...Object.keys(TECH_SLOTS).map(slot => ({ tur: 'tek', slot, ok: hasTech(s, slot, s.age) })),
    ...['arastirma', 'kisla'].map(bina => ({ tur: 'bina', bina, n: level - 1, ok: enYuksek(s, bina) >= level - 1 })),
    { tur: 'sefer', n: SEFER_SARTI, var: Math.max(0, Math.min(SEFER_SARTI, s.stage - s.age * 5)), ok: s.stage >= sefer },
  ];
  return { cost: { gida: v, malzeme: v, altin: nice(v / 2) }, sart, level, missing: sart.filter(x => x.tur === 'tek' && !x.ok).map(x => x.slot), ready: sart.every(x => x.ok) };
}

// ---- Binaların birbirine ve araştırmaya bağlılığı
const TEK_SARTI = { gida: 'tarim', malzeme: 'uretim', altin: 'ticaret', kisla: 'silah', savunma: 'zirh', komuta: 'bilim' };
const TEK_SARTI_ILK = { altin: 'uretim', savunma: 'silah', komuta: 'ticaret' };
/** Binanın yeni çağ sürümünü açan teknoloji: { slot, age } ya da null. */
export function techFor(type, level) { const age = eraOf(level), slot = (age ? TEK_SARTI : TEK_SARTI_ILK)[type]; return slot ? { slot, age } : null; }
// [bağlı olunan bina, kaç seviye gerisinde olabilir]
const BAGLI = { sosyal: [['ev', 1]], merkez: [['ev', 1], ['malzeme', 1]], altin: [['gida', 2]], depo: [['malzeme', 2]], kisla: [['ev', 1]], savunma: [['kisla', 2]], komuta: [['kisla', 1], ['arastirma', 2]] };
/** `type` binasını `to` seviyesine çıkarmanın şartları: [{ tur, ok, ... }] */
export function gerekler(s, type, to) {
  const out = [], t = techFor(type, to);
  if (type !== 'merkez' && to > 1) out.push({ tur: 'bina', bina: 'merkez', n: to - 1 });
  for (const [bina, geri] of BAGLI[type] ?? []) out.push({ tur: 'bina', bina, n: Math.max(1, to - geri) });
  for (const g of out) g.ok = enYuksek(s, g.bina) >= g.n;
  if (t) out.push({ tur: 'tek', ...t, ok: hasTech(s, t.slot, t.age) });
  return out;
}
export const gerekMetni = (s, g) => g.tur === 'tek' ? `Önce ${techName(g.slot, g.age)} araştırılmalı.` : `Önce ${buildingNameOf(g.bina, eraOf(g.n), s.imp)} ${g.n}. seviye olmalı.`;
const gerekBlock = (s, type, to) => { const g = gerekler(s, type, to).find(g => !g.ok); return g ? gerekMetni(s, g) : null; };
/** Neden kurulamaz? Yer ve kaynak dışında engel yoksa null. */
export function buildBlock(s, type) {
  const to = startLevel(s);
  if (byType(s, type).length >= limit(type, s.age)) return 'Bu çağda bu binadan daha fazla kuramazsın.';
  return gerekBlock(s, type, to)
    ?? (ekipDolu(s) ? 'Bütün inşaat ekipleri meşgul.' : workers(type, to) > population(s).free ? 'Boş nüfus yok; önce ev kur.' : null);
}

// ---- Çit, sur ve kapı: karo karo döşenir, çağla birlikte yenilenir
export const SURLAR = { cit: { ad: 'Çit', guc: 0.1 }, sur: { ad: 'Sur', guc: 1 }, kapi: { ad: 'Kapı', guc: 1 }, kopru: { ad: 'Köprü', guc: 0 } };
export const surLimit = s => 60 + 20 * s.age;
export const kopruLimit = s => 15 + 5 * s.age;
const kopruSay = s => Object.values(s.surlar).filter(t => t === 'kopru').length;
/** Kurulu duvar parçası ya da (tip köprüyse) köprü sayısı. */
export const surSay = (s, tip) => tip === 'kopru' ? kopruSay(s) : Object.keys(s.surlar).length - kopruSay(s);
export const surCost = (tip, age) => ({ malzeme: Math.max(1, Math.round((tip === 'cit' ? 1 : tip === 'sur' ? 3 : tip === 'kopru' ? 6 : 8) * 1.45 ** age)) });
export const surBlock = (s, tip) => (tip === 'sur' || tip === 'kapi') && !hasTech(s, 'uretim', 0) ? `Önce ${techName('uretim', 0)} araştırılmalı.` : null;
/** Surların savunmaya katkısı: birliklerin dayanıklılığı en çok +%25. */
export const surBonus = s => Math.min(0.25, Object.values(s.surlar).reduce((t, k) => t + SURLAR[k].guc, 0) * 0.004);
/** Köprü yalnızca akarsuya, sahip olunan toprağın iki kare yakınına kadar kurulur; öbürleri karaya. */
const suKonur = (s, x, y) => arazi(x, y) === 'n' && [-2, 0, 2].some(i => [-2, 0, 2].some(j => owns(s, bolgeNo(x + i, y + j))));
export const kopruMu = (s, x, y) => s.surlar?.[`${x},${y}`] === 'kopru';
/** Köprünün uzandığı yön: komşu köprü varsa onun yönü, yoksa suyun dar olduğu yön. */
export function kopruYon(s, x, y) {
  const a = kopruMu(s, x - 1, y) || kopruMu(s, x + 1, y), b = kopruMu(s, x, y - 1) || kopruMu(s, x, y + 1);
  if (a !== b) return a ? 'x' : 'y';
  const en = (i, j) => { let n = 0; for (const k of [1, -1]) for (let q = k; Math.abs(q) < 40 && arazi(x + i * q, y + j * q) === 'n'; q += k) n++; return n; };
  return en(1, 0) <= en(0, 1) ? 'x' : 'y';
}
/** İki kıyıyı birleştiren tamamlanmış köprü sayısı. */
export function gecitler(s) {
  let n = 0;
  for (const k in s.surlar) {
    if (s.surlar[k] !== 'kopru') continue;
    let [x, y] = k.split(',').map(Number); const yon = kopruYon(s, x, y), i = +(yon === 'x'), j = 1 - i;
    if (!kurulur(x - i, y - j)) continue;
    while (kopruMu(s, x, y)) { x += i; y += j; }
    n += kurulur(x, y);
  }
  return n;
}
/** Tamamlanan her köprü ticareti canlandırır: altın +%2, en çok +%10. */
export const gecitBonus = s => Math.min(0.1, 0.02 * gecitler(s));
export const surKonur = (s, x, y, tip) => Number.isInteger(x) && Number.isInteger(y) && (tip === 'kopru' ? suKonur(s, x, y) : kurulur(x, y) && owns(s, bolgeNo(x, y)))
  && !s.buildings.some(b => { const n = BUILDINGS[b.type].size; return x >= b.x && x < b.x + n && y >= b.y && y < b.y + n; });

export const unitKey = (cls, age) => `${cls}:${age}`;
export const parseUnit = key => { const [cls, age] = key.split(':'); return { cls, age: +age }; };
export const unitCost = (cls, age) => scale(CLASSES[cls].cost, 0.1 * (2.1 / KUCUL_CAG) ** age);
export const unitTime = (s, cls, age) => {
  if (s.test) return 0;
  const levels = byType(s, 'kisla').reduce((t, b) => t + (b.level ? 0.9 + 0.1 * b.level : 0), 0) || 1;
  return Math.round(SURE * CLASSES[cls].time * 1000 * 1.75 ** age / levels / (1 + bonusSum(s, 'kisla') + empBonus(s, 'egitim')) / s.hiz);
};
export const baseStats = (cls, age) => ({ atk: CLASSES[cls].atk * 1.45 ** age, hp: CLASSES[cls].hp * 1.45 ** age });
export const unitUnlocked = (s, cls, age) => age <= s.age && (!CLASSES[cls].tech || hasTech(s, CLASSES[cls].tech, age));

export const hireCost = i => ({ altin: nice(12 * (2.5 / KUCUL_CAG) ** i), gida: nice(15 * (2.5 / KUCUL_CAG) ** i) });
export const managerUpCost = (m) => {
  const i = MANAGERS.findIndex(x => x.id === m.id);
  return { altin: nice(10 * (2.3 / KUCUL_CAG) ** i * 1.7 ** m.level) };
};
export const xpNeed = level => 50 * level;
export const commanderBonus = level => ({ all: 0.02 * level, cls: 0.08 + 0.02 * level });

/** Bir ordunun savaş gücündeki yığınları (teknoloji, komuta binası ve komutan dahil). */
export function stacksOf(s, army, cmd) {
  const hall = s.buildings.find(b => b.type === 'komuta')?.level ?? 0;
  const def = cmd && COMMANDERS.find(c => c.id === cmd.id);
  const bonus = cmd ? commanderBonus(cmd.level) : { all: 0, cls: 0 };
  return Object.entries(army).filter(([, n]) => n > 0).map(([key, n]) => {
    const { cls, age } = parseUnit(key), st = baseStats(cls, age);
    const k = 1 + bonus.all + (def?.cls === cls ? bonus.cls : 0) + 0.01 * hall;
    return { key, cls, age, n,
      atk: st.atk * (k + 0.05 * techCount(s, 'silah') + empBonus(s, 'atk:' + cls)),
      hp: st.hp * (k + 0.05 * techCount(s, 'zirh') + empBonus(s, 'hp:' + cls)) };
  });
}
export const stackPower = stacks => Math.round(stacks.reduce((t, x) => t + x.n * Math.sqrt(x.atk * x.hp), 0) / 2);
export const towers = s => byType(s, 'savunma').filter(b => b.level).map(b => ({
  key: 'kule' + b.id, cls: 'kule', age: eraOf(b.level), n: 1,
  atk: 26 * 1.16 ** (b.level - 1), hp: 160 * 1.16 ** (b.level - 1),
}));
export function score(s) {
  const lv = s.buildings.reduce((t, b) => t + b.level ** 1.5, 0);
  return Math.round(lv * 5 + s.techs.length * 40 + s.age * 500 + stackPower(stacksOf(s, s.units)) / 4 + s.wins * 20);
}

// ---- Zaman
/** Durumu `now` anına getirir; biten işleri sırayla uygular. */
export function advance(s, now) {
  for (;;) {
    let at = now, done = null;
    const see = (t, fn) => { if (t <= at) { at = t; done = fn; } };
    for (const b of s.buildings) if (b.up) see(b.up.end, () => { b.level = b.up.to; b.up = null; });
    if (s.research) see(s.research.end, () => { s.techs.push(s.research.id); s.research = null; });
    const q = s.train[0];
    if (q) see(q.next, () => {
      s.units[q.unit] = (s.units[q.unit] ?? 0) + 1;
      if (--q.left <= 0) { s.train.shift(); if (s.train[0]) s.train[0].next = at + s.train[0].each; }
      else q.next += q.each;
    });
    const dt = Math.max(0, at - s.t) / HOUR;
    if (dt) {
      const r = rates(s), cap = capacity(s);
      for (const k in r) if (s.res[k] < cap) s.res[k] = Math.min(cap, s.res[k] + r[k] * dt);
    }
    s.t = Math.max(s.t, at);
    if (!done) return s;
    done();
  }
}

// ---- Eylemler
export const canPay = (s, cost) => !!s.test || Object.entries(cost).every(([r, v]) => s.res[r] >= v);
const pay = (s, cost) => {
  need(canPay(s, cost), 'Yeterli kaynağın yok.');
  if (s.test) return;
  for (const r in cost) s.res[r] -= cost[r];
};
export const busyCrews = s => s.buildings.filter(b => b.up).length;
const ekipDolu = s => !s.test && busyCrews(s) >= crews(s);

// ---- Elmas
export const elmasVar = (s, n) => !!s.test || (s.elmas ?? 0) >= n;
const elmasOde = (s, n) => { need(elmasVar(s, n), 'Yeterli elmasın yok.'); if (!s.test) s.elmas -= n; };
/** Kalan süreyi bitirmenin bedeli: her on dakika bir elmas. */
export const bitirUcreti = ms => Math.max(1, Math.ceil(ms / 600e3));
/** Yarıya indirmek en az yarı fiyattır; art arda yarılamak bitirmekten ucuza gelmez. */
export const yariUcreti = ms => Math.max(1, Math.ceil(bitirUcreti(ms) / 2));
export const ekipUcreti = s => EKIP_UCRETI[s.ekip ?? 0] ?? null;
/** Depodaki boşluğu doldurmanın bedeli; res: tek kaynak. */
export const doldurUcreti = (s, res) => { const cap = capacity(s), bos = Math.max(0, cap - s.res[res]); return bos < 1 ? 0 : Math.max(1, Math.ceil(bos / cap * (6 + 3 * s.age))); };
export const kalanIs = (s, tur, id, now) => tur === 'bina' ? s.buildings.find(b => b.id === id)?.up?.end - now : tur === 'arastirma' ? s.research?.end - now : tur === 'egitim' && s.train[0] ? s.train[0].next + s.train[0].each * (s.train[0].left - 1) - now : NaN;
const own = (obj, key) => typeof key === 'string' && Object.hasOwn(obj, key);
const int = (v, min, max, msg) => { need(Number.isInteger(v) && v >= min && v <= max, msg); return v; };
export function fits(s, type, x, y, ignore) {
  const n = BUILDINGS[type].size;
  if (!Number.isInteger(x) || !Number.isInteger(y)) return false;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (!kurulur(x + i, y + j) || !owns(s, bolgeNo(x + i, y + j))) return false;
  for (const k in s.surlar) { const [u, v] = k.split(',').map(Number); if (u >= x && u < x + n && v >= y && v < y + n) return false; }
  return s.buildings.every(b => {
    const m = BUILDINGS[b.type].size;
    return b.id === ignore || x + n <= b.x || b.x + m <= x || y + n <= b.y || b.y + m <= y;
  });
}
/** Verilen noktaya en yakın boş yer; yoksa null. */
export function freeSpot(s, type, cx = ORTA, cy = ORTA) {
  let best = null, d = Infinity; const n = BUILDINGS[type].size;
  for (const b of [...BASLANGIC, ...s.toprak]) {
    const [x0, y0] = bolgeYeri(b);
    for (let y = y0; y < Math.min(DUNYA, y0 + 6); y++) for (let x = x0; x < x0 + 6; x++) {
      const q = (x + n / 2 - cx) ** 2 + (y + n / 2 - cy) ** 2;
      if (q < d && fits(s, type, x, y)) { d = q; best = [x, y]; }
    }
  }
  return best;
}
const find = (s, id) => s.buildings.find(b => b.id === id) ?? fail('Bina bulunamadı.');

/** Neden yükseltilemez? Yükseltilebiliyorsa null. */
export function upgradeBlock(s, b) {
  if (b.up) return 'Bu binada çalışma sürüyor.';
  if (b.level >= maxLevel(s.age)) return s.age < MAX_AGE ? 'Daha ileri seviye için çağ atla.' : 'En yüksek seviyede.';
  const g = gerekBlock(s, b.type, b.level + 1);
  if (g) return g;
  if (ekipDolu(s)) return 'Bütün inşaat ekipleri meşgul.';
  if (workers(b.type, b.level + 1) - workers(b.type, b.level) > population(s).free) return 'Boş nüfus yok; ev kur veya yükselt.';
  return null;
}

const ACTIONS = {
  empire(s, { id }) {
    need(own(EMPIRES, id), 'Böyle bir imparatorluk yok.');
    need(!s.imp, 'İmparatorluğunu zaten seçtin.');
    s.imp = id;
  },
  /** tip: cit, sur, kapi veya sil; yer: [[x, y], ...] */
  wall(s, { tip, yer }) {
    need(Array.isArray(yer) && yer.length > 0 && yer.length <= 80 && yer.every(p => Array.isArray(p) && p.length === 2), 'Yer seç.');
    if (tip === 'sil') { for (const [x, y] of yer) delete s.surlar[`${x},${y}`]; return; }
    need(own(SURLAR, tip), 'Böyle bir duvar yok.');
    const block = surBlock(s, tip);
    need(!block, block);
    const yeni = [...new Set(yer.map(([x, y]) => { need(surKonur(s, x, y, tip), tip === 'kopru' ? 'Köprü yalnızca akarsuya kurulur.' : 'Duvar buraya kurulamaz.'); return `${x},${y}`; }))].filter(k => s.surlar[k] !== tip);
    const sinir = tip === 'kopru' ? kopruLimit(s) : surLimit(s);
    need(surSay(s, tip) + yeni.filter(k => !s.surlar[k]).length <= sinir, `Bu çağda en çok ${sinir} parça ${tip === 'kopru' ? 'köprü' : 'duvar'} kurabilirsin.`);
    pay(s, { malzeme: surCost(tip, s.age).malzeme * yeni.length });
    for (const k of yeni) s.surlar[k] = tip;
  },
  build(s, { type, x, y }, now) {
    need(own(BUILDINGS, type), 'Böyle bir bina yok.');
    const block = buildBlock(s, type), to = startLevel(s);
    need(!block, block);
    need(fits(s, type, x, y), 'Bina buraya sığmıyor.');
    pay(s, buildCost(type, to));
    s.buildings.push({ id: s.nextId++, type, x, y, level: 0, up: { to, start: now, end: now + buildTime(s, type, to) } });
  },
  upgrade(s, { id }, now) {
    const b = find(s, id), block = upgradeBlock(s, b);
    need(!block, block);
    pay(s, upgradeCost(b.type, b.level));
    b.up = { to: b.level + 1, start: now, end: now + upgradeTime(s, b.type, b.level) };
  },
  move(s, { id, x, y }) {
    const b = find(s, id);
    need(fits(s, b.type, x, y, b.id), 'Bina buraya sığmıyor.');
    b.x = x; b.y = y;
  },
  expand(s, { b }) {
    need(Number.isInteger(b) && openLand(s).includes(b), 'Yalnızca sınırındaki toprağı açabilirsin.');
    const block = landBlock(s);
    need(!block, block);
    pay(s, landCost(s));
    s.toprak.push(b);
  },
  demolish(s, { id }) {
    const b = find(s, id);
    need(b.type !== 'merkez', 'Merkez yıkılamaz.');
    need(!b.up, 'Çalışma sürerken yıkılamaz.');
    need(housing(b.type, b.level) <= population(s).free, 'Bu evde yaşayanlara yer kalmaz.');
    pay(s, demolishCost(b));
    s.buildings = s.buildings.filter(o => o !== b);
    for (const m of s.managers) if (m.b === b.id) m.b = null;
  },
  research(s, { slot, age }, now) {
    need(own(TECH_SLOTS, slot), 'Böyle bir teknoloji yok.');
    int(age, 0, s.age, 'Bu teknoloji daha ileri bir çağın.');
    need(byType(s, 'arastirma').some(b => b.level), 'Önce araştırma merkezi kur.');
    need(!s.research, 'Zaten bir araştırma sürüyor.');
    need(!hasTech(s, slot, age), 'Bu teknoloji zaten biliniyor.');
    need(TECH_SLOTS[slot].req.every(r => hasTech(s, r, age)), 'Önce bir önceki teknolojiyi araştır.');
    pay(s, techCost(slot, age));
    s.research = { id: slot + age, start: now, end: now + techTime(s, slot, age) };
  },
  ageUp(s) {
    const a = ageUp(s);
    need(a, 'Son çağdasın.');
    need(!a.missing.length, 'Önce bu çağın altı teknolojisini de araştır.');
    need(a.ready, `Şartlar tamam değil: ${a.sart.filter(x => x.ok).length}/${a.sart.length}.`);
    pay(s, a.cost);
    s.age++;
    s.elmas += CAG_ELMASI;
  },
  /** tur: bina (id ile), arastirma, egitim. yari: kalan süreyi yarıya indirir, yoksa hemen bitirir. */
  hizlandir(s, { tur, id, yari }, now) {
    const ms = kalanIs(s, tur, id, now);
    need(ms > 0, 'Hızlandırılacak bir iş yok.');
    elmasOde(s, yari === true ? yariUcreti(ms) : bitirUcreti(ms));
    const k = yari === true ? 0.5 : 0;
    if (tur === 'egitim') { const q = s.train[0]; q.next = now + Math.round((q.next - now) * k); q.each = Math.round(q.each * k); return; }
    const is = tur === 'bina' ? find(s, id).up : s.research;
    is.start = Math.round(now - (now - is.start) * (k || 1)); is.end = now + Math.round(ms * k);
  },
  ekipAl(s) {
    const n = ekipUcreti(s);
    need(n, 'En çok ekip sayısına ulaştın.');
    elmasOde(s, n);
    s.ekip++;
  },
  depoDoldur(s, { res }) {
    need(own(s.res, res), 'Böyle bir kaynak yok.');
    const n = doldurUcreti(s, res);
    need(n, 'Bu depo zaten dolu.');
    elmasOde(s, n);
    s.res[res] = Math.max(s.res[res], capacity(s));
  },
  hediye(s, _, now) {
    need(now >= s.hediye, 'Sıradaki hediyenin zamanı gelmedi.');
    s.elmas += HEDIYE; s.hediye = now + HEDIYE_ARA;
  },
  /** Yalnızca geliştirici denemesi: bütün şehri sonraki çağa taşır. */
  testCag(s) {
    need(s.test, 'Bu yalnızca deneme kipinde çalışır.');
    need(s.age < MAX_AGE, 'Son çağdasın.');
    for (const t in TECH_SLOTS) if (!hasTech(s, t, s.age)) s.techs.push(t + s.age);
    if (s.research?.id.endsWith(s.age)) s.research = null;
    s.stage = Math.max(s.stage, s.age * 5 + SEFER_SARTI); s.age++;
    for (const b of s.buildings) { b.up = null; b.level = startLevel(s); }
  },
  train(s, { cls, age, n }, now) {
    need(own(CLASSES, cls), 'Böyle bir birlik yok.');
    int(age, 0, s.age, 'Bu birlik daha ileri bir çağın.');
    int(n, 1, 100, 'Tek seferde 1 ile 100 arasında asker eğitebilirsin.');
    need(byType(s, 'kisla').some(b => b.level), 'Önce kışla kur.');
    need(unitUnlocked(s, cls, age), 'Bu birliğin teknolojisi araştırılmadı.');
    need(s.train.length < 5, 'Eğitim sırası dolu.');
    need(n * CLASSES[cls].pop <= population(s).free, 'Boş nüfus yetmiyor; ev kur veya yükselt.');
    const c = unitCost(cls, age);
    for (const r in c) c[r] *= n;
    pay(s, c);
    const each = unitTime(s, cls, age);
    s.train.push({ unit: unitKey(cls, age), n, left: n, each, next: now + each });
  },
  disband(s, { unit, n }) {
    need(own(s.units, unit), 'Böyle bir birliğin yok.');
    int(n, 1, s.units[unit], 'O kadar askerin yok.');
    if (!(s.units[unit] -= n)) delete s.units[unit];
  },
  hireCommander(s, { id }) {
    const i = COMMANDERS.findIndex(c => c.id === id);
    need(i >= 0, 'Böyle bir komutan yok.');
    need(i <= s.age, `${AGES[i]} gerekiyor.`);
    need(!s.commanders.some(c => c.id === id), 'Bu komutan zaten seninle.');
    need(s.buildings.some(b => b.type === 'komuta' && b.level), 'Önce komuta binasını kur.');
    pay(s, hireCost(i));
    s.commanders.push({ id, level: 1, xp: 0 });
    s.defCommander ??= id;
  },
  setDefCommander(s, { id }) {
    need(s.commanders.some(c => c.id === id), 'Bu komutan sende yok.');
    s.defCommander = id;
  },
  hireManager(s, { id }) {
    const i = MANAGERS.findIndex(c => c.id === id);
    need(i >= 0, 'Böyle bir yönetici yok.');
    need(i <= s.age, `${AGES[i]} gerekiyor.`);
    need(!s.managers.some(c => c.id === id), 'Bu yönetici zaten seninle.');
    pay(s, hireCost(i));
    s.managers.push({ id, level: 1, b: null });
  },
  assignManager(s, { id, building }) {
    const m = s.managers.find(m => m.id === id) ?? fail('Bu yönetici sende yok.');
    if (building === null) { m.b = null; return; }
    const b = find(s, building);
    need(ASSIGNABLE.has(b.type), 'Bu binaya yönetici atanamaz.');
    for (const o of s.managers) if (o.b === b.id) o.b = null;
    m.b = b.id;
  },
  upgradeManager(s, { id }) {
    const m = s.managers.find(m => m.id === id) ?? fail('Bu yönetici sende yok.');
    need(m.level < 10, 'Yönetici en yüksek seviyede.');
    pay(s, managerUpCost(m));
    m.level++;
  },
};
export function act(s, action, now) {
  need(own(ACTIONS, action?.type), 'Bilinmeyen eylem.');
  advance(s, now);
  ACTIONS[action.type](s, action.data ?? {}, now);
  if (s.test || action.type === 'hizlandir') advance(s, now);
  return s;
}

// ---- Savaş
export function stageInfo(stage) {
  const age = Math.floor(stage / 5), i = stage % 5, r = rng(stage * 7919 + 17);
  const total = Math.round((4 + i * 3) * (1 + age) ** 1.35);
  const mix = { piyade: 1, menzilli: i > 0 ? 0.4 + r() * 0.8 : 0, hizli: i > 1 ? 0.2 + r() * 0.6 : 0, agir: i > 2 ? 0.2 + r() * 0.4 : 0 };
  const sum = Object.values(mix).reduce((a, b) => a + b);
  const army = {};
  for (const c in mix) { const n = Math.round(total * mix[c] / sum); if (n) army[unitKey(c, age)] = n; }
  const k = 1 + age * 0.12;
  const stacks = Object.entries(army).map(([key, n]) => {
    const { cls } = parseUnit(key), st = baseStats(cls, age);
    return { key, cls, age, n, atk: st.atk * k, hp: st.hp * k };
  });
  const v = 26 * (2.2 / KUCUL_CAG) ** age * (1 + i * 0.35);
  return { stage, age, boss: i === 4, stacks, reward: { gida: nice(v), malzeme: nice(v), altin: nice(v * 0.6), bilgi: nice(v * 0.25) } };
}

function checkArmy(s, army, commander) {
  need(army && typeof army === 'object' && !Array.isArray(army), 'Ordu seç.');
  const out = {};
  for (const [k, n] of Object.entries(army)) {
    if (n === 0) continue;
    need(own(s.units, k), 'Böyle bir birliğin yok.');
    out[k] = int(n, 1, s.units[k], 'O kadar askerin yok.');
  }
  need(Object.keys(out).length, 'En az bir asker seç.');
  const cmd = commander == null ? null : s.commanders.find(c => c.id === commander) ?? fail('Bu komutan sende yok.');
  return { army: out, cmd };
}
function applyLosses(s, side, back) {
  const losses = {};
  for (const x of side) {
    if (x.cls === 'kule') continue;
    x.lost = Math.round((x.start - x.end) * (1 - back));
    losses[x.key] = x.lost;
    if (!(s.units[x.key] -= x.lost)) delete s.units[x.key];
  }
}
function giveXp(cmd, xp) {
  if (!cmd || cmd.level >= 20) return;
  cmd.xp += xp;
  while (cmd.level < 20 && cmd.xp >= xpNeed(cmd.level)) { cmd.xp -= xpNeed(cmd.level); cmd.level++; }
}
const abilityOf = cmd => cmd ? COMMANDERS.find(c => c.id === cmd.id).ability : null;
const gain = (s, loot) => {
  const cap = capacity(s), got = {};
  for (const r in loot) {
    got[r] = Math.max(0, Math.floor(Math.min(loot[r], cap - s.res[r])));
    s.res[r] += got[r];
  }
  return got;
};

/** Seferde karşılaşılan imparatorluk. */
export const campaignFoe = (stage, imp) => empireFor(stage * 2 + 1, imp);
export function campaign(s, { army, commander }, now, seed) {
  advance(s, now);
  need(s.stage < STAGES, 'Bütün seferleri tamamladın.');
  const st = stageInfo(s.stage);
  need(st.age <= s.age, `Bu sefer için ${AGES[st.age]} gerekiyor.`);
  const { army: a, cmd } = checkArmy(s, army, commander);
  const ab = abilityOf(cmd);
  const res = fight({ stacks: stacksOf(s, a, cmd), ability: ab }, { stacks: st.stacks, ability: null }, seed);
  for (const x of res.d) x.lost = x.start - x.end;
  applyLosses(s, res.a, (res.win ? 0.4 : 0.2) + (ab === 'sifa' ? 0.25 : 0));
  giveXp(cmd, (res.win ? 30 : 10) * (1 + st.age * 0.5));
  let loot = {};
  if (res.win) {
    const k = (ab === 'yagma' ? 1.5 : 1) + empBonus(s, 'yagma');
    loot = gain(s, Object.fromEntries(Object.entries(st.reward).map(([r, v]) => [r, v * k])));
    s.stage++;
    if (st.boss) s.elmas += KALE_ELMASI;
  }
  return { ...res, loot, elmas: res.win && st.boss ? KALE_ELMASI : 0, commander: cmd?.id ?? null, defCommander: null, imp: [s.imp, campaignFoe(st.stage, s.imp)], sur: null };
}

export function attackBlock(me, foe, now) {
  if (foe.shield > now) return 'Bu şehir koruma altında.';
  if (Math.abs(foe.age - me.age) > 1) return 'Yalnızca en fazla bir çağ farkı olan şehirlere saldırabilirsin.';
  return null;
}
export function attack(me, foe, { army, commander }, now, seed) {
  advance(me, now); advance(foe, now);
  const block = attackBlock(me, foe, now);
  need(!block, block);
  const { army: a, cmd } = checkArmy(me, army, commander);
  const dcmd = foe.commanders.find(c => c.id === foe.defCommander) ?? null;
  const ab = abilityOf(cmd), dab = abilityOf(dcmd);
  const res = fight({ stacks: stacksOf(me, a, cmd), ability: ab },
    { stacks: [...stacksOf(foe, foe.units, dcmd).map(x => ({ ...x, hp: x.hp * (1 + surBonus(foe)) })), ...towers(foe)], ability: dab }, seed);
  applyLosses(me, res.a, (res.win ? 0.3 : 0.15) + (ab === 'sifa' ? 0.25 : 0));
  applyLosses(foe, res.d, 0.5 + (dab === 'sifa' ? 0.25 : 0));
  giveXp(cmd, (res.win ? 40 : 15) * (1 + foe.age * 0.5));
  giveXp(dcmd, (res.win ? 15 : 40) * (1 + me.age * 0.5));
  me.shield = Math.min(me.shield, now);
  let loot = {};
  if (res.win) {
    let carry = 0;
    for (const x of res.a) carry += (x.start - x.lost) * CLASSES[x.cls].pop * 4 * (2.1 / KUCUL_CAG) ** x.age;
    carry *= (ab === 'yagma' ? 1.5 : 1) + empBonus(me, 'yagma');
    const want = {}, pool = ['gida', 'malzeme', 'altin'];
    const avail = pool.map(r => foe.res[r] * 0.25), sum = avail.reduce((x, y) => x + y, 0);
    pool.forEach((r, i) => { want[r] = avail[i] * Math.min(1, carry / (sum || 1)); });
    loot = gain(me, want);
    for (const r in loot) foe.res[r] -= loot[r];
    me.wins++;
    foe.shield = Math.max(foe.shield, now + DEFEAT_SHIELD);
  } else foe.wins++;
  return { ...res, loot, commander: cmd?.id ?? null, defCommander: dcmd?.id ?? null, imp: [me.imp, foe.imp], sur: surBonus(foe) > 0.02 ? foe.age : null };
}
export { unitName };
