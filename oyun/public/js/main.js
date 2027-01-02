import * as R from '/shared/rules.js';
import { RES, MANAGERS, techName } from '/shared/data.js';
import { City, introScene } from './city.js';
import { ERA, buildingURL, unitURL, rulerURL, preload, binaKey, birlikKey } from './art.js';
import { EMPIRES, EMP_IDS, buildingNameOf, unitNameOf, commanderNameOf, donemOf } from '/shared/imparatorluk.js';
import { ayar, ayarla } from './ayar.js';
import { cal, muzik, ortam } from './ses.js';
import { dilKur, c as cev } from './ceviri.js';
import { panels, AGES, esc, icon, num, dur, advice, armyOf, commanderOf, techURL, splitTech, testKipi, SUR_TIP } from './ui.js';
import { playBattle as savas } from './battle.js';

const app = document.getElementById('app'), $ = (q, el = document) => el.querySelector(q);
let ayarlar = { google: false, odeme: false, deneme: false };
let G = null; // { s, me, unseen, offset, ui, city, world, reports, es, timer }
const now = () => Date.now() + (G?.offset ?? 0);

async function api(path, body) {
  let res; try { res = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : {}); }
  catch { throw new Error('Sunucuya ulaşılamıyor. Bağlantını denetle.'); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) { if (res.status === 401 && G) { leave(); } const e = new Error(data.error ?? 'Bir sorun oldu.'); e.status = res.status; throw e; }
  return data;
}
const playBattle = (r, son) => savas(r, () => { ortamSec(); son?.(); });
function toast(text, bad) { cal(bad ? 'hata' : 'bildirim', { kuvvet: 0.5 }); const t = document.createElement('div'); t.className = 'toast' + (bad ? ' kotu' : ''); t.textContent = cev(text); const box = $('#toasts'); while (box.children.length > 2) box.firstChild.remove(); box.append(t); setTimeout(() => t.remove(), 3800); }

// ---- Giriş
function showLogin(signup = false) {
  app.innerHTML = `<main id="login"><canvas aria-hidden="true"></canvas><form class="kapi"><h1>Çağlar</h1><p>Bir kabile ateşinden galaksiye uzanan şehrini kur.</p>
    <div class="googlealan" hidden><button type="button" class="btn genis google"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="#4285f4" d="M22.6 12.2c0-.8-.1-1.5-.2-2.2H12v4.3h5.9a5 5 0 0 1-2.2 3.3v2.8h3.6c2.1-2 3.3-4.8 3.3-8.2Z"/><path fill="#34a853" d="M12 23c3 0 5.500-1 7.300-2.700l-3.600-2.800c-1 .7-2.200 1.100-3.700 1.100-2.900 0-5.300-1.900-6.200-4.500H2.200v2.800A11 11 0 0 0 12 23Z"/><path fill="#fbbc05" d="M5.800 14.100a6.600 6.600 0 0 1 0-4.200V7H2.200a11 11 0 0 0 0 9.900Z"/><path fill="#ea4335" d="M12 5.400c1.600 0 3.100.6 4.200 1.600l3.200-3.100A11 11 0 0 0 2.200 7l3.600 2.900C6.700 7.300 9.100 5.400 12 5.400Z"/></svg>Gmail hesabınla devam et</button><div class="veya"><span>ya da</span></div></div>
    <label for="ad">Oyuncu adı</label><input id="ad" name="name" autocomplete="username" required minlength="3" maxlength="16" autocapitalize="none">
    <label for="pw">Parola</label><input id="pw" name="password" type="password" required minlength="8" maxlength="200">
    <button class="btn genis"></button><button type="button" class="link"></button><p class="hata" role="alert"></p></form></main>`;
  const f = $('form'), stop = introScene($('#login canvas'));
  const mode = () => { $('.btn', f).textContent = signup ? 'Kabileni kur' : 'Giriş yap'; $('.link', f).textContent = signup ? 'Hesabım var, giriş yap' : 'Yeni oyuncuyum, kayıt ol'; $('#pw').autocomplete = signup ? 'new-password' : 'current-password'; $('.hata').textContent = ''; }; mode();
  const gAc = () => { $('.googlealan', f).hidden = !ayarlar.google; }; gAc(); ayarAl().then(gAc);
  $('.google', f).onclick = async () => { try { location.href = (await api('google/basla', { uygulama: !!window.UYGULAMA })).url; } catch (e) { $('.hata').textContent = e.message; } };
  if (new URLSearchParams(location.search).get('giris') === 'olmadi') { $('.hata').textContent = 'Google ile giriş tamamlanamadı. Yeniden dene.'; history.replaceState(null, '', '/'); }
  $('.link', f).onclick = () => { signup = !signup; mode(); };
  f.onsubmit = async e => { e.preventDefault(); const b = $('.btn', f); b.disabled = true; try { const v = await api(signup ? 'kayit' : 'giris', Object.fromEntries(new FormData(f))); stop(); enter(v); } catch (err) { $('.hata').textContent = err.message; b.disabled = false; } };
}
const ayarAl = async () => { try { ayarlar = await api('ayar'); } catch { /* giriş parolayla sürer */ } };
/** Google ile gelen yeni üye oyuncu adını bir kez seçer. */
function adSor() {
  const el = document.createElement('div'); el.className = 'secim adsor'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Oyuncu adını seç');
  el.innerHTML = `<form class="kapi"><h1>Hoş geldin</h1><p>Öbür oyuncular seni bu adla görecek.</p><label for="yeniad">Oyuncu adı</label><input id="yeniad" name="name" required minlength="3" maxlength="16" autocomplete="nickname" autocapitalize="none"><button class="btn genis">Devam et</button><p class="hata" role="alert"></p></form>`;
  document.body.append(el); $('input', el).focus();
  $('form', el).onsubmit = async e => { e.preventDefault(); try { take(await api('ad', { name: $('input', el).value })); el.remove(); render(); if (!G.s.imp) secim(); } catch (err) { $('.hata', el).textContent = err.message; } };
}
function leave() { if (!G) return; clearInterval(G.timer); G.es?.close(); G.city.destroy(); G = null; muzik(null); ortam(null); showLogin(); }

// ---- Oyun
const NAV = [['insa', 'İnşa'], ['arastirma', 'Araştırma'], ['ordu', 'Ordu'], ['kadro', 'Kadro'], ['dunya', 'Dünya'], ['rapor', 'Raporlar']];
function enter(v) {
  app.innerHTML = `<canvas id="city" aria-label="Şehir haritası"></canvas><header class="ust"></header><nav class="gezin plaka" aria-label="Oyun menüsü"></nav><div class="sira"></div><div id="yan"></div><div id="yer"></div>`;
  G = { offset: 0, ui: { panel: null, army: {}, train: {} }, html: {} }; take(v);
  G.city = new City($('#city'), { getState: () => G?.s, now, onSelect: b => { G.ui.sure = null; if (b) { G.ui.building = b.id; open('bina'); } else open(null); }, onLand: b => { G.ui.land = b; open('toprak'); if (innerWidth < 820) G.city.showLand(b); }, onGhost: renderGhost, onSur: renderGhost, onSurBitti: surDose });
  G.city.fit(); ayarAl().then(render); if (G.me.adsiz) adSor(); else if (!G.s.imp) secim(); else ortamSec();
  theme(); render(); G.timer = setInterval(tick, 500);
  const es = G.es = new EventSource('/api/olaylar');
  es.addEventListener('saldiri', e => { const d = JSON.parse(e.data); cal('uyari'); toast(d.win ? `${d.attacker} şehrini yağmaladı!` : `${d.attacker} saldırdı, şehrin dayandı.`, d.win); refresh(); });
  es.addEventListener('elmas', e => { cal('zafer'); toast(`${JSON.parse(e.data).n} elmas hesabına eklendi.`); refresh(); });
  es.addEventListener('dunya', () => { if (G?.ui.panel === 'dunya') loadWorld(); });
}
function take(v) { G.s = v.state; G.me = v.me; G.unseen = v.unseen; G.offset = v.now - Date.now(); testKipi(!!v.state.test); }
function theme() { document.documentElement.style.setProperty('--cag', ERA[G.s.age].accent); }
/** Çevre sesi çağa, müzik imparatorluğa göre. */
function ortamSec() { if (!G?.s.imp) return; muzik(G.s.imp); ortam(G.s.age < 5 ? 'doga' : G.s.age < 8 ? 'kent' : 'uzay'); }
/** İmparatorluk seçimi: yeni oyunda ve imparatorluğu olmayan eski kayıtta bir kez açılır. */
function secim() {
  const el = document.createElement('div'); let id = EMP_IDS[0]; el.className = 'secim'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'İmparatorluğunu seç');
  const ciz = () => { const E = EMPIRES[id], t = el.scrollTop; el.style.setProperty('--imp', E.renk); el.innerHTML = `<div class="secimic"><h1>İmparatorluğunu seç</h1><p class="soluk">Binaların, askerlerin, komutanların ve çağların ona göre gelişir. Seçimin kalıcıdır.</p>
    <div class="impler" role="radiogroup" aria-label="İmparatorluklar">${EMP_IDS.map(k => `<button role="radio" aria-checked="${k === id}" data-imp="${k}" style="--imp:${EMPIRES[k].renk}"><img src="${rulerURL(k)}" alt=""><b>${EMPIRES[k].ad}</b></button>`).join('')}</div>
    <div class="impdetay"><img class="huk" src="${rulerURL(id)}" alt=""><div><h2>${E.ad}</h2><p class="soluk">${E.hukumdar}</p><p>${E.soz}</p><ul class="liste">${E.ozet.map(o => `<li>${icon('tik')} ${o}</li>`).join('')}<li>${icon('kalkan')} <span>Altın çağı: <b>${AGES[E.altin]}</b>. Bu çağda üstünlükler iki katına çıkar.</span></li></ul></div></div>
    <div class="impyol">${[2, 3, 4, 5, 7, 9].map(a => `<figure><div style="--zemin:${ERA[a].ground[0]}"><img src="${buildingURL('merkez', a * 3 + 2, id)}" alt=""><img class="er" src="${unitURL('piyade', a, id)}" alt=""></div><figcaption><b>${donemOf(a, id)}</b><small>${buildingNameOf('merkez', a, id)}, ${unitNameOf('piyade', a, id)}</small></figcaption></figure>`).join('')}</div></div>
    <div class="secimalt"><button class="btn genis" data-onay>${E.ad} ile başla</button></div>`; el.scrollTop = t; };
  ciz(); document.body.append(el); el.querySelector('[aria-checked=true]').focus();
  el.onkeydown = e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d && e.target.dataset.imp) { e.preventDefault(); sec(EMP_IDS[(EMP_IDS.indexOf(id) + d + 6) % 6]); } };
  const sec = k => { id = k; cal('ac'); ciz(); muzik(k); el.querySelector('[aria-checked=true]').focus(); };
  el.onclick = e => { const b = e.target.closest('[data-imp]'); if (b) return sec(b.dataset.imp); if (e.target.closest('[data-onay]')) send('eylem', { type: 'empire', data: { id } }, () => { el.remove(); cal('komutan'); ortamSec(); duyuru(rulerURL(id), EMPIRES[id].ad, EMPIRES[id].hukumdar, 'huk'); }); };
}
/** Ortada kısa süre beliren resimli kutlama: yeni buluş, komutan, imparatorluk. */
function duyuru(resim, baslik, alt, tur = '') { document.querySelector('.bulus')?.remove(); const d = document.createElement('div'); d.className = `bulus ${tur}`; d.innerHTML = `<i class="isin"></i>${Array.from({ length: 16 }, (_, i) => `<i class="kiv" style="--a:${i * 22.5}deg;--u:${110 + i % 3 * 34}px"></i>`).join('')}<img src="${resim}" alt=""><p>${alt}</p><h2>${baslik}</h2>`; document.body.append(d); setTimeout(() => d.remove(), 3000); }
async function refresh() { try { const v = await api('durum'); if (!G) return; const a = G.s.age; take(v); if (a !== G.s.age) theme(); if (G.ui.panel === 'rapor') loadReports(); render(); } catch (e) { if (G) toast(e.message, true); } }
async function loadWorld() { try { const w = await api('dunya'); if (G) { G.world = w.players; render(); } } catch (e) { toast(e.message, true); } }
async function loadReports() { try { const r = await api('raporlar'); if (G) { G.reports = r.reports; G.unseen = 0; render(); } } catch (e) { toast(e.message, true); } }
document.addEventListener('visibilitychange', () => { if (!document.hidden && G) refresh(); });

function open(p) {
  if (!G) return; if (G.city?.ghost) { G.city.ghost = null; renderGhost(); }
  if (G.city?.sur) { G.city.surKipi(null); renderGhost(); } if (p !== G.ui.panel) { cal(p ? 'ac' : 'kapat', { kuvvet: 0.6 }); G.ui.sure = null; }
  G.ui.panel = p; G.html.panel = null; if (p !== 'bina' && G.city) G.city.selected = null; if (p !== 'toprak' && G.city) G.city.land = null;
  if (p === 'dunya' || p === 'cag') { const { s } = G, k = R.campaignFoe(s.stage, s.imp); if (s.imp) preload([...['piyade', 'menzilli'].flatMap(c => [`birlik/${birlikKey(c, s.age, s.imp)}`, `birlik/${birlikKey(c, Math.min(9, s.stage / 5 | 0), k)}`]), `bina/${binaKey('merkez', s.age, s.imp)}`]); }
  if (p === 'dunya') loadWorld(); if (p === 'rapor') loadReports(); render();
  if (p) $('.panel h2')?.focus({ preventScroll: true });
}

function put(el, key, html) { if (G.html[key] === html) return false; G.html[key] = html; el.innerHTML = html; return true; }
function render() {
  if (!G) return; const { s, ui } = G, r = R.rates(s), cap = R.capacity(s), pop = R.population(s), phone = innerWidth < 820;
  put($('.ust'), 'top', `<button class="plaka cag" data-act="open" data-d="&quot;cag&quot;"><span class="no d">${s.age + 1}</span><span><b class="d">${AGES[s.age]}</b><small>${s.age < R.MAX_AGE ? (phone ? 'Çağ hedefleri' : donemOf(s.age, s.imp)) : 'Son çağ'}</small></span></button>
    <div class="plaka kaynak">${Object.keys(RES).map(k => `<div class="kay" data-res="${k}" style="color:var(--${k})" title="${RES[k]}: kapasite ${num(cap)}">${icon(k)}<b class="num" style="color:var(--yazi)"></b><small class="num">+${num(r[k])}<span class="uz">/sa</span></small><i></i></div>`).join('')}<div class="kay" title="Boş nüfus / toplam">${icon('nufus')}<b class="num ${pop.free ? '' : 'kotu'}">${s.test ? '∞' : pop.free}</b><small class="num">/ ${pop.max}<span class="uz"> nüfus</span></small></div></div>
    <div class="plaka ustek"><button data-act="nav" data-d="&quot;ekip&quot;" aria-label="İnşaat ekipleri: ${R.busyCrews(s)} / ${R.crews(s)} dolu" title="İnşaat ekipleri">${icon('isci')}<span><b class="num ${!s.test && R.busyCrews(s) >= R.crews(s) ? 'kotu' : ''}">${R.busyCrews(s)}/${R.crews(s)}</b><small>Ekip</small></span></button><button class="elm" data-act="nav" data-d="&quot;elmas&quot;" aria-label="Elmas" title="Elmas">${icon('elmas')}<span><b class="num">${s.test ? '∞' : num(s.elmas)}</b><small>Elmas</small></span>${now() >= s.hediye ? '<i class="rozet">!</i>' : ''}</button></div>
    <div class="plaka hesap"><b data-ham>${esc(G.me.name)}</b><button class="simge" data-act="zoom" data-d="1.25" aria-label="Yakınlaştır">${icon('arti')}</button><button class="simge" data-act="zoom" data-d="0.8" aria-label="Uzaklaştır">${icon('eksi')}</button><button class="simge" data-act="nav" data-d="&quot;ayar&quot;" aria-label="Ayarlar" title="Ayarlar">${icon('ayar')}</button></div>`);
  put($('.gezin'), 'nav', NAV.map(([k, l]) => `<button data-act="nav" data-d="&quot;${k}&quot;" aria-pressed="${ui.panel === k}">${icon(k)}${l}${k === 'rapor' && G.unseen ? `<span class="rozet">${G.unseen}</span>` : ''}</button>`).join(''));
  const jobs = s.buildings.filter(b => b.up).map(b => [buildingNameOf(b.type, R.eraOf(b.up.to), s.imp), b.up.end]); if (s.train[0]) { const t = s.train[0], u = R.parseUnit(t.unit); jobs.push([`${unitNameOf(u.cls, u.age, s.imp)} × ${t.left}`, t.next + t.each * (t.left - 1)]); }
  const a = advice(s);
  put($('.sira'), 'jobs', phone && (ui.panel || G.city?.ghost || G.city?.sur) ? '' : jobs.slice(0, 4).map(([n, e]) => `<div class="plaka is">${icon('cekic')}${n}<span class="num" data-end="${e}"></span></div>`).join('') + (a ? `<button class="plaka hedef" data-act="open" data-d="&quot;${a[1]}&quot;">${a[0]}</button>` : ''));
  const side = $('#yan'), p = ui.panel && panels[ui.panel];
  if (!p) { put(side, 'panel', ''); return clocks(); }
  const ctx = { s, ui, world: G.world, reports: G.reports, now: now(), ayarlar }, title = typeof p.title === 'function' ? p.title(ctx) : p.title;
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
  for (const e of document.querySelectorAll('[data-halka]')) e.style.strokeDashoffset = 100 - Math.max(0, Math.min(100, (t - e.dataset.halka) / (e.dataset.son - e.dataset.halka) * 100));
  for (const e of document.querySelectorAll('[data-res]')) { const v = s.res[e.dataset.res]; $('b', e).textContent = num(v); $('i', e).style.width = Math.min(100, v / cap * 100) + '%'; e.classList.toggle('dolu', v >= cap); }
}
function tick() {
  if (!G || document.hidden) return; const s = G.s, before = { b: s.buildings.map(b => b.level).join(), r: s.techs.length, u: Object.values(s.units).reduce((a, b) => a + b, 0) };
  R.advance(s, now());
  if (before.b !== s.buildings.map(b => b.level).join()) { toast('İnşaat tamamlandı.'); cal('bitti'); }
  if (s.techs.length > before.r) { const [k, a] = splitTech(s.techs.at(-1)); cal('bulus'); duyuru(techURL(k, a, s.imp), techName(k, a), 'Yeni buluş'); }
  if (Object.values(s.units).reduce((a, b) => a + b, 0) > before.u) cal('asker', { kuvvet: 0.6, ara: 4000 });
  if (!dragging) render(); else clocks();
}
let dragging = false, busy = false;
async function send(path, body, after) {
  if (busy) return; busy = true;
  try { const age = G.s.age, v = await api(path, body); if (!G) return; take(v); if (G.s.age !== age) { theme(); ceremony(); } else if (path === 'eylem') eylemSesi(body); after?.(v); render(); }
  catch (e) { toast(e.message, true); if (G && e.status === 400) refresh(); }
  finally { busy = false; }
}
const EYLEM_SES = { build: 'yerlestir', upgrade: 'insa', move: 'tasi', demolish: 'yik', research: 'arastir', train: 'egit', disband: 'kapat', hireCommander: 'komutan', hireManager: 'komutan', upgradeManager: 'para', assignManager: 'tik', setDefCommander: 'kilic1', expand: 'toprak', hizlandir: 'bitti', ekipAl: 'komutan', depoDoldur: 'para', hediye: 'para' };
function eylemSesi({ type, data }) { cal(type === 'wall' ? { kopru: 'yerlestir', cit: 'cit', sil: 'yik' }[data.tip] ?? 'sur' : EYLEM_SES[type] ?? 'tik'); if (type === 'build') setTimeout(() => cal('insa', { kuvvet: 0.7 }), 350); if (type === 'hireCommander') duyuru(`/img/portre/${['inanna', 'leon', 'alaca', 'ferro', 'nevra', 'atlas'].includes(data.id) ? G.s.imp + '-' : ''}${data.id}.webp`, commanderNameOf(data.id, G.s.imp), 'Yeni komutan', 'huk'); if (type === 'hireManager') duyuru(`/img/portre/${data.id}.webp`, MANAGERS.find(m => m.id === data.id).name, 'Yeni yönetici', 'huk'); }
function ceremony() { cal('cag'); ortamSec(); const E = ERA[G.s.age], d = document.createElement('div'); d.className = 'cagsahne'; d.innerHTML = `<p class="d">${G.s.age + 1}. çağ</p><h1>${AGES[G.s.age]}</h1><p>${donemOf(G.s.age, G.s.imp)}</p><div class="gecit">${['ev', 'merkez', 'kisla'].map(t => `<img src="${buildingURL(t, G.s.age * 3 + 1, G.s.imp)}" alt="">`).join('')}</div>`; document.body.append(d); setTimeout(() => d.remove(), 4300); open(null); }
function renderGhost() {
  const g = G.city.ghost, el = $('#yer'), w = G.city.sur;
  if (w) {
    const n = w.yol.length, b = w.tip === 'sil' ? 0 : R.surCost(w.tip, G.s.age).malzeme * n, adet = R.surSay(G.s, w.tip), blok = w.tip !== 'sil' && R.surBlock(G.s, w.tip);
    const h = `<div class="plaka yerles duvarlar"><div class="sekme">${[...SUR_TIP, 'sil'].map(t => `<button data-act="wall" data-d="&quot;${t}&quot;" aria-pressed="${t === w.tip}">${{ cit: 'Çit', sur: 'Sur', kapi: 'Kapı', kopru: 'Köprü', sil: 'Sil' }[t]}</button>`).join('')}</div><span class="num">${blok ? blok : n ? (b ? `${icon('malzeme')} <span class="${!G.s.test && b > G.s.res.malzeme ? 'kotu' : ''}">${num(b)}</span> · ${n} parça` : `${n} parça`) : `${adet}/${w.tip === 'kopru' ? R.kopruLimit(G.s) : R.surLimit(G.s)}`}</span><button class="btn" data-act="wallbitti">Bitti</button><small class="soluk">${w.tip === 'kopru' ? 'Akarsuyun bir kıyısından öbürüne sürükle.' : 'Sürükleyerek döşe.'} Haritayı iki parmakla kaydır.</small></div>`;
    if (el.innerHTML !== h && G.html.duvar !== h) { el.innerHTML = h; G.html.duvar = h; } return;
  }
  if (G.html.duvar) { G.html.duvar = null; el.innerHTML = ''; }
  if (!g) { el.innerHTML = ''; return; }
  const ok = G.city.ghostOk(); if (!el.firstChild) { el.innerHTML = `<div class="plaka yerles"><span></span><button class="btn" data-act="confirm"></button><button class="btn ikincil" data-act="cancel">Vazgeç</button></div>`; $('.btn', el).textContent = g.id ? 'Buraya taşı' : 'Buraya kur'; }
  $('span', el).textContent = ok ? 'Yerini seç' : 'Buraya sığmıyor'; $('.btn', el).disabled = !ok;
}
async function surDose(yol) { const w = G.city.sur, tip = w.tip, blok = tip !== 'sil' && R.surBlock(G.s, tip); if (blok) { w.yol = []; renderGhost(); return toast(blok, true); } await send('eylem', { type: 'wall', data: { tip, yer: yol } }); if (G?.city.sur) { G.city.sur.yol = []; renderGhost(); } }
function ghost(type, id) { open(null); if (G.city.startGhost(type, id)) renderGhost(); else toast('Boş yer kalmadı. Önce yeni toprak aç.', true); }

const CLICK = {
  open: d => open(d), nav: d => open(G.ui.panel === d ? null : d), zoom: d => G.city.zoomBy(d),
  do: d => send('eylem', d), place: t => ghost(t), move: id => ghost(G.s.buildings.find(b => b.id === id).type, id),
  confirm() { const g = G.city.ghost; if (!g || !G.city.ghostOk()) return; send('eylem', g.id ? { type: 'move', data: { id: g.id, x: g.x, y: g.y } } : { type: 'build', data: { type: g.type, x: g.x, y: g.y } }, () => { G.city.ghost = null; renderGhost(); }); },
  land(b) { G.ui.land = b; open('toprak'); G.city.showLand(b); },
  expand(b) { send('eylem', { type: 'expand', data: { b } }, () => { open(null); toast('Yeni toprak açıldı.'); }); },
  cancel() { cal('kapat', { kuvvet: 0.6 }); G.city.ghost = null; renderGhost(); },
  wall(t) { if (G.ui.panel) open(null); if (!G.city.sur && G.city.zoom < 0.8) G.city.zoomBy(0.95 / G.city.zoom); G.city.surKipi(t); renderGhost(); },
  wallbitti() { G.city.surKipi(null); renderGhost(); },
  ayar([a, v]) { ayarla(a, v); if (a === 'dil') dilDegis(); },
  test(v) { window.YEREL.testYap(v); refresh(); },
  async satinal(p) { try { location.href = (await api('satinal', { paket: p })).url; } catch (e) { toast(e.message, true); } },
  hiz(h) { window.YEREL.hizYap(h); refresh(); },
  sesdene() { cal('zafer'); },
  bastan() { if (G.ui.sure !== 'bastan') G.ui.sure = 'bastan'; else { window.YEREL.bastan(); location.reload(); } },
  demolish(id) { if (G.ui.sure !== id) G.ui.sure = id; else { G.ui.sure = null; send('eylem', { type: 'demolish', data: { id } }, () => open(null)); } },
  disband(k) { if (G.ui.sure !== k) G.ui.sure = k; else { G.ui.sure = null; send('eylem', { type: 'disband', data: { unit: k, n: G.s.units[k] } }); } },
  tech(k) { G.ui.tech = k; }, techAge(a) { G.ui.techAge = a; }, unitAge(a) { G.ui.unitAge = a; }, staff(k) { G.ui.staff = k; }, world(k) { G.ui.world = k; }, target(id) { G.ui.target = id; },
  campaign() { send('sefer', { army: armyOf(G.s, G.ui), commander: commanderOf(G.s, G.ui)?.id ?? null }, v => { G.ui.army = {}; playBattle(v.battle); }); },
  attack() { send('saldiri', { target: G.ui.target, army: armyOf(G.s, G.ui), commander: commanderOf(G.s, G.ui)?.id ?? null }, v => { G.ui.army = {}; playBattle(v.battle, loadWorld); }); },
  replay(id) { const r = G.reports.find(r => r.id === id); if (r) playBattle(r); },
  async logout() { try { await api('cikis', {}); leave(); } catch (e) { toast(e.message, true); } },
};
app.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (!b || b.disabled || !G) return; if (!['open', 'nav', 'do', 'wall', 'sesdene', 'cancel', 'confirm', 'expand'].includes(b.dataset.act)) cal('tik', { kuvvet: 0.6 }); CLICK[b.dataset.act](b.dataset.d === undefined ? undefined : JSON.parse(b.dataset.d)); if (G) render(); });
app.addEventListener('input', e => { const d = e.target.dataset; if (!G) return; if (d.ayar) { ayarla(d.ayar, e.target.value / 100); e.target.nextElementSibling.textContent = e.target.value; return; } if (d.train) { const n = parseInt(e.target.value, 10); if (n > 0) { G.ui.train[d.train] = Math.min(100, n); render(); } } if (d.army) { G.ui.army[d.army] = +e.target.value; e.target.closest('.birlik').querySelector('b').textContent = `${e.target.value} / ${G.s.units[d.army] ?? 0}`; if (!dragging) render(); } });
app.addEventListener('change', e => { const d = e.target.dataset; if (!G) return; if (d.ayar) { cal('para', { kuvvet: 0.6 }); return; } if ('commander' in d) G.ui.commander = e.target.value; if (d.assign) send('eylem', { type: 'assignManager', data: { id: d.assign, building: e.target.value ? +e.target.value : null } }); if (d.train) e.target.value = G.ui.train[d.train] ?? 5; render(); });
// Kaydırıcı sürüklenirken veya açılır liste açıkken paneli yeniden çizme.
app.addEventListener('pointerdown', e => { if (e.target.type === 'range') dragging = true; });
addEventListener('pointerup', () => { if (dragging) { dragging = false; render(); } }); addEventListener('pointercancel', () => { dragging = false; });
app.addEventListener('focusin', e => { if (e.target.tagName === 'SELECT') dragging = true; }); app.addEventListener('focusout', e => { if (e.target.tagName === 'SELECT') dragging = false; });
addEventListener('keydown', e => { if (e.key !== 'Escape' || !G || $('.savas')) return; if (G.city.sur) CLICK.wallbitti(); else if (G.city.ghost) CLICK.cancel(); else open(null); });

function dilDegis() { dilKur(); if (G) { G.html = {}; render(); } }
dilKur();
api('durum').then(enter, e => { showLogin(); if (e.status !== 401) toast(e.message, true); });
