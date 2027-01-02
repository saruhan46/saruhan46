import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { extname, join, normalize, sep } from 'node:path';
import { createHash, createHmac, randomBytes, randomInt, scrypt, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';
import { openDb, tx } from './db.js';
import * as R from '../shared/rules.js';
import { paketOf } from '../shared/magaza.js';
import { googleGiris } from './google.js';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json', '.mp3': 'audio/mpeg' };
const CACHE = { '.woff2': 'max-age=31536000', '.webp': 'max-age=86400', '.png': 'max-age=86400', '.mp3': 'max-age=86400' };
const SESSION_MS = 60 * 24 * R.HOUR;
const kdf = promisify(scrypt);
const sha = v => createHash('sha256').update(v).digest('hex');

class HttpError extends Error { constructor(status, msg) { super(msg); this.status = status; } }

async function hashPw(pw, salt = randomBytes(16)) {
  return salt.toString('hex') + ':' + (await kdf(pw, salt, 32)).toString('hex');
}
async function checkPw(pw, stored) {
  const [salt, hash] = stored.split(':');
  return timingSafeEqual(await kdf(pw, Buffer.from(salt, 'hex'), 32), Buffer.from(hash, 'hex'));
}
const DUMMY = await hashPw('yok');

function limiter(max, windowMs) {
  const hits = new Map();
  return key => {
    const now = Date.now();
    if (hits.size > 5000) for (const [k, h] of hits) if (h.until < now) hits.delete(k);
    let h = hits.get(key);
    if (!h || h.until < now) hits.set(key, h = { n: 0, until: now + windowMs });
    if (++h.n > max) throw new HttpError(429, 'Çok fazla deneme. Biraz sonra yeniden dene.');
  };
}

async function readBody(req) {
  if (!/^application\/json\b/.test(req.headers['content-type'] ?? '')) throw new HttpError(415, 'JSON bekleniyor.');
  const parts = []; let size = 0;
  for await (const c of req) {
    if ((size += c.length) > 20000) throw new HttpError(413, 'İstek çok büyük.');
    parts.push(c);
  }
  return Buffer.concat(parts);
}
function parse(buf) {
  try {
    const v = JSON.parse(buf.toString());
    if (v && typeof v === 'object' && !Array.isArray(v)) return v;
  } catch { /* aşağıda */ }
  throw new HttpError(400, 'İstek anlaşılamadı.');
}

const readJson = async req => parse(await readBody(req));
/** Adı belirlenmemiş üyeye verilen geçici ad. */
const geciciAd = () => 'Oyuncu' + randomInt(1e5, 1e6);
const adAnahtari = name => {
  if (typeof name !== 'string' || !/^[\p{L}\p{N}_-]{3,16}$/u.test(name)) throw new HttpError(400, 'Oyuncu adı 3-16 harf veya rakam olmalı.');
  return name.normalize('NFKC').toLocaleLowerCase('tr');
};

/**
 * options: dbPath, hiz (oyun hızı), proxy (ters vekil arkasında mı), secure (çerez yalnızca HTTPS),
 * deneme (geliştirici denemesi: bekleme ve kaynak sınırı yok), google { id, sir, adres }, odeme { sayfa, anahtar }
 */
export function createApp({ dbPath = ':memory:', hiz = 1, proxy = false, secure = false, deneme = false, google = null, odeme = null } = {}) {
  const G = google && googleGiris(google);
  const db = openDb(dbPath);
  const q = {
    byKey: db.prepare('SELECT * FROM users WHERE name_key = ?'),
    byId: db.prepare('SELECT * FROM users WHERE id = ?'),
    all: db.prepare('SELECT id, name, x, y, state FROM users'),
    count: db.prepare('SELECT COUNT(*) n FROM users'),
    add: db.prepare('INSERT INTO users(name, name_key, pw, created, x, y, state) VALUES(?,?,?,?,?,?,?)'),
    save: db.prepare('UPDATE users SET state = ? WHERE id = ?'),
    byGoogle: db.prepare('SELECT * FROM users WHERE google = ?'),
    setGoogle: db.prepare('UPDATE users SET google = ?, adsiz = 1 WHERE id = ?'),
    rename: db.prepare('UPDATE users SET name = ?, name_key = ?, adsiz = 0 WHERE id = ? AND adsiz = 1'),
    pay: db.prepare('INSERT OR IGNORE INTO odemeler(islem, user, paket, elmas, at) VALUES(?,?,?,?,?)'),
    session: db.prepare('SELECT user FROM sessions WHERE hash = ? AND expires > ?'),
    addSession: db.prepare('INSERT INTO sessions VALUES(?,?,?)'),
    delSession: db.prepare('DELETE FROM sessions WHERE hash = ? OR expires < ?'),
    addReport: db.prepare('INSERT INTO reports(user, at, data) VALUES(?,?,?)'),
    trim: db.prepare('DELETE FROM reports WHERE user = ? AND id NOT IN (SELECT id FROM reports WHERE user = ? ORDER BY id DESC LIMIT 50)'),
    reports: db.prepare('SELECT id, at, seen, data FROM reports WHERE user = ? ORDER BY id DESC'),
    unseen: db.prepare('SELECT COUNT(*) n FROM reports WHERE user = ? AND seen = 0'),
    see: db.prepare('UPDATE reports SET seen = 1 WHERE user = ?'),
  };
  const streams = new Map();
  const push = (user, event, data = {}) => {
    for (const res of streams.get(user) ?? []) res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  };
  const broadcast = event => { for (const id of streams.keys()) push(id, event); };
  const loginLimit = limiter(10, 10 * 60e3), signupLimit = limiter(10, 60 * 60e3), actLimit = limiter(300, 60e3);

  const load = (user, now) => {
    const s = R.migrate(JSON.parse(user.state));
    if (deneme) s.test = true; else delete s.test;
    R.advance(s, now);
    s.hiz = hiz;
    return s;
  };
  const save = (id, s) => q.save.run(JSON.stringify(s), id);
  const view = (user, s, now) => ({ now, me: { id: user.id, name: user.name, x: user.x, y: user.y, adsiz: !!user.adsiz }, unseen: q.unseen.get(user.id).n, state: s });

  const token = req => /(?:^|;\s*)oturum=([\w-]+)/.exec(req.headers.cookie ?? '')?.[1];
  const auth = req => {
    const t = token(req), row = t && q.session.get(sha(t), Date.now());
    if (!row) throw new HttpError(401, 'Önce giriş yap.');
    return q.byId.get(row.user);
  };
  const cookie = (v, age) => `oturum=${v}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${age}${secure ? '; Secure' : ''}`;
  const login = (res, id) => {
    const t = randomBytes(32).toString('base64url'), now = Date.now();
    q.delSession.run('', now);
    q.addSession.run(sha(t), id, now + SESSION_MS);
    res.setHeader('Set-Cookie', cookie(t, SESSION_MS / 1000));
  };
  // Şehirler dünyaya ayçiçeği düzeninde yayılır: kimse üst üste binmez.
  const place = n => {
    const a = n * 2.399963, r = 90 * Math.sqrt(n + 0.5);
    return [Math.round(Math.cos(a) * r), Math.round(Math.sin(a) * r)];
  };

  /** Yeni üye ve şehri. */
  const uyeEkle = (name, key, pw, now) => {
    const [x, y] = place(q.count.get().n), s = R.newState(now, hiz);
    if (deneme) s.test = true;
    return Number(q.add.run(name, key, pw, now, x, y, JSON.stringify(s)).lastInsertRowid);
  };
  const cerez = (req, ad) => new RegExp(`(?:^|;\\s*)${ad}=([\\w-]+)`).exec(req.headers.cookie ?? '')?.[1];
  const git = (res, yer) => { res.writeHead(303, { Location: yer, 'Cache-Control': 'no-store' }); res.end(); return null; };
  const googleUye = (res, sub) => {
    let id = q.byGoogle.get(sub)?.id;
    if (!id) {
      let ad; do ad = geciciAd(); while (q.byKey.get(ad.toLocaleLowerCase('tr')));
      id = tx(db, () => { const n = uyeEkle(ad, ad.toLocaleLowerCase('tr'), '', Date.now()); q.setGoogle.run(sub, n); return n; });
      broadcast('dunya');
    }
    login(res, id);
  };

  const routes = {
    /** Giriş ve mağaza ekranının bilmesi gerekenler. */
    'GET /api/ayar'() { return { google: !!G, odeme: !!odeme, deneme }; },
    async 'POST /api/google/basla'(req, res, ip) {
      loginLimit(ip + '|google');
      const { uygulama } = await readJson(req);
      if (!G) throw new HttpError(503, 'Google ile giriş bu sunucuda açık değil.');
      const { bag, url } = G.basla(uygulama === true);
      // Google'dan dönüş başka siteden geldiği için bu çerez Lax olmak zorunda.
      res.setHeader('Set-Cookie', `gbag=${bag}; HttpOnly; SameSite=Lax; Path=/api/google; Max-Age=600${secure ? '; Secure' : ''}`);
      return { url };
    },
    async 'GET /api/google/donus'(req, res) {
      if (!G) throw new HttpError(404, 'Bulunamadı.');
      const p = new URL(req.url, 'http://x').searchParams;
      const r = await G.don({ state: p.get('state') ?? '', code: p.get('code') }, cerez(req, 'gbag')).catch(() => null);
      if (!r) return git(res, '/?giris=olmadi');
      if (r.kod) return git(res, `caglar://giris?kod=${r.kod}`);
      googleUye(res, r.sub);
      return git(res, '/');
    },
    'GET /api/google/kod'(req, res) {
      const sub = G?.kod(new URL(req.url, 'http://x').searchParams.get('kod') ?? '', cerez(req, 'gbag'));
      if (!sub) return git(res, '/?giris=olmadi');
      googleUye(res, sub);
      return git(res, '/');
    },
    /** Google ile gelen yeni üye adını bir kez seçer. */
    async 'POST /api/ad'(req) {
      const { name } = await readJson(req), u = auth(req), key = adAnahtari(name), now = Date.now();
      actLimit(u.id);
      const var_ = q.byKey.get(key);
      if (var_ && var_.id !== u.id) throw new HttpError(409, 'Bu oyuncu adı alınmış.');
      if (!q.rename.run(name, key, u.id).changes) throw new HttpError(400, 'Adın zaten belirlenmiş.');
      broadcast('dunya');
      return view(q.byId.get(u.id), load(u, now), now);
    },
    /** Ödeme sayfasının adresi. Elmas burada değil, imzalı bildirim gelince verilir. */
    async 'POST /api/satinal'(req) {
      const { paket } = await readJson(req), u = auth(req);
      actLimit(u.id);
      if (!paketOf(paket)) throw new HttpError(400, 'Böyle bir paket yok.');
      if (!odeme) throw new HttpError(503, 'Satın alma henüz açılmadı.');
      const url = new URL(odeme.sayfa);
      url.searchParams.set('oyuncu', u.id); url.searchParams.set('paket', paket);
      return { url: url.href };
    },
    /**
     * Ödeme sağlayıcısının bildirimi: { islem, oyuncu, paket, at }, x-imza: gövdenin HMAC-SHA256 özeti (hex).
     * Aynı işlem numarası kaç kez gelirse gelsin elmas bir kez verilir.
     */
    async 'POST /api/odeme/bildirim'(req) {
      if (!odeme) throw new HttpError(404, 'Bulunamadı.');
      const ham = await readBody(req), bek = createHmac('sha256', odeme.anahtar).update(ham).digest(), gel = Buffer.from(String(req.headers['x-imza'] ?? ''), 'hex');
      if (gel.length !== bek.length || !timingSafeEqual(gel, bek)) throw new HttpError(401, 'İmza geçersiz.');
      const { islem, oyuncu, paket } = parse(ham), p = paketOf(paket), now = Date.now();
      const u = Number.isInteger(oyuncu) && q.byId.get(oyuncu);
      if (typeof islem !== 'string' || !/^[\w.:-]{4,120}$/.test(islem) || !p || !u) throw new HttpError(400, 'Bildirim geçersiz.');
      const yeni = tx(db, () => {
        if (!q.pay.run(islem, u.id, p.id, p.elmas, now).changes) return false;
        const s = load(u, now); s.elmas += p.elmas; save(u.id, s);
        return true;
      });
      if (yeni) push(u.id, 'elmas', { n: p.elmas });
      return { tamam: true };
    },
    async 'POST /api/kayit'(req, res, ip) {
      signupLimit(ip);
      const { name, password } = await readJson(req);
      const key = adAnahtari(name);
      if (typeof password !== 'string' || password.length < 8 || password.length > 200) throw new HttpError(400, 'Parola en az 8 karakter olmalı.');
      const pw = await hashPw(password), now = Date.now();
      if (q.byKey.get(key)) throw new HttpError(409, 'Bu oyuncu adı alınmış.');
      const id = uyeEkle(name, key, pw, now), u = q.byId.get(id);
      login(res, id);
      broadcast('dunya');
      return view(u, load(u, now), now);
    },
    async 'POST /api/giris'(req, res, ip) {
      const { name, password } = await readJson(req);
      if (typeof name !== 'string' || typeof password !== 'string' || password.length > 200) throw new HttpError(400, 'Oyuncu adı ve parola gerekli.');
      const key = name.normalize('NFKC').toLocaleLowerCase('tr');
      loginLimit(ip + '|' + key);
      const user = q.byKey.get(key), ok = await checkPw(password, user?.pw || DUMMY);
      if (!user?.pw || !ok) throw new HttpError(401, 'Oyuncu adı veya parola yanlış.');
      login(res, user.id);
      const now = Date.now();
      return view(user, load(user, now), now);
    },
    async 'POST /api/cikis'(req, res) {
      await readJson(req);
      const t = token(req);
      if (t) q.delSession.run(sha(t), Date.now());
      res.setHeader('Set-Cookie', cookie('', 0));
      return {};
    },
    'GET /api/durum'(req) {
      const u = auth(req), now = Date.now();
      return view(u, load(u, now), now);
    },
    async 'POST /api/eylem'(req) {
      const action = await readJson(req);
      const u = auth(req), now = Date.now();
      actLimit(u.id);
      const s = load(u, now), age = s.age;
      R.act(s, action, now);
      save(u.id, s);
      if (s.age !== age || action.type === 'empire') broadcast('dunya');
      return view(u, s, now);
    },
    async 'POST /api/sefer'(req) {
      const body = await readJson(req);
      const u = auth(req), now = Date.now();
      actLimit(u.id);
      const s = load(u, now), stage = s.stage;
      const battle = R.campaign(s, body, now, randomInt(2 ** 32));
      const report = { kind: 'sefer', stage, ...battle };
      tx(db, () => { save(u.id, s); addReport(u.id, now, report, 1); });
      return { ...view(u, s, now), battle: report };
    },
    async 'POST /api/saldiri'(req) {
      const body = await readJson(req);
      const u = auth(req), now = Date.now();
      actLimit(u.id);
      if (!Number.isInteger(body.target) || body.target === u.id) throw new HttpError(400, 'Hedef geçersiz.');
      const foe = q.byId.get(body.target);
      if (!foe) throw new HttpError(404, 'Bu şehir bulunamadı.');
      const s = load(u, now), f = load(foe, now);
      const battle = R.attack(s, f, body, now, randomInt(2 ** 32));
      const base = { ...battle, attacker: u.name, defender: foe.name };
      const mine = { kind: 'saldiri', ...base };
      tx(db, () => {
        save(u.id, s); save(foe.id, f);
        addReport(u.id, now, mine, 1);
        addReport(foe.id, now, { kind: 'savunma', ...base }, 0);
      });
      push(foe.id, 'saldiri', { attacker: u.name, win: battle.win });
      broadcast('dunya');
      return { ...view(u, s, now), battle: mine };
    },
    'GET /api/dunya'(req) {
      const me = auth(req), now = Date.now();
      return { now, players: q.all.all().map(u => {
        const s = load(u, now);
        return { id: u.id, name: u.name, x: u.x, y: u.y, age: s.age, imp: s.imp, score: R.score(s), shield: s.shield, wins: s.wins, me: u.id === me.id, online: streams.has(u.id) };
      }).sort((a, b) => b.score - a.score) };
    },
    'GET /api/raporlar'(req) {
      const u = auth(req);
      const out = q.reports.all(u.id).map(r => ({ id: r.id, at: r.at, seen: r.seen, ...JSON.parse(r.data) }));
      q.see.run(u.id);
      return { reports: out };
    },
    'GET /api/olaylar'(req, res) {
      const u = auth(req);
      const set = streams.get(u.id) ?? new Set();
      if (set.size >= 6) throw new HttpError(429, 'Çok fazla açık sekme.');
      res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store', 'X-Accel-Buffering': 'no' });
      res.write('retry: 3000\n\n');
      streams.set(u.id, set.add(res));
      res.on('close', () => { set.delete(res); if (!set.size && streams.get(u.id) === set) streams.delete(u.id); });
      return null;
    },
  };
  function addReport(user, at, data, seen) {
    const { lastInsertRowid } = q.addReport.run(user, at, JSON.stringify(data));
    if (seen) db.prepare('UPDATE reports SET seen = 1 WHERE id = ?').run(lastInsertRowid);
    q.trim.run(user, user);
  }

  async function serveStatic(path, res) {
    const base = path.startsWith('/shared/') ? ROOT : join(ROOT, 'public');
    const file = normalize(join(base, path === '/' ? 'index.html' : path));
    const allowed = path.startsWith('/shared/') ? join(ROOT, 'shared') + sep : join(ROOT, 'public') + sep;
    if (!file.startsWith(allowed) || !TYPES[extname(file)]) throw new HttpError(404, 'Bulunamadı.');
    const body = await readFile(file).catch(() => { throw new HttpError(404, 'Bulunamadı.'); });
    res.writeHead(200, { 'Content-Type': TYPES[extname(file)], 'Cache-Control': CACHE[extname(file)] ?? 'no-cache' });
    res.end(body);
  }

  const server = http.createServer(async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'no-referrer');
    res.setHeader('Content-Security-Policy', "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'");
    try {
      let path;
      try { path = decodeURIComponent(req.url.split('?')[0]); } catch { throw new HttpError(400, 'Adres geçersiz.'); }
      if (path.includes('\0')) throw new HttpError(400, 'Adres geçersiz.');
      const route = `${req.method} ${path}`;
      if (Object.hasOwn(routes, route)) {
        const ip = proxy ? (req.headers['x-forwarded-for'] ?? '').split(',').pop().trim() || req.socket.remoteAddress : req.socket.remoteAddress;
        const out = await routes[route](req, res, ip);
        if (out === null) return;
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
        res.end(JSON.stringify(out));
      } else if (req.method === 'GET' && !path.startsWith('/api/')) await serveStatic(path, res);
      else throw new HttpError(404, 'Bulunamadı.');
    } catch (e) {
      const status = e instanceof HttpError ? e.status : e instanceof R.RuleError ? 400 : 500;
      if (status === 500) console.error(e);
      if (res.headersSent) return res.end();
      res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ error: status === 500 ? 'Sunucuda beklenmeyen bir hata oldu.' : e.message }));
    }
  });
  const ping = setInterval(() => { for (const set of streams.values()) for (const r of set) r.write(': \n\n'); }, 25e3);
  server.on('close', () => { clearInterval(ping); db.close(); });
  return { server, db };
}
