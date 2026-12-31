import test from 'node:test';
import assert from 'node:assert/strict';
import { BOLGELER, DUNYA, arazi, bolgeYeri } from '../shared/harita.js';
import * as R from '../shared/rules.js';
import { AGES, BUILDINGS, TECH_SLOTS, CLASSES, COMMANDERS, MANAGERS, unitName, unitWeapon, techName } from '../shared/data.js';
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

test('araştırma sırası ve çağ atlama şartları', () => {
  const s = start();
  act(s, 'build', { type: 'arastirma', x: 56, y: 58 }); R.advance(s, T0 + HOURS(1)); rich(s);
  assert.throws(() => act(s, 'research', { slot: 'bilim', age: 0 }), /önceki/);
  for (const slot of ['tarim', 'uretim', 'ticaret', 'bilim']) { act(s, 'research', { slot, age: 0 }); R.advance(s, s.t + HOURS(1)); rich(s); }
  assert.throws(() => act(s, 'ageUp'), /Merkezi/);
  for (let i = 0; i < 2; i++) { act(s, 'upgrade', { id: 1 }); R.advance(s, s.t + HOURS(1)); rich(s); }
  assert.throws(() => act(s, 'upgrade', { id: 1 }), /çağ atla/);
  act(s, 'ageUp');
  assert.equal(s.age, 1);
  for (const b of s.buildings) assert.ok(R.fits(s, b.type, b.x, b.y, b.id));
});
const HOURS = h => h * R.HOUR;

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
  const s = start(); s.age = 4;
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
