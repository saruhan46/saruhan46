import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { AGES, BUILDINGS, CLASSES, COMMANDERS, MANAGERS } from '../shared/data.js';
import { GORSEL } from '../public/js/gorsel.js';

const var_ = ad => assert.ok(existsSync(new URL(`../public/img/${ad}`, import.meta.url)), `${ad} yok`);
const olcu = (m, k) => { const v = m[k]; assert.ok(v && v[0] > 4 && v[1] > 4, `${k} ölçüsü yok`); };

test('her çağın bina, birlik ve arazi görseli var', () => {
  AGES.forEach((_, a) => {
    for (const t of Object.keys(BUILDINGS)) { var_(`bina/${t}${a}.webp`); olcu(GORSEL.bina, t + a); }
    for (const c of Object.keys(CLASSES)) { if (c === 'kule') continue; var_(`birlik/${c}${a}.webp`); var_(`birlik/${c}${a}-on.webp`); olcu(GORSEL.birlik, c + a); }
    for (const d of ['agac0', 'agac1', 'agac2', 'kaya0', 'kaya1']) { const k = d.slice(0, 4) + a + d[4]; var_(`doga/${k}.webp`); olcu(GORSEL.doga, k); }
    var_(`doga/koylu${a}.webp`); olcu(GORSEL.doga, `koylu${a}`); var_(`doga/savas${a}.webp`);
    var_(`doku/yol${a}.webp`);
  });
});
test('dünya haritasının bütün parçaları var', () => {
  for (let g = 0; g < 3; g++) for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) var_(`dunya/${g}-${i}-${j}.webp`);
  for (const k of ['dunya/su', 'doku/su2', 'doku/zemin2']) var_(`${k}.webp`);
});
test('şantiye, simge ve bulut görselleri var', () => {
  for (const n of [1, 2, 3]) for (const k of ['temel0', 'temel1', 'temel2', 'iskele1', 'iskele2']) { var_(`doga/${k}${n}.webp`); olcu(GORSEL.doga, k + n); }
  for (const k of ['gida', 'malzeme', 'altin', 'bilgi', 'nufus', 'doku/bulut0', 'doku/bulut1', 'doku/bulut2']) var_(`${k}.webp`);
  var_('ikon192.png'); var_('ikon512.png');
});
test('her komutan ve yöneticinin portresi var', () => { for (const p of [...COMMANDERS, ...MANAGERS]) var_(`portre/${p.id}.webp`); });
