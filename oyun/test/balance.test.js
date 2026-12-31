// Düzenli oynayan bir oyuncuyu taklit eder: hiçbir çağda tıkanmamalı ve oyun ne çok kısa ne çok uzun sürmeli.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as R from '../shared/rules.js';
import { BUILDINGS, TECH_SLOTS, AGES } from '../shared/data.js';

function play(stepMin, awakeHours) {
  const s = R.newState(0), reached = [0];
  let t = 0;
  const go = (type, data) => { try { R.act(s, { type, data }, t); return true; } catch (e) { if (!(e instanceof R.RuleError)) throw e; return false; } };
  while (s.age < R.MAX_AGE && t < 200 * 24 * R.HOUR) {
    t += stepMin * 60e3;
    if ((t / R.HOUR) % 24 >= awakeHours) continue;
    R.advance(s, t);
    if (go('ageUp')) reached.push(t / R.HOUR);
    if (!s.research) for (const slot in TECH_SLOTS) if (go('research', { slot, age: s.age })) break;
    // Çağ şartları tamamsa kaynağı çağ için biriktir.
    if (R.ageUp(s)?.ready) continue;
    const order = ['arastirma', 'ev', 'malzeme', 'gida', 'altin', 'depo'];
    for (const type of order) if (s.buildings.filter(b => b.type === type).length < R.limit(type, s.age)) {
      outer: for (let y = 0; y < R.gridSize(s); y++) for (let x = 0; x < R.gridSize(s); x++)
        if (R.fits(s, type, x, y)) { go('build', { type, x, y }); break outer; }
    }
    for (const b of [...s.buildings].sort((p, q) => p.level - q.level || (q.type === 'merkez') - (p.type === 'merkez'))) go('upgrade', { id: b.id });
  }
  return { s, reached };
}

test('çağlar tıkanmadan geçilir', t => {
  const { s, reached } = play(20, 16);
  t.diagnostic('çağ başına saat: ' + reached.map((h, i) => `${AGES[i]} ${h.toFixed(1)}`).join(', '));
  assert.equal(s.age, R.MAX_AGE);
  assert.ok(reached[1] < 4, 'ilk çağ ilk oturumda geçilmeli');
  const days = reached.at(-1) / 24;
  assert.ok(days > 7 && days < 45, `toplam ${days.toFixed(1)} gün`);
});

test('her maliyet, o çağda kurulabilen depoya sığar', () => {
  for (let age = 0; age <= R.MAX_AGE; age++) {
    const L = R.maxLevel(age), s = R.newState(0);
    s.age = age;
    s.buildings = [{ id: 1, type: 'merkez', level: L }, ...Array.from({ length: R.limit('depo', age) }, (_, i) => ({ id: 9 + i, type: 'depo', level: L }))];
    const cap = R.capacity(s);
    const costs = [R.ageUp(s)?.cost ?? {}, ...Object.keys(BUILDINGS).map(b => R.upgradeCost(b, L - 1)), ...Object.keys(TECH_SLOTS).map(k => R.techCost(k, age)), R.hireCost(age)];
    for (const c of costs) for (const v of Object.values(c)) assert.ok(v <= cap, `${AGES[age]}: ${v} > ${cap}`);
  }
});
