import * as R from '/shared/rules.js';
import { RES, BUILDINGS } from '/shared/data.js';
import { City, introScene } from './city.js';
import { ERA } from './art.js';
import { panels, AGES, esc, icon, num, dur, advice, armyOf, commanderOf } from './ui.js';
import { playBattle } from './battle.js';

const app = document.getElementById('app'), $ = (q, el = document) => el.querySelector(q);
let G = null; // { s, me, unseen, offset, ui, city, world, reports, es, timer }
const now = () => Date.now() + (G?.offset ?? 0);

async function api(path, body) {
  let res; try { res = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : {}); }
  catch { throw new Error('Sunucuya ulaşılamıyor. Bağlantını denetle.'); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) { if (res.status === 401 && G) { leave(); } const e = new Error(data.error ?? 'Bir sorun oldu.'); e.status = res.status; throw e; }
  return data;
}
function toast(text, bad) { const t = document.createElement('div'); t.className = 'toast' + (bad ? ' kotu' : ''); t.textContent = text; const box = $('#toasts'); while (box.children.length > 2) box.firstChild.remove(); box.append(t); setTimeout(() => t.remove(), 3800); }

// ---- Giriş
function showLogin(signup = false) {
  app.innerHTML = `<main id="login"><canvas aria-hidden="true"></canvas><form class="kapi"><h1>Çağlar</h1><p>Bir kabile ateşinden galaksiye uzanan şehrini kur.</p>
    <label for="ad">Oyuncu adı</label><input id="ad" name="name" autocomplete="username" required minlength="3" maxlength="16" autocapitalize="none">
    <label for="pw">Parola</label><input id="pw" name="password" type="password" required minlength="8" maxlength="200">
    <button class="btn genis"></button><button type="button" class="link"></button><p class="hata" role="alert"></p></form></main>`;
  const f = $('form'), stop = introScene($('#login canvas'));
  const mode = () => { $('.btn', f).textContent = signup ? 'Kabileni kur' : 'Giriş yap'; $('.link', f).textContent = signup ? 'Hesabım var, giriş yap' : 'Yeni oyuncuyum, kayıt ol'; $('#pw').autocomplete = signup ? 'new-password' : 'current-password'; $('.hata').textContent = ''; }; mode();
  $('.link', f).onclick = () => { signup = !signup; mode(); };
  f.onsubmit = async e => { e.preventDefault(); const b = $('.btn', f); b.disabled = true; try { const v = await api(signup ? 'kayit' : 'giris', Object.fromEntries(new FormData(f))); stop(); enter(v); } catch (err) { $('.hata').textContent = err.message; b.disabled = false; } };
}
function leave() { if (!G) return; clearInterval(G.timer); G.es?.close(); G.city.destroy(); G = null; showLogin(); }

// ---- Oyun
const NAV = [['insa', 'İnşa'], ['arastirma', 'Araştırma'], ['ordu', 'Ordu'], ['kadro', 'Kadro'], ['dunya', 'Dünya'], ['rapor', 'Raporlar']];
function enter(v) {
  app.innerHTML = `<canvas id="city" aria-label="Şehir haritası"></canvas><header class="ust"></header><nav class="gezin plaka" aria-label="Oyun menüsü"></nav><div class="sira"></div><div id="yan"></div><div id="yer"></div>`;
  G = { offset: 0, ui: { panel: null, army: {}, train: {} }, html: {} }; take(v);
  G.city = new City($('#city'), { getState: () => G?.s, now, onSelect: b => { G.ui.sure = null; if (b) { G.ui.building = b.id; open('bina'); } else open(null); }, onLand: b => { G.ui.land = b; open('toprak'); if (innerWidth < 820) G.city.showLand(b); }, onGhost: renderGhost });
  G.city.fit();
  theme(); render(); G.timer = setInterval(tick, 500);
  const es = G.es = new EventSource('/api/olaylar');
  es.addEventListener('saldiri', e => { const d = JSON.parse(e.data); toast(d.win ? `${d.attacker} şehrini yağmaladı!` : `${d.attacker} saldırdı, şehrin dayandı.`, d.win); refresh(); });
  es.addEventListener('dunya', () => { if (G?.ui.panel === 'dunya') loadWorld(); });
}
function take(v) { G.s = v.state; G.me = v.me; G.unseen = v.unseen; G.offset = v.now - Date.now(); }
function theme() { document.documentElement.style.setProperty('--cag', ERA[G.s.age].accent); }
async function refresh() { try { const v = await api('durum'); if (!G) return; const a = G.s.age; take(v); if (a !== G.s.age) theme(); if (G.ui.panel === 'rapor') loadReports(); render(); } catch (e) { if (G) toast(e.message, true); } }
async function loadWorld() { try { const w = await api('dunya'); if (G) { G.world = w.players; render(); } } catch (e) { toast(e.message, true); } }
async function loadReports() { try { const r = await api('raporlar'); if (G) { G.reports = r.reports; G.unseen = 0; render(); } } catch (e) { toast(e.message, true); } }
document.addEventListener('visibilitychange', () => { if (!document.hidden && G) refresh(); });

function open(p) {
  if (!G) return; if (G.city?.ghost) { G.city.ghost = null; renderGhost(); }
  G.ui.panel = p; G.html.panel = null; if (p !== 'bina' && G.city) G.city.selected = null; if (p !== 'toprak' && G.city) G.city.land = null;
  if (p === 'dunya') loadWorld(); if (p === 'rapor') loadReports(); render();
  if (p) $('.panel h2')?.focus({ preventScroll: true });
}

function put(el, key, html) { if (G.html[key] === html) return false; G.html[key] = html; el.innerHTML = html; return true; }
function render() {
  if (!G) return; const { s, ui } = G, r = R.rates(s), cap = R.capacity(s), pop = R.population(s);
  put($('.ust'), 'top', `<button class="plaka cag" data-act="open" data-d="&quot;cag&quot;"><span class="no d">${s.age + 1}</span><span><b class="d">${AGES[s.age]}</b><small>${s.age < R.MAX_AGE ? 'Çağ hedefleri' : 'Son çağ'}</small></span></button>
    <div class="plaka kaynak">${Object.keys(RES).map(k => `<div class="kay" data-res="${k}" style="color:var(--${k})" title="${RES[k]}: kapasite ${num(cap)}">${icon(k)}<b class="num" style="color:var(--yazi)"></b><small class="num">+${num(r[k])}<span class="uz">/sa</span></small><i></i></div>`).join('')}<div class="kay" title="Boş nüfus / toplam">${icon('nufus')}<b class="num ${pop.free ? '' : 'kotu'}">${pop.free}</b><small class="num">/ ${pop.max}<span class="uz"> nüfus</span></small></div></div>
    <div class="plaka hesap"><b>${esc(G.me.name)}</b><button class="simge" data-act="zoom" data-d="1.25" aria-label="Yakınlaştır">${icon('arti')}</button><button class="simge" data-act="zoom" data-d="0.8" aria-label="Uzaklaştır">${icon('eksi')}</button><button class="simge" data-act="logout" aria-label="Çıkış yap" title="Çıkış yap">${icon('cikis')}</button></div>`);
  put($('.gezin'), 'nav', NAV.map(([k, l]) => `<button data-act="nav" data-d="&quot;${k}&quot;" aria-pressed="${ui.panel === k}">${icon(k)}${l}${k === 'rapor' && G.unseen ? `<span class="rozet">${G.unseen}</span>` : ''}</button>`).join(''));
  const jobs = s.buildings.filter(b => b.up).map(b => [BUILDINGS[b.type].names[R.eraOf(b.up.to)], b.up.end]); if (s.train[0]) { const t = s.train[0], u = R.parseUnit(t.unit); jobs.push([`${R.unitName(u.cls, u.age)} × ${t.left}`, t.next + t.each * (t.left - 1)]); }
  const a = advice(s), phone = innerWidth < 820;
  put($('.sira'), 'jobs', phone && (ui.panel || G.city?.ghost) ? '' : jobs.slice(0, 4).map(([n, e]) => `<div class="plaka is">${icon('cekic')}${n}<span class="num" data-end="${e}"></span></div>`).join('') + (a ? `<button class="plaka hedef" data-act="open" data-d="&quot;${a[1]}&quot;">${a[0]}</button>` : ''));
  const side = $('#yan'), p = ui.panel && panels[ui.panel];
  if (!p) { put(side, 'panel', ''); return clocks(); }
  const ctx = { s, ui, world: G.world, reports: G.reports, now: now() }, title = typeof p.title === 'function' ? p.title(ctx) : p.title;
  const html = `<section class="panel plaka ${p.wide ? 'genis' : ''}" aria-label="${title}"><header><h2 tabindex="-1" style="outline:0">${title}</h2><button class="simge" data-act="open" data-d="null" aria-label="Kapat">${icon('kapat')}</button></header><div class="govde">${p.body(ctx)}</div></section>`;
  if (G.html.panel !== html) {
    // Yeniden çizerken kaydırma yerini ve odağı koru.
    const same = G.shown === ui.panel, body = $('.govde', side), top = same ? body?.scrollTop ?? 0 : 0, map = $('.harita', side), mp = map && [map.scrollLeft, map.scrollTop], f = document.activeElement, fk = f?.dataset?.key, fa = side.contains(f) && f.dataset.act ? [f.dataset.act, f.dataset.d] : null, raw = f?.type === 'number' ? f.value : null;
    put(side, 'panel', html); $('.govde', side).scrollTop = top;
    const m2 = $('.harita', side); if (m2) { if (mp) [m2.scrollLeft, m2.scrollTop] = mp; else { const me = $('.kent.ben', m2); if (me) { m2.scrollLeft = me.offsetLeft - m2.clientWidth / 2; m2.scrollTop = me.offsetTop - m2.clientHeight / 2; } } }
    if (fk) { const n = side.querySelector(`[data-key="${CSS.escape(fk)}"]`); if (n) { if (raw !== null) n.value = raw; n.focus({ preventScroll: true }); } } else if (fa) [...side.querySelectorAll('[data-act]')].find(b => b.dataset.act === fa[0] && b.dataset.d === fa[1])?.focus({ preventScroll: true });
    G.shown = ui.panel;
  }
  clocks();
}
function clocks() {
  const t = now(), s = G.s, cap = R.capacity(s);
  for (const e of document.querySelectorAll('[data-end]')) { const v = dur(e.dataset.end - t); if (e.textContent !== v) e.textContent = v; }
  for (const e of document.querySelectorAll('[data-from]')) e.style.width = Math.max(0, Math.min(100, (t - e.dataset.from) / (e.dataset.to - e.dataset.from) * 100)) + '%';
  for (const e of document.querySelectorAll('[data-res]')) { const v = s.res[e.dataset.res]; $('b', e).textContent = num(v); $('i', e).style.width = Math.min(100, v / cap * 100) + '%'; e.classList.toggle('dolu', v >= cap); }
}
function tick() {
  if (!G || document.hidden) return; const s = G.s, before = { b: s.buildings.map(b => b.level).join(), r: s.techs.length };
  R.advance(s, now());
  if (before.b !== s.buildings.map(b => b.level).join()) toast('İnşaat tamamlandı.');
  if (s.techs.length > before.r) toast('Araştırma tamamlandı.');
  if (!dragging) render(); else clocks();
}
let dragging = false, busy = false;
async function send(path, body, after) {
  if (busy) return; busy = true;
  try { const age = G.s.age, v = await api(path, body); if (!G) return; take(v); if (G.s.age !== age) { theme(); ceremony(); } after?.(v); render(); }
  catch (e) { toast(e.message, true); if (G && e.status === 400) refresh(); }
  finally { busy = false; }
}
function ceremony() { const d = document.createElement('div'); d.className = 'cagsahne'; d.innerHTML = `<p class="d">${G.s.age + 1}. çağ</p><h1>${AGES[G.s.age]}</h1>`; document.body.append(d); setTimeout(() => d.remove(), 3300); open(null); }
function renderGhost() {
  const g = G.city.ghost, el = $('#yer'); if (!g) { el.innerHTML = ''; return; }
  const ok = G.city.ghostOk(); if (!el.firstChild) { el.innerHTML = `<div class="plaka yerles"><span></span><button class="btn" data-act="confirm"></button><button class="btn ikincil" data-act="cancel">Vazgeç</button></div>`; $('.btn', el).textContent = g.id ? 'Buraya taşı' : 'Buraya kur'; }
  $('span', el).textContent = ok ? 'Yerini seç' : 'Buraya sığmıyor'; $('.btn', el).disabled = !ok;
}
function ghost(type, id) { open(null); if (G.city.startGhost(type, id)) renderGhost(); else toast('Boş yer kalmadı. Önce yeni toprak aç.', true); }

const CLICK = {
  open: d => open(d), nav: d => open(G.ui.panel === d ? null : d), zoom: d => G.city.zoomBy(d),
  do: d => send('eylem', d), place: t => ghost(t), move: id => ghost(G.s.buildings.find(b => b.id === id).type, id),
  confirm() { const g = G.city.ghost; if (!g || !G.city.ghostOk()) return; send('eylem', g.id ? { type: 'move', data: { id: g.id, x: g.x, y: g.y } } : { type: 'build', data: { type: g.type, x: g.x, y: g.y } }, () => { G.city.ghost = null; renderGhost(); }); },
  land(b) { G.ui.land = b; open('toprak'); G.city.showLand(b); },
  expand(b) { send('eylem', { type: 'expand', data: { b } }, () => { open(null); toast('Yeni toprak açıldı.'); }); },
  cancel() { G.city.ghost = null; renderGhost(); },
  demolish(id) { if (G.ui.sure !== id) G.ui.sure = id; else { G.ui.sure = null; send('eylem', { type: 'demolish', data: { id } }, () => open(null)); } },
  disband(k) { if (G.ui.sure !== k) G.ui.sure = k; else { G.ui.sure = null; send('eylem', { type: 'disband', data: { unit: k, n: G.s.units[k] } }); } },
  tech(k) { G.ui.tech = k; }, techAge(a) { G.ui.techAge = a; }, unitAge(a) { G.ui.unitAge = a; }, staff(k) { G.ui.staff = k; }, world(k) { G.ui.world = k; }, target(id) { G.ui.target = id; },
  campaign() { send('sefer', { army: armyOf(G.s, G.ui), commander: commanderOf(G.s, G.ui)?.id ?? null }, v => { G.ui.army = {}; playBattle(v.battle); }); },
  attack() { send('saldiri', { target: G.ui.target, army: armyOf(G.s, G.ui), commander: commanderOf(G.s, G.ui)?.id ?? null }, v => { G.ui.army = {}; playBattle(v.battle, loadWorld); }); },
  replay(id) { const r = G.reports.find(r => r.id === id); if (r) playBattle(r); },
  async logout() { try { await api('cikis', {}); leave(); } catch (e) { toast(e.message, true); } },
};
app.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (!b || b.disabled || !G) return; CLICK[b.dataset.act](b.dataset.d === undefined ? undefined : JSON.parse(b.dataset.d)); if (G) render(); });
app.addEventListener('input', e => { const d = e.target.dataset; if (!G) return; if (d.train) { const n = parseInt(e.target.value, 10); if (n > 0) { G.ui.train[d.train] = Math.min(100, n); render(); } } if (d.army) { G.ui.army[d.army] = +e.target.value; e.target.closest('.birlik').querySelector('b').textContent = `${e.target.value} / ${G.s.units[d.army] ?? 0}`; if (!dragging) render(); } });
app.addEventListener('change', e => { const d = e.target.dataset; if (!G) return; if ('commander' in d) G.ui.commander = e.target.value; if (d.assign) send('eylem', { type: 'assignManager', data: { id: d.assign, building: e.target.value ? +e.target.value : null } }); if (d.train) e.target.value = G.ui.train[d.train] ?? 5; render(); });
// Kaydırıcı sürüklenirken veya açılır liste açıkken paneli yeniden çizme.
app.addEventListener('pointerdown', e => { if (e.target.type === 'range') dragging = true; });
addEventListener('pointerup', () => { if (dragging) { dragging = false; render(); } }); addEventListener('pointercancel', () => { dragging = false; });
app.addEventListener('focusin', e => { if (e.target.tagName === 'SELECT') dragging = true; }); app.addEventListener('focusout', e => { if (e.target.tagName === 'SELECT') dragging = false; });
addEventListener('keydown', e => { if (e.key !== 'Escape' || !G || $('.savas')) return; if (G.city.ghost) CLICK.cancel(); else open(null); });

api('durum').then(enter, e => { showLogin(); if (e.status !== 401) toast(e.message, true); });
