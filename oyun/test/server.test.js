import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import { createApp } from '../server/app.js';

let app, base;
before(async () => { app = createApp({}); await new Promise(r => app.server.listen(0, r)); base = `http://127.0.0.1:${app.server.address().port}`; });
after(() => { app.server.closeAllConnections(); app.server.close(); });

function client() {
  let cookie = '';
  return async (path, body) => {
    const res = await fetch(base + path, { method: body ? 'POST' : 'GET', headers: { cookie, 'content-type': 'application/json' }, body: body && JSON.stringify(body) });
    const set = res.headers.get('set-cookie'); if (set) cookie = set.split(';')[0];
    return { status: res.status, body: await res.json().catch(() => null) };
  };
}
const edit = (id, fn) => {
  const s = JSON.parse(app.db.prepare('SELECT state FROM users WHERE id=?').get(id).state);
  fn(s); app.db.prepare('UPDATE users SET state=? WHERE id=?').run(JSON.stringify(s), id);
};

test('kayıt, giriş ve oturum', async () => {
  const c = client();
  assert.equal((await c('/api/durum')).status, 401);
  assert.equal((await c('/api/kayit', { name: 'a b', password: '12345678' })).status, 400);
  assert.equal((await c('/api/kayit', { name: 'Işık', password: 'kısa' })).status, 400);
  assert.equal((await c('/api/kayit', { name: 'Işık', password: 'parola123' })).status, 200);
  assert.equal((await client()('/api/kayit', { name: 'IŞIK', password: 'parola123' })).status, 409);
  assert.equal((await c('/api/durum')).body.me.name, 'Işık');
  await c('/api/cikis', {});
  assert.equal((await c('/api/durum')).status, 401);
  assert.equal((await c('/api/giris', { name: 'ışık', password: 'yanlış123' })).status, 401);
  assert.equal((await c('/api/giris', { name: 'ışık', password: 'parola123' })).status, 200);
});

test('eylem kalıcıdır, hatalı eylem durumu değiştirmez', async () => {
  const c = client();
  await c('/api/kayit', { name: 'kurucu', password: 'parola123' });
  assert.equal((await c('/api/eylem', { type: 'build', data: { type: 'ev', x: 56, y: 58 } })).status, 200);
  const bad = await c('/api/eylem', { type: 'build', data: { type: 'ev', x: 56, y: 58 } });
  assert.equal(bad.status, 400); assert.ok(bad.body.error);
  assert.equal((await c('/api/durum')).body.state.buildings.length, 4);
  for (const b of [{ type: 'upgrade' }, { type: 'upgrade', data: null }, { type: null }, { type: 'assignManager', data: { id: {}, building: [] } }])
    assert.equal((await c('/api/eylem', b)).status, 400, JSON.stringify(b));
});

test('iki oyuncu: saldırı iki tarafa da işlenir ve savunan canlı haber alır', async () => {
  const a = client(), d = client();
  const A = (await a('/api/kayit', { name: 'saldiran', password: 'parola123' })).body.me;
  const r = await fetch(base + '/api/kayit', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name: 'savunan', password: 'parola123' }) });
  const D = (await r.json()).me, cookie = r.headers.get('set-cookie').split(';')[0];
  await d('/api/giris', { name: 'savunan', password: 'parola123' });
  edit(A.id, s => { s.units['piyade:0'] = 40; });
  assert.match((await a('/api/saldiri', { target: D.id, army: { 'piyade:0': 40 } })).body.error, /koruma/);
  edit(D.id, s => { s.shield = 0; });
  const stream = await fetch(base + '/api/olaylar', { headers: { cookie } });
  const reader = stream.body.getReader(); await reader.read();
  const hit = await a('/api/saldiri', { target: D.id, army: { 'piyade:0': 40 } });
  assert.equal(hit.body.battle.win, true);
  assert.match(new TextDecoder().decode((await reader.read()).value), /event: saldiri/);
  await reader.cancel();
  assert.equal((await d('/api/durum')).body.unseen, 1);
  const rep = (await d('/api/raporlar')).body.reports;
  assert.equal(rep[0].kind, 'savunma'); assert.equal(rep[0].attacker, 'saldiran');
  assert.equal((await d('/api/durum')).body.unseen, 0);
  assert.equal((await a('/api/saldiri', { target: A.id, army: {} })).status, 400);
  assert.ok(!JSON.stringify((await a('/api/dunya')).body).includes('units'), 'başkasının ordusu görünmez');
});

test('dosya sunumu dışarı sızdırmaz', async () => {
  for (const p of ['/../package.json', '/%2e%2e/server/app.js', '/shared/..%2fserver/app.js', '/shared/../veri/oyun.db', '/server/app.js'])
    assert.equal((await fetch(base + p)).status, 404, p);
  assert.equal((await fetch(base + '/shared/data.js')).status, 200);
});
