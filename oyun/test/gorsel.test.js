import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { AGES, BUILDINGS, CLASSES, COMMANDERS, MANAGERS } from '../shared/data.js';
import { EMP_IDS } from '../shared/imparatorluk.js';
import { GORSEL } from '../public/js/gorsel.js';

const var_ = ad => assert.ok(existsSync(new URL(`../public/img/${ad}`, import.meta.url)), `${ad} yok`);
const olcu = (m, k) => { const v = m[k]; assert.ok(v && v[0] > 4 && v[1] > 4, `${k} ölçüsü yok`); };

test('her çağın bina, birlik ve arazi görseli var', () => {
  AGES.forEach((_, a) => {
    for (const i of EMP_IDS) {
      for (const t of Object.keys(BUILDINGS)) { const k = a ? `${i}-${t}${a}` : t + a; var_(`bina/${k}.webp`); olcu(GORSEL.bina, k); }
      for (const c of Object.keys(CLASSES)) { if (c === 'kule') continue; const k = `${i}-${c}${a}`; var_(`birlik/${k}.webp`); var_(`birlik/${k}-on.webp`); olcu(GORSEL.birlik, k); assert.ok(GORSEL.birlik[k][4] >= 3, `${k} kare sayısı`); }
    }
    for (const p of ['sd', 'sx', 'sy', 'cd', 'cx', 'cy', 'kx', 'ky', 'kopx', 'kopy']) { var_(`sur/${p}${a}.webp`); olcu(GORSEL.sur, p + a); }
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
  AGES.forEach((_, a) => { for (const n of [1, 2, 3]) for (const t of ['temel', 'iskele']) { const k = t + a + n; var_(`doga/${k}.webp`); olcu(GORSEL.doga, k); } });
  for (const k of ['gida', 'malzeme', 'altin', 'bilgi', 'nufus', 'doku/bulut0', 'doku/bulut1', 'doku/bulut2']) var_(`${k}.webp`);
  var_('ikon192.png'); var_('ikon512.png');
});
test('her komutan ve yöneticinin portresi var', () => { for (const p of [...COMMANDERS, ...MANAGERS]) var_(`portre/${p.id}.webp`); });
test('her imparatorluğun hükümdar ve komutan portreleri var', () => { for (const i of EMP_IDS) for (const k of ['hukumdar', 'inanna', 'leon', 'alaca', 'ferro', 'nevra', 'atlas']) var_(`portre/${i}-${k}.webp`); });
test('çalınan her sesin dosyası var', () => {
  const ad = new Set(EMP_IDS.map(i => `muzik_${i}`)); for (const f of ['main', 'battle', 'ses', 'city']) for (const m of readFileSync(new URL(`../public/js/${f}.js`, import.meta.url), 'utf8').matchAll(/(?:cal|sesAt)\((?:sec\(\[)?'(\w+)'/g)) ad.add(m[1]);
  for (const o of ['doga', 'kent', 'uzay', 'savas']) ad.add(`ortam_${o}`); for (const m of /EYLEM_SES = \{([^}]*)/.exec(readFileSync(new URL('../public/js/main.js', import.meta.url), 'utf8'))[1].matchAll(/: '(\w+)'/g)) ad.add(m[1]); assert.ok(ad.size > 30); for (const a of ad) assert.ok(existsSync(new URL(`../public/ses/${a}.mp3`, import.meta.url)), `${a}.mp3 yok`);
});
