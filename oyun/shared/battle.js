import { CLASSES } from './data.js';

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const mult = (from, to) =>
  CLASSES[from]?.beats === to ? 1.5 : CLASSES[to]?.beats === from ? 0.7 : 1;

/**
 * Taraf: { stacks: [{ key, cls, age, n, atk, hp }], ability }
 * Sonuç, her turun birlik sayılarını da taşır; istemci savaşı bununla canlandırır.
 */
export function fight(att, def, seed) {
  const rand = rng(seed);
  const mk = (side, enemyAbility) => side.stacks.filter(s => s.n > 0).map(s => ({
    ...s, start: s.n, pool: s.n * s.hp,
    atk: s.cls === 'kule' && enemyAbility === 'kusatma' ? s.atk / 2 : s.atk,
  }));
  const A = mk(att, def.ability), D = mk(def, att.ability);
  const total = S => S.reduce((t, s) => t + s.pool, 0);
  const a0 = total(A), d0 = total(D);
  const snap = () => ({ a: A.map(s => s.n), d: D.map(s => s.n) });
  const rounds = [snap()];

  const damage = (from, to, me, foe, r, left) => {
    const sum = total(to), out = to.map(() => 0);
    if (!sum) return out;
    let k = 0.42 + rand() * 0.16;
    if (me === 'baskin' && r === 0) k *= 1.6;
    if (me === 'ofke' && left < 0.5) k *= 1.35;
    if (foe === 'kalkan' && r < 2) k *= 0.6;
    for (const s of from) to.forEach((t, j) => {
      out[j] += s.n * s.atk * k * (t.pool / sum) * mult(s.cls, t.cls);
    });
    return out;
  };
  const apply = (S, dmg) => S.forEach((s, i) => {
    s.pool = Math.max(0, s.pool - dmg[i]);
    s.n = Math.ceil(s.pool / s.hp - 1e-9);
  });

  for (let r = 0; r < 30 && total(A) > 0 && total(D) > 0; r++) {
    const toD = damage(A, D, att.ability, def.ability, r, total(A) / a0);
    const toA = damage(D, A, def.ability, att.ability, r, total(D) / d0);
    apply(D, toD); apply(A, toA);
    rounds.push(snap());
  }
  const info = S => S.map(({ key, cls, age, start, n }) => ({ key, cls, age, start, end: n }));
  return { win: total(A) > 0 && total(D) === 0, rounds, a: info(A), d: info(D) };
}
