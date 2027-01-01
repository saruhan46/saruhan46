// Düzenli oynayan bir oyuncuyu taklit eder: hiçbir çağda tıkanmamalı ve oyun ne çok kısa ne çok uzun sürmeli.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as R from '../shared/rules.js';
import { BUILDINGS, TECH_SLOTS, AGES } from '../shared/data.js';

function play(stepMin, awakeHours) {
  const s = R.newState(0), reached = [0], sefer = [0, 0];
  let t = 0;
  const go = (type, data) => { try { R.act(s, { type, data }, t); return true; } catch (e) { if (!(e instanceof R.RuleError)) throw e; return false; } };
  while (s.age < R.MAX_AGE && t < 200 * 24 * R.HOUR) {
    t += stepMin * 60e3;
    if ((t / R.HOUR) % 24 >= awakeHours) continue;
    R.advance(s, t);
    if (go('ageUp')) reached.push(t / R.HOUR);
    if (!s.research) for (const slot in TECH_SLOTS) if (go('research', { slot, age: s.age })) break;
    const a = R.ageUp(s);
    // Çağ şartları tamamsa kaynağı çağ için biriktir.
    if (a?.ready) continue;
    // Sefer şartı: ordu yeterince güçlenince saldır.
    if (!a?.sart.find(x => x.tur === 'sefer').ok && Object.keys(s.units).length) {
      const st = R.stageInfo(s.stage), guc = R.stackPower(R.stacksOf(s, s.units)), foe = R.stackPower(st.stacks);
      if (st.age <= s.age && guc > foe * 1.1) { const w = R.campaign(s, { army: { ...s.units }, commander: null }, t, t); sefer[+w.win]++; }
    }
    if (!s.train.length && !a?.sart.find(x => x.tur === 'sefer').ok) for (const cls of ['agir', 'hizli', 'menzilli', 'piyade']) for (const n of [5, 2, 1]) if (go('train', { cls, age: s.age, n })) break;
    for (const type of ['ev', 'malzeme', 'gida', 'arastirma', 'kisla', 'altin', 'depo', 'komuta']) if (s.buildings.filter(b => b.type === type).length < (type === 'kisla' ? 1 : R.limit(type, s.age))) {
      const y = R.freeSpot(s, type); if (y) go('build', { type, x: y[0], y: y[1] });
    }
    for (const b of [...s.buildings].sort((p, q) => p.level - q.level || (q.type === 'merkez') - (p.type === 'merkez') || (q.type === 'ev') - (p.type === 'ev'))) go('upgrade', { id: b.id });
  }
  return { s, reached, sefer };
}

test('çağlar tıkanmadan geçilir', t => {
  const { s, reached, sefer } = play(20, 16);
  t.diagnostic(`sefer: ${sefer[1]} zafer, ${sefer[0]} yenilgi`);
  t.diagnostic('çağ başına saat: ' + reached.map((h, i) => `${AGES[i]} ${h.toFixed(1)}`).join(', '));
  assert.equal(s.age, R.MAX_AGE);
  assert.ok(reached[1] < 5, 'ilk çağ ilk oturumda geçilmeli');
  const days = reached.at(-1) / 24;
  assert.ok(days > 7 && days < 45, `toplam ${days.toFixed(1)} gün`);
});

test('her maliyet, o çağda kurulabilen depoya sığar', () => {
  for (let age = 0; age <= R.MAX_AGE; age++) {
    const L = R.maxLevel(age), s = R.newState(0);
    s.age = age;
    s.buildings = [{ id: 1, type: 'merkez', level: L }, ...Array.from({ length: R.limit('depo', age) }, (_, i) => ({ id: 9 + i, type: 'depo', level: L }))];
    const cap = R.capacity(s);
    s.toprak.length = R.landLimit(s) - 1;
    const costs = [R.landCost(s), R.ageUp(s)?.cost ?? {}, ...Object.keys(BUILDINGS).map(b => R.upgradeCost(b, L - 1)), ...Object.keys(TECH_SLOTS).map(k => R.techCost(k, age)), R.hireCost(age)];
    for (const c of costs) for (const v of Object.values(c)) assert.ok(v <= cap, `${AGES[age]}: ${v} > ${cap}`);
  }
});
