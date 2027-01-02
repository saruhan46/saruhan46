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

test('Google ile kayıt: yalnızca başlatan tarayıcı tamamlar, ad bir kez seçilir', async () => {
  let nonce, aud = 'oyun-id', govde;
  const istek = async (url, o) => { govde = o.body; return { ok: true, json: async () => ({ id_token: 'x.' + Buffer.from(JSON.stringify({ iss: 'https://accounts.google.com', aud, exp: Date.now() / 1000 + 60, nonce, sub: 'g-1' })).toString('base64url') + '.x' }) }; };
  const a = createApp({ google: { id: 'oyun-id', sir: 's', adres: 'http://oyun.test', istek } }); await new Promise(r => a.server.listen(0, r)); const kok = `http://127.0.0.1:${a.server.address().port}`;
  const al = (p, c = '', body) => fetch(kok + p, { redirect: 'manual', method: body ? 'POST' : 'GET', headers: { cookie: c, 'content-type': 'application/json' }, body: body && JSON.stringify(body) }), cer = r => r.headers.get('set-cookie')?.split(';')[0];
  const basla = async uygulama => { const r = await al('/api/google/basla', '', { uygulama }), u = new URL((await r.json()).url); nonce = u.searchParams.get('nonce'); return { c: cer(r), st: u.searchParams.get('state') }; };
  try {
    assert.deepEqual(await (await al('/api/ayar')).json(), { google: true, odeme: false, deneme: false });
    let b = await basla(); assert.match((await al(`/api/google/donus?state=${b.st}&code=1`, 'gbag=baskasi')).headers.get('location'), /olmadi/);
    b = await basla(); aud = 'baska'; assert.match((await al(`/api/google/donus?state=${b.st}&code=1`, b.c)).headers.get('location'), /olmadi/); aud = 'oyun-id';
    b = await basla(); let r = await al(`/api/google/donus?state=${b.st}&code=1`, b.c); assert.equal(r.headers.get('location'), '/'); const ot = cer(r);
    assert.equal(govde.get('client_secret'), 's'); assert.ok(govde.get('code_verifier'));
    assert.match((await al(`/api/google/donus?state=${b.st}&code=1`, b.c)).headers.get('location'), /olmadi/, 'aynı durum ikinci kez kullanılamaz');
    let v = await (await al('/api/durum', ot)).json(); assert.equal(v.me.adsiz, true);
    assert.equal((await al('/api/giris', '', { name: v.me.name, password: 'yokyokyok' })).status, 401, 'parolasız hesaba parolayla girilmez');
    v = await (await al('/api/ad', ot, { name: 'Gökçe' })).json(); assert.equal(v.me.name, 'Gökçe'); assert.equal(v.me.adsiz, false);
    assert.equal((await al('/api/ad', ot, { name: 'Başka' })).status, 400);
    b = await basla(true); r = await al(`/api/google/donus?state=${b.st}&code=1`); const kod = new URL(r.headers.get('location')).searchParams.get('kod'); assert.ok(kod);
    r = await al(`/api/google/kod?kod=${kod}`, b.c); assert.equal((await (await al('/api/durum', cer(r))).json()).me.name, 'Gökçe');
    b = await basla(true); r = await al(`/api/google/donus?state=${b.st}&code=1`); assert.match((await al(`/api/google/kod?kod=${new URL(r.headers.get('location')).searchParams.get('kod')}`)).headers.get('location'), /olmadi/, 'kodu çalan giremez');
  } finally { a.server.closeAllConnections(); a.server.close(); }
  const c = client(); assert.equal((await c('/api/google/basla', {})).status, 503);
});

test('elmas yalnızca imzalı ödeme bildirimiyle ve bir kez verilir; eylemle üretilemez', async () => {
  const { createHmac } = await import('node:crypto');
  const a = createApp({ odeme: { sayfa: 'https://odeme.test/al', anahtar: 'gizli' } }); await new Promise(r => a.server.listen(0, r)); const kok = `http://127.0.0.1:${a.server.address().port}`; let c = '';
  const al = (p, body, ek = {}) => fetch(kok + p, { method: body ? 'POST' : 'GET', headers: { cookie: c, 'content-type': 'application/json', ...ek }, body: typeof body === 'string' ? body : body && JSON.stringify(body) });
  try {
    const r = await al('/api/kayit', { name: 'alıcı', password: 'parola123' }); c = r.headers.get('set-cookie').split(';')[0]; const { me, state } = await r.json();
    const url = new URL((await (await al('/api/satinal', { paket: 'e100' })).json()).url); assert.equal(url.searchParams.get('oyuncu'), String(me.id)); assert.equal((await al('/api/satinal', { paket: 'x' })).status, 400);
    const g = JSON.stringify({ islem: 'islem-1', oyuncu: me.id, paket: 'e100' }), imza = createHmac('sha256', 'gizli').update(g).digest('hex');
    assert.equal((await al('/api/odeme/bildirim', g)).status, 401); assert.equal((await al('/api/odeme/bildirim', g, { 'x-imza': imza.replace(/./, k => k === '0' ? '1' : '0') })).status, 401);
    for (let i = 0; i < 3; i++) assert.equal((await al('/api/odeme/bildirim', g, { 'x-imza': imza })).status, 200);
    assert.equal((await (await al('/api/durum')).json()).state.elmas, state.elmas + 100);
    assert.equal((await al('/api/eylem', { type: 'testCag', data: {} })).status, 400); assert.equal((await al('/api/eylem', { type: 'hediye', data: {} })).status, 400);
  } finally { a.server.closeAllConnections(); a.server.close(); }
});

test('geliştirici denemesi yalnızca sunucu açarsa geçerlidir', async () => {
  const a = createApp({ deneme: true }); await new Promise(r => a.server.listen(0, r)); const kok = `http://127.0.0.1:${a.server.address().port}`; let c = '';
  const al = async (p, body) => { const r = await fetch(kok + p, { method: body ? 'POST' : 'GET', headers: { cookie: c, 'content-type': 'application/json' }, body: body && JSON.stringify(body) }); c ||= r.headers.get('set-cookie')?.split(';')[0]; return { status: r.status, body: await r.json() }; };
  try { assert.equal((await al('/api/kayit', { name: 'deneyen', password: 'parola123' })).body.state.test, true); assert.equal((await al('/api/eylem', { type: 'testCag', data: {} })).body.state.age, 1); }
  finally { a.server.closeAllConnections(); a.server.close(); }
  const n = client(), id = (await n('/api/kayit', { name: 'normal', password: 'parola123' })).body.me.id; edit(id, s => { s.test = true; });
  assert.equal((await n('/api/durum')).body.state.test, undefined);
});
