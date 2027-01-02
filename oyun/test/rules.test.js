import test from 'node:test';
import assert from 'node:assert/strict';
import { BOLGELER, DUNYA, arazi, bolgeYeri } from '../shared/harita.js';
import * as R from '../shared/rules.js';
import { AGES, BUILDINGS, TECH_SLOTS, CLASSES, COMMANDERS, MANAGERS, unitName, unitWeapon, techName } from '../shared/data.js';
import { EMPIRES } from '../shared/imparatorluk.js';
import { fight } from '../shared/battle.js';

const T0 = 1e12;
const rich = s => { for (const r in s.res) s.res[r] = 1e12; return s; };
const start = () => rich(R.newState(T0));
const act = (s, type, data, t = s.t) => R.act(s, { type, data }, t);

test('her çağın içeriği eksiksiz', () => {
  assert.equal(AGES.length, 10);
  for (const b of Object.values(BUILDINGS)) assert.equal(b.names.filter(Boolean).length, 10);
  for (let a = 0; a < 10; a++) {
    for (const c in CLASSES) assert.ok(unitName(c, a) && unitWeapon(c, a));
    for (const t in TECH_SLOTS) assert.ok(techName(t, a));
  }
  assert.equal(COMMANDERS.length, 10); assert.equal(MANAGERS.length, 10);
});

test('inşaat biter, çevrimdışı üretim bitişten sonra artar', () => {
  const s = R.newState(T0);
  act(s, 'build', { type: 'malzeme', x: 56, y: 58 });
  const before = s.res.malzeme, r0 = R.rates(s).malzeme, end = s.buildings.at(-1).up.end;
  R.advance(s, T0 + R.HOUR);
  assert.equal(s.buildings.at(-1).level, 1);
  const expect = before + (r0 * (end - T0) + R.rates(s).malzeme * (T0 + R.HOUR - end)) / R.HOUR;
  assert.ok(Math.abs(s.res.malzeme - expect) < 1e-6);
});

test('tek adımda ilerlemek ile parça parça ilerlemek aynı sonucu verir', () => {
  const mk = () => { const s = R.newState(T0); act(s, 'build', { type: 'kisla', x: 56, y: 58 }); R.advance(s, T0 + 60e3); act(s, 'train', { cls: 'piyade', age: 0, n: 5 }); return s; };
  const a = mk(), b = mk();
  R.advance(a, T0 + 600e3);
  for (let t = 60e3; t <= 600e3; t += 7e3) R.advance(b, T0 + t);
  R.advance(b, T0 + 600e3);
  assert.equal(a.units['piyade:0'], 5);
  assert.deepEqual(a.units, b.units);
  assert.ok(Math.abs(a.res.gida - b.res.gida) < 1e-6);
});

test('geçersiz istekler reddedilir ve kaynak düşmez', () => {
  const s = start(), res = { ...s.res };
  const bad = [
    ['build', { type: 'ev', x: 62, y: 62 }], ['build', { type: 'ev', x: 20, y: 20 }], ['build', { type: 'ev', x: 56.5, y: 58 }],
    ['build', { type: '__proto__', x: 56, y: 58 }], ['build', { type: 'merkez', x: 56, y: 58 }],
    ['train', { cls: 'piyade', age: 0, n: 1 }], ['research', { slot: 'tarim', age: 0 }], ['research', { slot: 'tarim', age: 1 }],
    ['disband', { unit: 'constructor', n: 1 }], ['demolish', { id: 1 }], ['ageUp', {}], ['toString', {}], ['upgrade', { id: 'x' }],
  ];
  for (const [t, d] of bad) assert.throws(() => act(s, t, d), R.RuleError, t + JSON.stringify(d));
  act(s, 'build', { type: 'kisla', x: 56, y: 58 }); R.advance(s, T0 + 60e3);
  for (const n of [-5, 0, 1.5, NaN, '3', 101]) assert.throws(() => act(s, 'train', { cls: 'piyade', age: 0, n }), R.RuleError);
  assert.equal(s.buildings.length, 4);
  assert.equal(R.newState(T0).res.gida < res.gida, true);
});

test('yoksul oyuncu inşa edemez', () => {
  const s = R.newState(T0); s.res.malzeme = 0;
  assert.throws(() => act(s, 'build', { type: 'ev', x: 56, y: 58 }), /kaynağın/);
});

const HOURS = n => n * R.HOUR;
const bitir = s => { R.advance(s, s.t + HOURS(1)); rich(s); };
test('araştırma sırası ve çağ atlamanın on şartı', () => {
  const s = start();
  act(s, 'build', { type: 'arastirma', x: 56, y: 58 }); bitir(s);
  act(s, 'build', { type: 'malzeme', x: 56, y: 62 }); bitir(s);
  assert.throws(() => act(s, 'research', { slot: 'bilim', age: 0 }), /önceki/);
  for (const slot of ['tarim', 'uretim', 'ticaret', 'bilim', 'silah', 'zirh']) { assert.throws(() => act(s, 'ageUp'), /altı teknolojisini/); act(s, 'research', { slot, age: 0 }); bitir(s); }
  assert.equal(R.ageUp(s).sart.length, 10);
  assert.throws(() => act(s, 'ageUp'), /6\/10/);
  const yuk = tur => { act(s, 'upgrade', { id: s.buildings.find(b => b.type === tur).id }); bitir(s); };
  yuk('merkez'); yuk('ev'); yuk('malzeme'); yuk('merkez');
  assert.throws(() => yuk('merkez'), /çağ atla/);
  act(s, 'build', { type: 'kisla', x: 60, y: 65 }); bitir(s); yuk('kisla'); yuk('arastirma');
  s.stage = 2; assert.throws(() => act(s, 'ageUp'), /9\/10/); s.stage = 3;
  act(s, 'ageUp');
  assert.equal(s.age, 1);
  for (const b of s.buildings) assert.ok(R.fits(s, b.type, b.x, b.y, b.id));
});

test('binalar başka binaların seviyesine ve araştırmaya bağlıdır', () => {
  const s = start();
  assert.throws(() => act(s, 'upgrade', { id: 1 }), /Ocağı|Kesim Yeri/);          // merkez, malzeme binası ister
  assert.throws(() => act(s, 'build', { type: 'altin', x: 56, y: 58 }), /Taş Yontma/); // altın binası araştırma ister
  assert.throws(() => act(s, 'build', { type: 'komuta', x: 56, y: 58 }), /Avcı Kampı/); // komuta, kışla ister
  s.age = 1; for (const b of s.buildings) { b.level = 3; b.up = null; }
  assert.throws(() => act(s, 'upgrade', { id: 3 }), /Sulama/);
  s.techs.push('tarim1'); act(s, 'upgrade', { id: 3 });
  // Hiçbir şart kendine dönüp kilitlenmez: her çağda seviye seviye bütün binalar çıkarılabilir.
  const all = Object.keys(BUILDINGS), lv = Object.fromEntries(all.map(t => [t, 0])), q = R.newState(T0); q.age = 9;
  for (const t of Object.keys(TECH_SLOTS)) for (let a = 0; a < 10; a++) q.techs.push(t + a);
  for (let n = 0, moved = true; moved; n++) {
    moved = false; q.buildings = all.filter(t => lv[t]).map((type, id) => ({ id, type, level: lv[type] }));
    for (const t of all) if (lv[t] < 30 && R.gerekler(q, t, lv[t] + 1).every(g => g.ok)) { lv[t]++; moved = true; break; }
  }
  for (const t of all) assert.equal(lv[t], 30, t);
});

test('imparatorluk bir kez seçilir ve üstünlüğü altın çağda iki katına çıkar', () => {
  const s = start(), altin = R.rates(s).altin;
  assert.throws(() => act(s, 'empire', { id: 'toString' }), R.RuleError);
  act(s, 'empire', { id: 'osmanli' });
  assert.throws(() => act(s, 'empire', { id: 'rus' }), /zaten/);
  assert.ok(Math.abs(R.rates(s).altin / altin - 1.08) < 1e-9);
  s.age = 4; assert.ok(Math.abs(R.rates(s).altin / altin - 1.16) < 1e-9);
  for (const [id, e] of Object.entries(EMPIRES)) {
    assert.equal(e.donem.length, 10, id); assert.equal(e.komutan.length, 10, id);
    for (const [t, m] of Object.entries(e.bina)) { assert.ok(BUILDINGS[t], id + t); for (const a in m) assert.ok(a >= 1 && a <= 9); }
  }
  for (let i = 0; i < 50; i++) assert.notEqual(R.campaignFoe(i, 'rus'), 'rus');
});

test('çit ve sur: kurulur, silinir, bina yerini kapatır, savunmayı güçlendirir', () => {
  const s = start(), yer = [[56, 58], [57, 58], [58, 58]];
  act(s, 'wall', { tip: 'cit', yer }); assert.equal(Object.keys(s.surlar).length, 3);
  assert.throws(() => act(s, 'wall', { tip: 'sur', yer }), /Taş Yontma/);
  assert.throws(() => act(s, 'build', { type: 'ev', x: 56, y: 58 }), /sığmıyor/);
  for (const bad of [[[62, 62]], [[1, 1]], [[56.5, 58]], ['ab'], [], null, [['__proto__', 1]]]) assert.throws(() => act(s, 'wall', { tip: 'cit', yer: bad }), R.RuleError);
  s.techs.push('uretim0'); const g = R.surBonus(s), once = s.res.malzeme;
  act(s, 'wall', { tip: 'sur', yer: [...yer, yer[0]] }); assert.equal(once - s.res.malzeme, 3 * R.surCost('sur', 0).malzeme); assert.ok(R.surBonus(s) > g);
  act(s, 'wall', { tip: 'sil', yer }); assert.deepEqual(s.surlar, {});
  for (let i = 0; i < 500; i++) s.surlar[`${i},0`] = 'sur'; assert.equal(R.surBonus(s), 0.25);
  assert.throws(() => act(s, 'wall', { tip: 'cit', yer }), /en çok/);
});

test('eski kaydın kaynakları yeni ölçeğe iner', () => {
  const s = R.newState(T0); s.v = 2; delete s.imp; delete s.surlar; s.age = 4; s.res = { gida: 50000, malzeme: 50000, altin: 9000, bilgi: 800 };
  R.migrate(s); R.migrate(s);
  assert.equal(s.imp, null); assert.ok(s.res.gida > 400 && s.res.gida < 700, s.res.gida);
  R.advance(s, T0 + 1e6);
});

test('yönetici atandığı binanın üretimini artırır, tek binada tek yönetici olur', () => {
  const s = start();
  const before = R.rates(s).gida;
  act(s, 'hireManager', { id: 'umay' }); act(s, 'assignManager', { id: 'umay', building: 3 });
  assert.ok(R.rates(s).gida > before);
  s.age = 1; act(s, 'hireManager', { id: 'hattu' }); act(s, 'assignManager', { id: 'hattu', building: 3 });
  assert.deepEqual(s.managers.map(m => m.b), [null, 3]);
  assert.throws(() => act(s, 'assignManager', { id: 'hattu', building: 2 }), /atanamaz/);
});

test('savaşta üstünlük çemberi işler', () => {
  const st = (cls, n) => ({ stacks: [{ key: cls, cls, age: 0, n, ...R.baseStats(cls, 0) }], ability: null });
  for (const c in CLASSES) {
    const prey = CLASSES[c].beats, n = p => Math.round(120 / CLASSES[p].pop);
    let wins = 0;
    for (let i = 0; i < 50; i++) wins += fight(st(c, n(c)), st(prey, n(prey)), i).win;
    assert.ok(fight(st(c, n(c)), st(prey, n(prey)), 1).rounds.length > 4, 'denk savaş izlenecek kadar sürer');
    assert.ok(wins > 40, `${c} > ${prey}: ${wins}/50`);
  }
});

test('sefer: kazanınca ilerler, kaybedince asker azalır, sayılar tutarlı', () => {
  const s = R.newState(T0); s.units['piyade:0'] = 20;
  const r = R.campaign(s, { army: { 'piyade:0': 20 } }, T0, 1);
  assert.equal(r.win, true); assert.equal(s.stage, 1);
  assert.equal(s.units['piyade:0'], 20 - r.a[0].lost);
  assert.equal(r.d[0].lost, r.d[0].start);
  s.stage = 4; s.units = { 'piyade:0': 1 };
  assert.equal(R.campaign(s, { army: { 'piyade:0': 1 } }, T0, 1).win, false);
  assert.equal(s.stage, 4); assert.deepEqual(s.units, {});
  assert.throws(() => R.campaign(s, { army: {} }, T0, 1), R.RuleError);
  assert.throws(() => R.campaign(s, { army: { 'piyade:0': 5 } }, T0, 1), R.RuleError);
});

test('oyuncu saldırısı: koruma, yağma dengesi ve yenilgi koruması', () => {
  const a = R.newState(T0), d = R.newState(T0);
  a.units['piyade:0'] = 40;
  assert.throws(() => R.attack(a, d, { army: { 'piyade:0': 40 } }, T0, 3), /koruma/);
  d.shield = 0; a.res.gida = a.res.malzeme = a.res.altin = 0;
  const sum = () => a.res.gida + d.res.gida, before = sum();
  const r = R.attack(a, d, { army: { 'piyade:0': 40 } }, T0, 3);
  assert.equal(r.win, true); assert.ok(r.loot.gida > 0);
  assert.ok(Math.abs(sum() - before) < 1e-6);
  assert.ok(d.shield > T0); assert.ok(a.shield <= T0, 'saldıran korumasını kaybeder');
  assert.throws(() => R.attack(a, d, { army: { 'piyade:0': 1 } }, T0, 3), /koruma/);
  d.shield = 0; d.age = 2;
  assert.throws(() => R.attack(a, d, { army: { 'piyade:0': 1 } }, T0, 3), /çağ farkı/);
});

test('ileri çağda kurulan bina o çağın ilk seviyesinden başlar', () => {
  const s = start(); s.age = 4; for (const b of s.buildings) b.level = 12;
  act(s, 'build', { type: 'ev', x: 56, y: 58 }); R.advance(s, T0 + HOURS(24));
  assert.equal(s.buildings.at(-1).level, 13);
  assert.equal(R.buildingName(s.buildings.at(-1)), 'Kâgir Konak');
});

test('toprak yalnızca sınırdan, sırayla ve kaynak ödenerek açılır', () => {
  const s = start(), acik = R.openLand(s), b = acik.find(k => BOLGELER[k] === 'orman'), once = R.rates(s).malzeme, var_ = s.res.altin;
  assert.ok(acik.length > 6);
  for (const k of [0, 220, -1, 1.5, '205', undefined]) assert.throws(() => act(s, 'expand', { b: k }), /sınırındaki/);
  const [x, y] = bolgeYeri(b), ucret = R.landCost(s).altin; assert.equal(R.fits(s, 'ev', x + 2, y + 2), false);
  act(s, 'expand', { b }); assert.equal(s.res.altin, var_ - ucret); assert.ok(R.landCost(s).altin > ucret);
  assert.ok(Math.abs(R.rates(s).malzeme / once - 1.02) < 1e-9, 'orman malzemeyi artırır');
  assert.throws(() => act(s, 'expand', { b }), /sınırındaki/);
  while (s.toprak.length < R.landLimit(s)) { rich(s); act(s, 'expand', { b: R.openLand(s)[0] }); }
  rich(s); assert.throws(() => act(s, 'expand', { b: R.openLand(s)[0] }), /çağ atla/);
});
test('denize ve dağa bina kurulmaz, her çağda açılacak toprak kalır', () => {
  const s = start(); s.age = R.MAX_AGE;
  while (s.toprak.length < R.landLimit(s)) { const o = R.openLand(s); assert.ok(o.length, `${s.toprak.length}. bölgede toprak bitti`); s.toprak.push(o[s.toprak.length % o.length]); }
  for (let y = 0; y < DUNYA; y++) for (let x = 0; x < DUNYA; x++) if (R.fits(s, 'savunma', x, y)) assert.ok('oack'.includes(arazi(x, y)));
});
test('eski kare haritadaki şehir bina kaybetmeden taşınır', () => {
  for (let age = 0; age <= R.MAX_AGE; age++) {
    const s = R.newState(T0); delete s.toprak; s.age = age; s.buildings = []; const g = 12 + age; let id = 1;
    for (let y = 0; y + 3 <= g; y += 3) for (let x = 0; x + 3 <= g; x += 3) s.buildings.push({ id: id++, type: x === 3 && y === 3 ? 'merkez' : 'ev', x, y, level: 1, up: null });
    const n = s.buildings.length; R.migrate(s); assert.equal(s.buildings.length, n);
    for (const b of s.buildings) assert.ok(R.fits(s, b.type, b.x, b.y, b.id), `çağ ${age}, bina ${b.id}`);
  }
});
test('yıkıp yeniden kurmak hiçbir zaman yükseltmekten ucuz ya da hızlı değildir', () => {
  const top = c => Object.values(c).reduce((a, b) => a + b, 0);
  for (const t of Object.keys(BUILDINGS)) for (let age = 1; age < 10; age++) {
    const s = start(); s.age = age; const to = R.startLevel(s);
    // Önceki çağın herhangi bir seviyesinden yeni çağın ilk seviyesine yükseltmek
    for (let l = Math.max(1, to - 3); l < to; l++) {
      let c = 0, sure = 0; for (let k = l; k < to; k++) { c += top(R.upgradeCost(t, k)); sure += R.upgradeTime(s, t, k); }
      assert.ok(c < top(R.buildCost(t, to)) + top(R.demolishCost({ type: t, level: l })), `${t} çağ ${age}`);
      if (l === to - 1) assert.ok(sure <= R.buildTime(s, t, to), `${t} süre ${age}`);
    }
  }
  const s = start(); act(s, 'build', { type: 'ev', x: 56, y: 58 }); bitir(s); const b = s.buildings.at(-1), altin = s.res.altin, malzeme = s.res.malzeme;
  act(s, 'demolish', { id: b.id }); assert.ok(s.res.altin < altin); assert.equal(s.res.malzeme, malzeme);
  act(s, 'build', { type: 'ev', x: 56, y: 58 }); bitir(s); s.res.altin = 0; assert.throws(() => act(s, 'demolish', { id: s.buildings.at(-1).id }), /kaynağın/);
});
test('elmas: hızlandırır, ekip tutar, depo doldurur; yetmezse hiçbir şey değişmez', () => {
  const s = start(); s.elmas = 1000; act(s, 'build', { type: 'kisla', x: 56, y: 58 }); const b = s.buildings.at(-1); b.up.end = s.t + 4 * R.HOUR;
  assert.equal(R.bitirUcreti(4 * R.HOUR), 24);
  act(s, 'hizlandir', { tur: 'bina', id: b.id, yari: true }); assert.equal(s.elmas, 988); assert.equal(b.up.end, s.t + 2 * R.HOUR);
  act(s, 'hizlandir', { tur: 'bina', id: b.id }); assert.equal(s.elmas, 976); assert.equal(b.up, null); assert.equal(b.level, 1);
  assert.throws(() => act(s, 'hizlandir', { tur: 'bina', id: b.id }), /iş yok/); assert.throws(() => act(s, 'hizlandir', { tur: 'yok' }), /iş yok/);
  act(s, 'train', { cls: 'piyade', age: 0, n: 5 }); act(s, 'hizlandir', { tur: 'egitim' }); assert.equal(s.units['piyade:0'], 5); assert.equal(s.train.length, 0);
  const n = R.crews(s); act(s, 'ekipAl'); assert.equal(R.crews(s), n + 1);
  s.res.altin = 0; act(s, 'depoDoldur', { res: 'altin' }); assert.equal(s.res.altin, R.capacity(s)); assert.throws(() => act(s, 'depoDoldur', { res: 'altin' }), /dolu/); assert.throws(() => act(s, 'depoDoldur', { res: '__proto__' }), R.RuleError);
  s.elmas = 0; assert.throws(() => act(s, 'ekipAl'), /elmas/); s.res.gida = 0; assert.throws(() => act(s, 'depoDoldur', { res: 'gida' }), /elmas/); assert.equal(s.res.gida, 0);
  s.elmas = 1e5; while (R.ekipUcreti(s)) act(s, 'ekipAl'); assert.throws(() => act(s, 'ekipAl'), /En çok/);
  for (const ms of [1, 5e5, 7e5, 3.6e6, 4e7]) assert.ok(R.yariUcreti(ms) + R.bitirUcreti(ms / 2) >= R.bitirUcreti(ms), 'yarılamak kestirme değildir');
});
test('elmas hediyesi seyrek ve sınırlıdır, oyunda kendiliğinden artmaz', () => {
  const s = R.newState(T0); assert.throws(() => act(s, 'hediye'), /zamanı/);
  R.advance(s, T0 + 10 * 24 * R.HOUR); assert.equal(s.elmas, R.ELMAS_BASLANGIC);
  act(s, 'hediye'); assert.equal(s.elmas, R.ELMAS_BASLANGIC + R.HEDIYE); assert.throws(() => act(s, 'hediye'), /zamanı/);
});
test('köprü yalnızca akarsuya kurulur, iki kıyıyı birleştirince altın kazandırır', () => {
  const s = start(); s.age = 9; let hat = null;
  for (let b = 0; b < BOLGELER.length; b++) if (BOLGELER[b]) s.toprak.push(b);
  for (let y = 2; y < DUNYA - 2 && !hat; y++) for (let x = 2; x < DUNYA - 9 && !hat; x++) if (arazi(x, y) === 'n' && 'oack'.includes(arazi(x - 1, y))) { let n = 0; while (arazi(x + n, y) === 'n') n++; if (n < 6 && 'oack'.includes(arazi(x + n, y)) && Array.from({ length: n }, (_, i) => R.surKonur(s, x + i, y, 'kopru')).every(Boolean)) hat = Array.from({ length: n }, (_, i) => [x + i, y]); }
  assert.ok(hat, 'köprülük yer'); assert.throws(() => act(s, 'wall', { tip: 'kopru', yer: [[56, 58]] }), /akarsuya/); assert.throws(() => act(s, 'wall', { tip: 'cit', yer: hat }), /kurulamaz/);
  const once = R.rates(s).altin, sur = R.surBonus(s); act(s, 'wall', { tip: 'kopru', yer: hat }); assert.ok(R.gecitler(s) >= 1); assert.ok(R.rates(s).altin > once); assert.equal(R.surBonus(s), sur); assert.equal(R.surSay(s, 'sur'), 0);
  act(s, 'wall', { tip: 'sil', yer: hat }); assert.equal(R.gecitler(s), 0);
});
test('sosyal alan halkı mutlu eder, üretim artışı sınırlıdır', () => {
  const s = start(), once = R.rates(s).gida; s.buildings.push({ id: 90, type: 'sosyal', x: 50, y: 50, level: 1, up: null }); assert.ok(R.rates(s).gida > once);
  for (let i = 0; i < 30; i++) s.buildings.push({ id: 100 + i, type: 'sosyal', x: 0, y: 0, level: 30, up: null }); assert.equal(R.mutluluk(s), 0.2);
  for (const [id, e] of Object.entries(EMPIRES)) { for (let a = 1; a < 10; a++) assert.ok(e.bina.sosyal[a], id + a); assert.equal(e.kilik.length, 10); for (const c of ['piyade', 'menzilli', 'hizli', 'agir']) for (let a = 0; a < 10; a++) assert.ok(e.birlik[c][a], id + c + a); }
});
test('geliştirici denemesinde bekleme ve kaynak sınırı yoktur, kapanınca normal kurallar döner', () => {
  const s = R.newState(T0); s.test = true; for (const r in s.res) s.res[r] = 0; s.elmas = 0;
  for (const [type, x, y] of [['kisla', 56, 58], ['ev', 60, 66], ['malzeme', 56, 62], ['arastirma', 66, 62]]) act(s, 'build', { type, x, y }); // ekip sınırı aşılır
  assert.ok(R.busyCrews(s) > R.crews(s)); R.advance(s, s.t + 2000); assert.equal(R.busyCrews(s), 0);
  act(s, 'research', { slot: 'tarim', age: 0 }); assert.ok(R.hasTech(s, 'tarim', 0)); act(s, 'train', { cls: 'piyade', age: 0, n: 100 }); assert.equal(s.units['piyade:0'], 100); act(s, 'ekipAl'); assert.equal(s.elmas, 0);
  while (s.age < R.MAX_AGE) act(s, 'testCag'); assert.throws(() => act(s, 'testCag'), /Son çağ/);
  delete s.test; for (const r in s.res) s.res[r] = 0; assert.throws(() => act(s, 'upgrade', { id: 2 }), R.RuleError); assert.throws(() => act(s, 'testCag'), /deneme/); assert.throws(() => act(s, 'expand', { b: R.openLand(s)[0] }), /kaynağın/);
});
test('eski kayıtta kışla ve araştırma büyüyünce bina kaybolmaz', () => {
  for (let age = 0; age < 10; age++) {
    const s = R.newState(T0); s.v = 3; s.age = age; delete s.elmas; let id = 50;
    const dolu = (x, y, n) => s.buildings.some(b => { const m = b.eski ?? BUILDINGS[b.type].size; return x < b.x + m && b.x < x + n && y < b.y + m && b.y < y + n; });
    for (let y = 52; y < 76; y += 2) for (let x = 52; x < 76; x += 2) if (!dolu(x, y, 2) && [0, 1].every(i => [0, 1].every(j => 'oack'.includes(arazi(x + i, y + j))))) s.buildings.push({ id, type: id % 9 ? 'ev' : id % 2 ? 'kisla' : 'arastirma', eski: 2, x, y, level: 1, up: null }), id++;
    const ok = s.buildings.filter(b => { const t = b.type; b.type = 'ev'; const r = t === 'merkez' || R.fits(s, 'ev', b.x, b.y, b.id); b.type = t; return r; }); s.buildings = ok; for (const b of ok) delete b.eski;
    const n = ok.length; R.migrate(s); assert.equal(s.buildings.length, n); assert.equal(s.elmas, R.ELMAS_BASLANGIC);
    for (const b of s.buildings) assert.ok(R.fits(s, b.type, b.x, b.y, b.id), `çağ ${age} ${b.type}`);
  }
});
