import { AGES, BUILDINGS, CLASSES, RES, TECH_SLOTS, COMMANDERS, MANAGERS, ABILITIES, techName } from '/shared/data.js';
import { EMPIRES, buildingNameOf, unitNameOf, unitWeaponOf, unitKilikOf, commanderNameOf, donemOf } from '/shared/imparatorluk.js';
import * as R from '/shared/rules.js';
import { BOLGELER, TURLER, bolgeYeri } from '/shared/harita.js';
import { PAKETLER } from '/shared/magaza.js';
import { ERA, buildingURL, unitURL, portraitURL, rulerURL } from './art.js';
import { ayar } from './ayar.js';

export const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const P = new Set(['gida', 'malzeme', 'altin', 'bilgi', 'nufus']);
const S = {
  insa: '<path d="M14 6l4 4M4 20l9-9M12 4l8 8 2-2-8-8Z"/>', arastirma: '<path d="M9 3h6M10 3v6L4 19a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3L14 9V3M7 15h10"/>', ordu: '<path d="M4 4l11 11M13 17l4-4M15 15l5 5M20 4L9 15M7 13l4 4M9 15l-5 5"/>',
  kadro: '<path d="M4 9l4 4 4-8 4 8 4-4-2 11H6Z"/>', dunya: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 4 6 4 9s-1 6-4 9c-3-3-4-6-4-9s1-6 4-9"/>', rapor: '<path d="M5 3h10l4 4v14H5ZM8 11h8M8 15h8"/>',
  ayar: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.2"/><circle cx="9" cy="17" r="2.2"/>', duvar: '<path d="M3 20V8h3v2h3V8h3v2h3V8h3v2h3v10ZM3 14h18M9 14v6M15 14v6"/>',
  elmas: '<path d="M6 4h12l4 6-10 11L2 10ZM2 10h20M9 4l-2 6 5 11 5-11-2-6"/>', isci: '<path d="M4 16v-1a8 8 0 0 1 16 0v1M2 16h20v3.5H2ZM9.5 7.5V13M14.5 7.5V13M9.5 5h5"/>', hizli: '<path d="M13 2L4 14h7l-1 8 10-13h-7Z"/>', hediye: '<path d="M4 11h16v9H4ZM3 7h18v4H3ZM12 7v13M12 7c-5 0-5-5-2-5 2 0 2 3 2 5 0-2 0-5 2-5 3 0 3 5-2 5"/>',
  kapat: '<path d="M5 5l14 14M19 5L5 19"/>', cikis: '<path d="M10 4H4v16h6M9 12h12M17 8l4 4-4 4"/>', arti: '<path d="M12 4v16M4 12h16"/>', eksi: '<path d="M4 12h16"/>', tik: '<path d="M4 13l5 5L20 6"/>', bos: '<circle cx="12" cy="12" r="8"/>', kalkan: '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6Z"/>', cekic: '<path d="M13 9L4 18l3 3 9-9M11 6l3-3 7 7-3 3Z"/>',
  tarim: '<path d="M12 21V9c-4 0-6-2-6-6 4 0 6 2 6 6 0-4 2-6 6-6 0 4-2 6-6 6M5 21h14"/>', uretim: '<path d="M13 9L4 18l3 3 9-9M11 6l3-3 7 7-3 3Z"/>', silah: '<path d="M19 3l2 2-12 12-3-3ZM5 13l6 6M8 16l-5 5"/>', ticaret: '<path d="M4 8h14l-4-4M20 16H6l4 4"/>', zirh: '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6Z"/>', bilim: '<circle cx="12" cy="12" r="2"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
};
export const icon = k => P.has(k) ? `<img class="ic" src="/img/${k}.webp" alt="">` : `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${S[k]}</svg>`;

const yerel = () => ayar.dil === 'en' ? 'en-GB' : 'tr-TR';
export function num(v) {
  v = Math.floor(v); if (v < 10000) return v.toLocaleString(yerel());
  const en = ayar.dil === 'en', [d, u] = v < 1e6 ? [1e3, en ? 'K' : ' B'] : v < 1e9 ? [1e6, en ? 'M' : ' Mn'] : [1e9, en ? 'B' : ' Mr'], x = v / d;
  return (Math.floor(x * (x < 100 ? 10 : 1)) / (x < 100 ? 10 : 1)).toLocaleString(yerel()) + u;
}
export function dur(ms) {
  const s = Math.max(0, Math.ceil(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
  if (ayar.dil === 'en') return h >= 24 ? `${Math.floor(h / 24)}d ${h % 24}h` : h ? `${h}h ${m}m` : m ? `${m}m ${s % 60}s` : `${s}s`;
  return h >= 24 ? `${Math.floor(h / 24)} gün ${h % 24} sa` : h ? `${h} sa ${m} dk` : m ? `${m} dk ${s % 60} sn` : `${s} sn`;
}
const attrs = (a, d) => `data-act="${a}"${d === undefined ? '' : ` data-d="${esc(JSON.stringify(d))}"`}`;
export const btn = (label, act, data, { cls = '', off = false } = {}) => `<button class="btn ${cls}" ${attrs(act, data)} ${off ? 'disabled' : ''}>${label}</button>`;
const cost = (s, c) => `<div class="ucret">${Object.entries(c).map(([r, v]) => `<span class="num ${!s.test && s.res[r] < v ? 'yok' : ''}" title="${RES[r]}">${icon(r)} ${num(v)}</span>`).join('')}</div>`;
/** Elmas bedeli; deneme kipinde bedava. */
const elmas = n => `<span class="elm num">${icon('elmas')}${R_TEST ? '0' : num(n)}</span>`;
let R_TEST = false;
export const testKipi = v => { R_TEST = v; };
/** Süren bir işin hızlandırma düğmeleri. */
const hizlandir = (s, tur, id, now) => { const ms = R.kalanIs(s, tur, id, now), yari = R.yariUcreti(ms), bit = R.bitirUcreti(ms); return ms > 0 ? `<div class="dugme">${btn(`Hemen bitir ${elmas(bit)}`, 'do', { type: 'hizlandir', data: { tur, id } }, { cls: 'elmasli', off: !R.elmasVar(s, bit) })}${bit > 1 ? btn(`Yarıya indir ${elmas(yari)}`, 'do', { type: 'hizlandir', data: { tur, id, yari: true } }, { cls: 'ikincil', off: !R.elmasVar(s, yari) }) : ''}${R.elmasVar(s, yari) ? '' : btn('Elmas al', 'open', 'elmas', { cls: 'ikincil' })}</div>` : ''; };
const left = end => `<span class="num" data-end="${end}"></span>`;
const bar = (a, b) => `<div class="cubuk"><i data-from="${a}" data-to="${b}"></i></div>`;
const tabs = (cur, act, list) => `<div class="sekme">${list.map(([k, l]) => `<button ${attrs(act, k)} aria-pressed="${k === cur}">${l}</button>`).join('')}</div>`;
const bg = age => `style="--zemin:${ERA[age].ground[0]}"`;
const why = t => t ? `<p class="neden">${t}</p>` : '';
const bText = (type, level) => {
  if (type === 'ev' || type === 'merkez') return ['Nüfus', R.housing(type, level)];
  if (type === 'depo') return ['Kapasite', num(R.storeOf(level))];
  if (['gida', 'malzeme', 'altin', 'arastirma'].includes(type)) return ['Saatlik üretim', num(R.buildingRate(type, level))];
  if (type === 'kisla') return ['Eğitim hızı', level ? `%${90 + 10 * level}` : '0'];
  if (type === 'komuta') return ['Ordu gücü', `+%${level}`];
  if (type === 'sosyal') return ['Halkın mutluluğu', `+%${(R.mutlulukOf(level) * 100).toLocaleString(yerel(), { maximumFractionDigits: 1 })}`];
  return ['Savunma gücü', level ? num(R.stackPower([{ n: 4, atk: 26 * 1.16 ** (level - 1), hp: 160 * 1.16 ** (level - 1) }])) : '0'];
};

const yuzde = v => `%${Math.round(v * 100)}`;
/** Şehre en yakın açılabilir bölge. */
const nearLand = s => { const m = R.centre(s); return R.openLand(s).sort((a, b) => { const u = k => { const [x, y] = bolgeYeri(k); return Math.hypot(x + 3 - m.x, y + 3 - m.y); }; return u(a) - u(b); })[0]; };
const landCard = s => { const b = nearLand(s), no = R.landBlock(s); return b === undefined ? '' : `<div class="detay"><h3>Toprak <span class="soluk num">${s.toprak.length}/${R.landLimit(s)}</span></h3><p class="kucuk soluk">Karanlık bölgeleri aç: şehrin büyür, üretimin artar.</p>${no ? why(no) : cost(s, R.landCost(s)) + `<div class="dugme">${btn('Haritada göster', 'land', b, { cls: 'ikincil' })}</div>`}</div>`; };
const sartlar = (s, l) => l.length ? `<ul class="sart">${l.map(g => `<li class="${g.ok ? 'iyi' : ''}">${icon(g.ok ? 'tik' : 'bos')}<span>${g.tur === 'tek' ? techName(g.slot, g.age) : `${buildingNameOf(g.bina, R.eraOf(g.n), s.imp)} · ${g.n}. seviye`}</span></li>`).join('')}</ul>` : '';
const surAdi = (tip, age) => ({ cit: ['Çalı Çit', 'Örme Çit', 'Ahşap Çit', 'Kazıklı Çit', 'Beyaz Çit', 'Demir Parmaklık', 'Tel Örgü', 'Işın Çit', 'Koloni Çiti', 'Yıldız Çiti'], sur: ['Kazık Duvar', 'Kerpiç Sur', 'Taş Sur', 'Kale Suru', 'Tabya Duvarı', 'Tuğla Duvar', 'Beton Duvar', 'Enerji Duvarı', 'Koloni Duvarı', 'Yıldız Kalkanı'], kapi: Array(10).fill('Kapı'), kopru: ['Kütük Köprü', 'Kalas Köprü', 'Taş Kemer Köprü', 'Kale Köprüsü', 'Kemerli Taş Köprü', 'Demir Köprü', 'Asma Köprü', 'Işıklı Köprü', 'Koloni Köprüsü', 'Işın Köprüsü'] })[tip][age];
export const SUR_TIP = ['cit', 'sur', 'kapi', 'kopru'];
const surCard = s => { const n = R.surSay(s, 'sur'), g = R.gecitler(s); return `<div class="detay"><h3>Çit, sur ve köprü <span class="soluk num">${n}/${R.surLimit(s)}</span></h3><p class="kucuk soluk">Parmağınla sürükleyerek döşe. Surlar savunan askerlerini güçlendirir: şu an <b class="num">+%${Math.round(R.surBonus(s) * 100)}</b> dayanıklılık. Köprü akarsuyun üstüne kurulur; iki kıyıyı birleştiren her köprü altın üretimini artırır${g ? `: şu an <b class="num">+%${Math.round(R.gecitBonus(s) * 100)}</b>` : ''}.</p><div class="surlar">${SUR_TIP.map(t => `<button ${attrs('wall', t)}><img src="/img/sur/${t === 'cit' ? 'cx' : t === 'sur' ? 'sx' : t === 'kopru' ? 'kopx' : 'kx'}${s.age}.webp" alt=""><b>${surAdi(t, s.age)}</b>${cost(s, R.surCost(t, s.age))}</button>`).join('')}</div>${why(R.surBlock(s, 'sur') && `Sur ve kapı için: ${R.surBlock(s, 'sur')}`)}</div>`; };
/** Ekiplerin doluluğu: her ekip bir baret, dolu olanlar renkli. */
const ekipCubugu = s => { const dolu = R.busyCrews(s), n = R.crews(s); return `<div class="ekipler"><span>${Array.from({ length: Math.min(12, Math.max(n, dolu)) }, (_, i) => `<i class="${i < dolu ? 'dolu' : ''}">${icon('isci')}</i>`).join('')}</span><b class="num">${dolu} / ${n} dolu</b><small class="soluk">${s.test ? 'Denemede sınır yok' : n > dolu ? `${n - dolu} ekip boşta` : 'Bütün ekipler çalışıyor'}</small></div>`; };
export const panels = {
  toprak: { title: ({ ui }) => TURLER[BOLGELER[ui.land]]?.ad ?? 'Toprak', body({ s, ui }) {
    if (R.owns(s, ui.land)) return '<p>Bu toprak artık senin.</p>'; const t = TURLER[BOLGELER[ui.land]], no = R.landBlock(s), all = R.landBonus(s), k = Object.keys(all).filter(r => all[r]);
    return `<p class="soluk">Burayı açınca karanlık kalkar ve üstüne bina kurabilirsin.</p><dl><dt>Kalıcı katkı</dt><dd class="num iyi">${RES[t.res]} üretimi +${yuzde(R.LAND_BONUS)}</dd><dt>Açılan toprak</dt><dd class="num">${s.toprak.length} / ${R.landLimit(s)}</dd>${k.length ? `<dt>Topraklardan gelen</dt><dd class="num">${k.map(r => `${RES[r]} +${yuzde(all[r])}`).join(', ')}</dd>` : ''}</dl><div class="detay">${cost(s, R.landCost(s))}<div class="dugme">${btn('Toprağı aç', 'expand', ui.land, { off: !!no || !R.canPay(s, R.landCost(s)) })}</div>${why(no)}</div>`;
  } },
  insa: { title: 'İnşa', body({ s }) {
    return `${ekipCubugu(s)}${landCard(s)}${surCard(s)}<div>` + Object.entries(BUILDINGS).filter(([t]) => t !== 'merkez').map(([t, b]) => {
      const have = s.buildings.filter(x => x.type === t).length, max = R.limit(t, s.age), to = R.startLevel(s), c = R.buildCost(t, to), pop = R.workers(t, to), no = R.buildBlock(s, t), ger = R.gerekler(s, t, to);
      return `<div class="satir" ${bg(s.age)}><img src="${buildingURL(t, to, s.imp)}" alt=""><div><h3>${buildingNameOf(t, s.age, s.imp)} <span class="soluk num">${have}/${max}</span></h3><p class="kucuk soluk">${b.desc}</p>${have < max && ger.some(g => !g.ok) ? `<p class="kucuk">Gerekenler</p>${sartlar(s, ger)}` : ''}${cost(s, c)}<div class="dugme">${btn('Yerleştir', 'place', t, { off: !!no || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.buildTime(s, t, to))}${pop ? ` · ${pop} işçi` : ''}</span></div>${have >= max || ger.every(g => g.ok) ? why(no) : ''}</div></div>`; }).join('') + '</div>';
  } },
  ekip: { title: 'İnşaat ekipleri', body({ s, now }) {
    const isler = s.buildings.filter(b => b.up).sort((a, b) => a.up.end - b.up.end), n = Math.max(R.crews(s), isler.length), u = R.ekipUcreti(s);
    return ekipCubugu(s) + Array.from({ length: n }, (_, i) => { const b = isler[i]; return b ? `<div class="detay ekipis"><img src="${buildingURL(b.type, b.up.to, s.imp)}" alt=""><div><h3>${i + 1}. ekip</h3><p>${R.buildingName({ type: b.type, level: b.up.to }, s.imp)} <span class="soluk">${b.level ? `${b.up.to}. seviyeye çıkarılıyor` : 'kuruluyor'}</span></p>${left(b.up.end)}${bar(b.up.start, b.up.end)}${hizlandir(s, 'bina', b.id, now)}</div></div>` : `<div class="detay ekipis bos">${icon('isci')}<div><h3>${i + 1}. ekip</h3><p class="iyi">Boşta, iş bekliyor</p><div class="dugme">${btn('Bina kur', 'open', 'insa', { cls: 'ikincil' })}</div></div></div>`; }).join('')
      + `<div class="detay"><h3>Yeni ekip</h3>${u ? `<p class="kucuk soluk">Kalıcıdır: aynı anda bir inşaat daha yürütürsün.</p><div class="dugme">${btn(`Ekip tut ${elmas(u)}`, 'do', { type: 'ekipAl' }, { cls: 'elmasli', off: !R.elmasVar(s, u) })}${R.elmasVar(s, u) ? '' : btn('Elmas al', 'open', 'elmas', { cls: 'ikincil' })}</div>` : '<p class="soluk">En çok ekip sayısına ulaştın.</p>'}</div>`;
  } },
  elmas: { title: 'Elmas', body({ s, now, ayarlar }) {
    const hazir = now >= s.hediye, cap = R.capacity(s);
    return `<div class="elmasbas">${icon('elmas')}<b class="d num">${s.test ? 'Sınırsız' : num(s.elmas)}</b></div><p class="soluk">Elmasla inşaat, araştırma ve eğitimi hızlandırır, yeni ekip tutar, depolarını doldurursun. Hiçbir bina elmas üretmez.</p>
      <div class="detay"><h3>${icon('hediye')} Hediye</h3><p class="kucuk soluk">İki günde bir ${R.HEDIYE} elmas. Çağ atlayınca ${R.CAG_ELMASI}, düşman kalesini alınca ${R.KALE_ELMASI} elmas daha.</p><div class="dugme">${hazir ? btn(`Hediyeyi al ${elmas(R.HEDIYE)}`, 'do', { type: 'hediye' }, { cls: 'elmasli' }) : `<span>Sıradaki hediye: ${left(s.hediye)}</span>`}</div></div>
      <div class="detay"><h3>Depoları doldur</h3><div class="dolum">${Object.keys(RES).map(r => { const u = R.doldurUcreti(s, r); return `<div>${icon(r)}<span><b>${RES[r]}</b><small class="num soluk">${num(s.res[r])} / ${num(cap)}</small></span>${u ? btn(elmas(u), 'do', { type: 'depoDoldur', data: { res: r } }, { cls: 'elmasli', off: !R.elmasVar(s, u) }) : '<span class="iyi kucuk">Dolu</span>'}</div>`; }).join('')}</div></div>
      <div class="detay"><h3>İnşaat ekibi</h3><p class="kucuk soluk num">${R.busyCrews(s)} / ${R.crews(s)} dolu</p><div class="dugme">${btn('Ekipleri gör', 'open', 'ekip', { cls: 'ikincil' })}</div></div>
      <div class="detay"><h3>Elmas satın al</h3><div class="paketler">${PAKETLER.map(p => `<button ${attrs('satinal', p.id)} ${ayarlar?.odeme ? '' : 'disabled'}>${icon('elmas')}<b class="num">${num(p.elmas)}</b><small>${ayarlar?.odeme ? 'Satın al' : 'Yakında'}</small></button>`).join('')}</div>${ayarlar?.odeme ? '<p class="neden">Ödeme, güvenli ödeme sayfasında yapılır.</p>' : why('Satın alma henüz açılmadı; kimseden ücret alınmaz.')}</div>`;
  } },
  bina: { title: ({ s, ui }) => { const b = s.buildings.find(b => b.id === ui.building); return b ? R.buildingName({ type: b.type, level: b.level || b.up.to }, s.imp) : 'Bina'; }, body({ s, ui, now }) {
    const b = s.buildings.find(b => b.id === ui.building); if (!b) return '<p>Bu bina artık yok.</p>';
    const B = BUILDINGS[b.type], [lab, val] = bText(b.type, b.level), nx = bText(b.type, b.up?.to ?? b.level + 1)[1], block = R.upgradeBlock(s, b), top = b.level >= R.maxLevel(s.age), c = R.upgradeCost(b.type, b.level), man = s.managers.find(m => m.b === b.id), ger = R.gerekler(s, b.type, b.level + 1);
    const go = { arastirma: ['Teknoloji ağacı', 'arastirma'], kisla: ['Asker eğit', 'ordu'], komuta: ['Komutanlar', 'kadro'], merkez: ['Çağ hedefleri', 'cag'] }[b.type];
    const newEra = b.level && R.eraOf(b.level + 1) > R.eraOf(b.level);
    return `<div class="buyuk" ${bg(R.eraOf(b.level || b.up.to))}><img src="${buildingURL(b.type, b.level || b.up.to, s.imp)}" alt=""></div><p class="soluk">${B.desc}</p>
      <dl><dt>Seviye</dt><dd class="num">${b.level || 'Kuruluyor'}</dd><dt>${lab}</dt><dd class="num">${val}${top ? '' : ` <span class="iyi">→ ${nx}</span>`}</dd>${R.ASSIGNABLE.has(b.type) ? `<dt>Yönetici</dt><dd>${man ? MANAGERS.find(m => m.id === man.id).name + ` (+%${Math.round(R.managerBonus(man, b.type) * 100)})` : 'Yok'}</dd>` : ''}</dl>
      ${b.up ? `<div class="detay"><b>${b.level ? 'Yükseltiliyor' : 'Kuruluyor'}</b> · ${left(b.up.end)}${bar(b.up.start, b.up.end)}${hizlandir(s, 'bina', b.id, now)}</div>` : top ? why(block) : `<div class="detay"><h3>${newEra ? `${buildingNameOf(b.type, R.eraOf(b.level + 1), s.imp)} olarak yenile` : `${b.level + 1}. seviye`}</h3>${ger.length ? `<p class="kucuk soluk">Gerekenler</p>${sartlar(s, ger)}` : ''}${cost(s, c)}<div class="dugme">${btn('Yükselt', 'do', { type: 'upgrade', data: { id: b.id } }, { off: !!block || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.upgradeTime(s, b.type, b.level))}</span></div>${ger.every(g => g.ok) ? why(block) : ''}</div>`}
      <div class="dugme">${go ? btn(go[0], 'open', go[1], { cls: 'ikincil' }) : ''}${btn('Taşı', 'move', b.id, { cls: 'ikincil' })}${b.type === 'merkez' ? '' : btn(ui.sure === b.id ? 'Eminim, yık' : 'Yık', 'demolish', b.id, { cls: 'tehlike', off: !!b.up || !R.canPay(s, R.demolishCost(b)) })}</div>${b.type === 'merkez' || b.up ? '' : `<p class="neden">Yıkım bedeli ${icon('altin')} <span class="num">${num(R.demolishCost(b).altin)}</span>. Harcadığın malzeme geri gelmez; yükseltmek her zaman daha ucuzdur.</p>`}`;
  } },
  cag: { title: ({ s }) => AGES[s.age], body({ s }) {
    const a = R.ageUp(s); if (!a) return `<p>Galaksi Çağı'na ulaştın. Artık bütün yıldızlar senin!</p>`;
    const E = EMPIRES[s.imp], yeni = s.age + 1, tamam = a.sart.filter(x => x.ok).length, g = s.stage - s.age * 5, git = x => x.tur === 'tek' ? 'arastirma' : x.tur === 'sefer' ? 'dunya' : 'insa';
    const ad = x => x.tur === 'tek' ? [`Araştır: ${techName(x.slot, s.age)}`, ''] : x.tur === 'sefer' ? [`${AGES[s.age]} seferinde ${x.n} zafer`, `${x.var}/${x.n}`] : [`${buildingNameOf(x.bina, R.eraOf(x.n), s.imp)} ${x.n}. seviye`, `${Math.max(0, ...s.buildings.filter(b => b.type === x.bina).map(b => b.level))}/${x.n}`];
    const img = x => x.tur === 'tek' ? techURL(x.slot, s.age, s.imp) : x.tur === 'sefer' ? unitURL('piyade', s.age, s.imp) : buildingURL(x.bina, x.n, s.imp);
    return `${E ? `<div class="donem"><img class="yuz" src="${rulerURL(s.imp)}" alt=""><div><h3>${E.ad}</h3><p class="kucuk soluk">${E.hukumdar} · ${donemOf(s.age, s.imp)}</p><p class="kucuk">${E.ozet.join(' · ')}</p><p class="kucuk ${E.altin === s.age ? 'iyi' : 'soluk'}">${E.altin === s.age ? 'Altın çağındasın: üstünlüklerin iki katı!' : `Altın çağı: ${AGES[E.altin]} (üstünlükler iki katı)`}</p></div></div>` : ''}
      <div class="gecit" ${bg(yeni)}>${['merkez', 'ev', 'kisla'].map(t => `<img src="${buildingURL(t, yeni * 3 + 1, s.imp)}" alt="">`).join('')}<img src="${unitURL('piyade', yeni, s.imp)}" alt=""><span><b class="d">${AGES[yeni]}</b><small>${donemOf(yeni, s.imp)}</small></span></div>
      <p class="soluk">Sıradaki: <b>${AGES[yeni]}</b>. Yeni binalar, silahlar, birlikler, bir komutan ve bir yönetici açılır; ${R.LAND_PER_AGE} yeni toprak açabilirsin.</p>
      <div class="detay"><h3>Gerekenler <span class="soluk num">${tamam}/${a.sart.length}</span></h3><div class="cubuk"><i style="width:${tamam / a.sart.length * 100}%"></i></div><div class="onsart">${a.sart.map(x => { const [n, d] = ad(x); return `<button class="${x.ok ? 'tam' : ''}" ${attrs('open', git(x))}><img src="${img(x)}" alt=""><span>${n}${d ? ` <small class="soluk num">${d}</small>` : ''}</span>${icon(x.ok ? 'tik' : 'bos')}</button>`; }).join('')}</div></div>
      <div class="detay"><h3>Çağ atlama bedeli</h3>${cost(s, a.cost)}<div class="dugme">${btn(`${AGES[yeni]}'${/[eiöü][^aıou]*$/.test(AGES[yeni]) ? 'ne' : 'na'} geç`, 'do', { type: 'ageUp' }, { off: !a.ready || !R.canPay(s, a.cost), cls: 'genis' })}</div></div>
      <ol class="liste kucuk">${AGES.map((n, i) => `<li class="${i <= s.age ? 'iyi' : ''}">${icon(i <= s.age ? 'tik' : 'bos')} <span>${n} <span class="soluk">· ${donemOf(i, s.imp)}</span></span></li>`).join('')}</ol>`;
  } },
  arastirma: { title: 'Araştırma merkezi', wide: true, body({ s, ui, now }) {
    const age = Math.min(ui.techAge ?? s.age, s.age), sel = ui.tech ?? 'tarim', lab = s.buildings.some(b => b.type === 'arastirma' && b.level), T = TECH_SLOTS[sel], known = R.hasTech(s, sel, age), open = T.req.every(r => R.hasTech(s, r, age)), id = sel + age, run = s.research;
    const ctr = k => [12.5 + TECH_SLOTS[k].col * 25, 16.67 + TECH_SLOTS[k].row * 33.33], [rs, ra] = run ? splitTech(run.id) : [];
    const lines = Object.entries(TECH_SLOTS).flatMap(([k, t]) => t.req.map(r => { const [a, b] = ctr(r), [c, d] = ctr(k), m = (a + c) / 2, p = `d="M${a} ${b}H${m}V${d}H${c}"`, ok = R.hasTech(s, r, age); return `<path vector-effect="non-scaling-stroke" class="${ok ? 'tamam' : ''}" ${p}/>${ok ? `<path vector-effect="non-scaling-stroke" class="akis" ${p}/>` : ''}`; })).join('');
    const no = !lab ? 'Önce şehirde araştırma merkezi kur.' : !open ? `Önce ${T.req.map(r => techName(r, age)).join(', ')} gerekiyor.` : run ? 'Bir araştırma sürüyor.' : '', c = R.techCost(sel, age), bil = s.techs.filter(t => +t.match(/\d+$/)[0] === age).length;
    const acar = Object.keys(BUILDINGS).filter(t => R.techFor(t, age * 3 + 1)?.slot === sel);
    return `<div class="sekme">${AGES.slice(0, s.age + 1).map((n, i) => `<button ${attrs('techAge', i)} aria-pressed="${i === age}">${n}</button>`).join('')}</div>
      <div class="lab ${run ? 'calisiyor' : ''}" style="background-image:linear-gradient(#10151bcc,#10151b66 45%,#10151bdd),url(/img/doga/savas${s.age}.webp)">
        <i class="parilti"></i>${Array.from({ length: 14 }, (_, i) => `<i class="zerre" style="left:${(i * 37 + 9) % 100}%;animation-delay:${-i * 0.7}s;animation-duration:${4 + i % 5}s"></i>`).join('')}
        <img class="yapi" src="${buildingURL('arastirma', s.age * 3 + 2, s.imp)}" alt="">
        ${run ? `<div class="halka"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="45"/><circle class="dolan" cx="50" cy="50" r="45" pathLength="100" data-halka="${run.start}" data-son="${run.end}"/></svg><img src="${techURL(rs, ra, s.imp)}" alt=""></div>` : ''}
        <div class="labyazi">${run ? `<small>Araştırılıyor</small><b class="d">${techName(rs, ra)}</b>${left(run.end)}` : `<small>${donemOf(age, s.imp)}</small><b class="d">${bil} / 6 buluş</b><span>${lab ? 'Laboratuvar hazır' : 'Araştırma merkezi yok'}</span>`}</div></div>
      <div class="agac"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${lines}</svg>${Object.entries(TECH_SLOTS).map(([k, t]) => `<button class="tek ${R.hasTech(s, k, age) ? 'biliniyor' : run?.id === k + age ? 'suruyor' : t.req.every(r => R.hasTech(s, r, age)) ? 'acik' : 'kapali'}" style="grid-column:${t.col + 1};grid-row:${t.row + 1}" ${attrs('tech', k)} aria-pressed="${k === sel}"><img src="${techURL(k, age, s.imp)}" alt="">${R.hasTech(s, k, age) ? `<i class="muhur">${icon('tik')}</i>` : ''}<span>${techName(k, age)}</span></button>`).join('')}</div>
      <div class="detay tekdetay"><img src="${techURL(sel, age, s.imp)}" alt=""><div><h3>${techName(sel, age)}</h3><p class="soluk">${T.fx.replace('menzilli birlik', unitNameOf('menzilli', age, s.imp)).replace('hızlı birlik', unitNameOf('hizli', age, s.imp)).replace('ağır birlik', unitNameOf('agir', age, s.imp))}</p>${acar.length ? `<p class="kucuk">Açtığı bina: <b>${acar.map(t => buildingNameOf(t, age, s.imp)).join(', ')}</b></p>` : ''}
      ${known ? '<p class="iyi"><b>Biliniyor</b></p>' : run?.id === id ? `${bar(run.start, run.end)}${hizlandir(s, 'arastirma', null, now)}` : `${cost(s, c)}<div class="dugme">${btn('Araştır', 'do', { type: 'research', data: { slot: sel, age } }, { off: !!no || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.techTime(s, sel, age))}</span></div>${why(no)}`}</div></div>`;
  } },
  ordu: { title: ({ s }) => `${EMPIRES[s.imp]?.kisa ?? ''} ordusu`.trim(), body({ s, ui, now }) {
    const age = Math.min(ui.unitAge ?? s.age, s.age), pop = R.population(s), hall = s.buildings.some(b => b.type === 'kisla' && b.level), q = s.train, all = R.stacksOf(s, s.units);
    return `<dl><dt>Ordu gücü</dt><dd class="num">${num(R.stackPower(all))}</dd><dt>Boş nüfus</dt><dd class="num">${s.test ? '∞' : pop.free} / ${pop.max}</dd></dl>
      ${q.length ? `<div class="detay"><h3>Eğitim sırası</h3><ul class="liste">${q.map((t, i) => { const u = R.parseUnit(t.unit); return `<li>${unitNameOf(u.cls, u.age, s.imp)} × ${t.left}${i ? '' : ` · sıradaki ${left(t.next)}`}</li>`; }).join('')}</ul>${hizlandir(s, 'egitim', null, now)}</div>` : ''}
      ${all.length ? `<h3>Askerlerin</h3><div class="ordu">${Object.entries(s.units).map(([k, n]) => { const u = R.parseUnit(k); return `<div><img src="${unitURL(u.cls, u.age, s.imp)}" alt=""><b class="num">${n}</b> ${unitNameOf(u.cls, u.age, s.imp)}<br>${btn(ui.sure === k ? 'Eminim' : 'Terhis et', 'disband', k, { cls: 'ikincil' })}</div>`; }).join('')}</div>` : ''}
      <h3>Asker eğit</h3>${hall ? '' : why('Önce şehirde kışla kur.')}
      ${s.age ? `<div class="sekme">${AGES.slice(0, s.age + 1).map((n, i) => `<button ${attrs('unitAge', i)} aria-pressed="${i === age}">${n}</button>`).join('')}</div>` : ''}<div>${Object.entries(CLASSES).map(([cls, C]) => {
        const n = Math.max(1, Math.min(100, ui.train[cls] ?? 5)), c = R.unitCost(cls, age); for (const r in c) c[r] *= n; const ok = R.unitUnlocked(s, cls, age), st = R.baseStats(cls, age), short = n * C.pop > pop.free;
        return `<div class="satir" ${bg(age)}><img src="${unitURL(cls, age, s.imp)}" alt=""><div><h3>${unitNameOf(cls, age, s.imp)}</h3><p class="kucuk soluk">${C.name} · ${unitWeaponOf(cls, age, s.imp)}<br><i>${unitKilikOf(cls, age, s.imp)}</i><br>Saldırı ${Math.round(st.atk)} · Dayanıklılık ${Math.round(st.hp)} · ${C.pop} nüfus<br>${CLASSES[C.beats].name} birliklere üstün</p>${ok ? `${cost(s, c)}<div class="dugme"><input class="adet" type="number" inputmode="numeric" min="1" max="100" value="${n}" data-key="train-${cls}" data-train="${cls}" aria-label="${unitNameOf(cls, age, s.imp)} adedi">${btn('Eğit', 'do', { type: 'train', data: { cls, age, n } }, { off: !hall || short || q.length >= 5 || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.unitTime(s, cls, age) * n)}</span></div>${why(short ? 'Boş nüfus yetmiyor; ev kur veya yükselt.' : q.length >= 5 ? 'Eğitim sırası dolu.' : '')}` : why(`${techName(C.tech, age)} araştırılınca açılır.`)}</div></div>`; }).join('')}</div>`;
  } },
  kadro: { title: 'Kadro', body({ s, ui }) {
    const t = ui.staff ?? 'komutan', hall = s.buildings.some(b => b.type === 'komuta' && b.level);
    const head = tabs(t, 'staff', [['komutan', 'Komutanlar'], ['yonetici', 'Yöneticiler']]);
    if (t === 'komutan') return head + `<p class="soluk">Orduya bir komutan ver: birlikleri güçlendirir, savaştıkça seviye atlar.</p>${hall ? '' : why('Komutan almak için komuta binasını kur.')}<div>` + COMMANDERS.map((c, i) => {
      const m = s.commanders.find(x => x.id === c.id), b = R.commanderBonus(m?.level ?? 1), [an, ad] = ABILITIES[c.ability], h = R.hireCost(i);
      return `<div class="satir" ${bg(i)}><img class="yuz" src="${portraitURL(c.id, s.imp)}" alt=""><div><h3>${commanderNameOf(c.id, s.imp)}${m ? ` <span class="soluk num">Sv. ${m.level}</span>` : ''}</h3><p class="kucuk soluk">${c.title}<br>Ordu +%${Math.round(b.all * 100)}, ${CLASSES[c.cls].name.toLocaleLowerCase('tr')} birlikler ayrıca +%${Math.round(b.cls * 100)}<br><b>${an}:</b> ${ad}</p>${m ? `${m.level < 20 ? `<div class="cubuk" title="Tecrübe"><i style="width:${m.xp / R.xpNeed(m.level) * 100}%"></i></div>` : ''}<div class="dugme">${s.defCommander === c.id ? `<span class="iyi kucuk">${icon('kalkan')} Şehri savunuyor</span>` : btn('Savunmaya ata', 'do', { type: 'setDefCommander', data: { id: c.id } }, { cls: 'ikincil' })}</div>` : i > s.age ? why(`${AGES[i]} gerekiyor.`) : `${cost(s, h)}${btn('Göreve al', 'do', { type: 'hireCommander', data: { id: c.id } }, { off: !hall || !R.canPay(s, h) })}`}</div></div>`; }).join('') + '</div>';
    return head + `<p class="soluk">Yöneticiyi bir binaya ata. Uzmanı olduğu binada etkisi iki katıdır.</p><div>` + MANAGERS.map((c, i) => {
      const m = s.managers.find(x => x.id === c.id), h = R.hireCost(i), fx = { gida: 'Gıda üretimi', malzeme: 'Malzeme üretimi', altin: 'Altın üretimi', arastirma: 'Bilgi üretimi ve araştırma hızı', kisla: 'Eğitim hızı', merkez: 'İnşaat hızı' }[c.spec], k = Math.round(R.managerBonus(m ?? { id: c.id, level: 1 }, c.spec) * 100), up = m && R.managerUpCost(m);
      return `<div class="satir" ${bg(i)}><img class="yuz" src="${portraitURL(c.id)}" alt=""><div><h3>${c.name}${m ? ` <span class="soluk num">Sv. ${m.level}</span>` : ''}</h3><p class="kucuk soluk">${c.title}<br>${fx} +%${k}</p>${m ? `<div class="dugme"><select data-assign="${c.id}" data-key="as-${c.id}" aria-label="${c.name} görev yeri"><option value="">Boşta</option>${s.buildings.filter(b => R.ASSIGNABLE.has(b.type) && b.level).map(b => `<option value="${b.id}" ${m.b === b.id ? 'selected' : ''}>${R.buildingName(b, s.imp)} (Sv. ${b.level})${b.type === c.spec ? ' ★' : ''}</option>`).join('')}</select></div>${m.level < 10 ? `${cost(s, up)}${btn('Geliştir', 'do', { type: 'upgradeManager', data: { id: c.id } }, { cls: 'ikincil', off: !R.canPay(s, up) })}` : ''}` : i > s.age ? why(`${AGES[i]} gerekiyor.`) : `${cost(s, h)}${btn('Göreve al', 'do', { type: 'hireManager', data: { id: c.id } }, { off: !R.canPay(s, h) })}`}</div></div>`; }).join('') + '</div>';
  } },
  dunya: { title: 'Dünya', wide: true, body(ctx) {
    const { s, ui, world, now } = ctx, t = ui.world ?? 'sefer', head = tabs(t, 'world', [['sefer', 'Sefer'], ['sehirler', 'Şehirler'], ['siralama', 'Sıralama']]);
    if (t === 'sefer') {
      if (s.stage >= R.STAGES) return head + '<p>Bütün seferleri tamamladın.</p>';
      const st = R.stageInfo(s.stage), i = s.stage % 5, foe = R.campaignFoe(s.stage, s.imp);
      return head + `<h3>${AGES[st.age]} seferi</h3><div class="yol">${[0, 1, 2, 3, 4].map(k => `${k ? `<i class="${k <= i ? 't' : ''}"></i>` : ''}<b class="d ${k < i ? 't' : k === i ? 's' : ''} ${k === 4 ? 'p' : ''}">${k + 1}</b>`).join('')}</div>
        <div class="detay"><h3>${st.boss ? 'Düşman kalesi' : `${i + 1}. karşılaşma`} <span class="soluk">· ${EMPIRES[foe].ad}</span></h3><div class="ordu" style="margin:10px 0">${st.stacks.map(x => `<div><img src="${unitURL(x.cls, x.age, foe)}" alt=""><b class="num">${x.n}</b> ${unitNameOf(x.cls, x.age, foe)}</div>`).join('')}</div><p class="kucuk soluk">Düşman gücü <b class="num">${num(R.stackPower(st.stacks))}</b> · Ödül</p><div class="ucret">${Object.entries(st.reward).map(([r, v]) => `<span class="num">${icon(r)} ${num(v)}</span>`).join('')}</div></div>
        ${st.age > s.age ? why(`Bu sefer için ${AGES[st.age]} gerekiyor.`) : army(ctx, 'campaign', 'Sefere çık')}`;
    }
    if (!world) return head + '<p class="soluk">Dünya yükleniyor…</p>';
    if (t === 'siralama') return head + `<table><thead><tr><th>Sıra</th><th>Şehir</th><th class="uz2">İmparatorluk</th><th>Çağ</th><th class="r">Zafer</th><th class="r">Puan</th></tr></thead><tbody>${world.map((p, i) => `<tr class="${p.me ? 'ben' : ''}"><td class="num">${i + 1}</td><td data-ham>${esc(p.name)}${p.online ? '<i class="nokta" title="Çevrimiçi"></i>' : ''}</td><td class="uz2">${p.imp ? `<i class="bayrak" style="background:${EMPIRES[p.imp].renk}"></i>${EMPIRES[p.imp].kisa}` : '-'}</td><td>${AGES[p.age]}</td><td class="r num">${p.wins}</td><td class="r num">${num(p.score)}</td></tr>`).join('')}</tbody></table>`;
    const ext = Math.max(260, ...world.map(p => Math.hypot(p.x, p.y))) + 150, z = ext * 2, sel = world.find(p => p.id === ui.target && !p.me), block = sel && R.attackBlock(s, sel, now);
    return head + `<div class="harita" data-scroll="harita"><div style="width:${z}px;height:${z}px"><div class="kara" style="inset:50px"></div>${[...world].sort((a, b) => a.y - b.y).map(p => `<button class="kent ${p.me ? 'ben' : ''}" style="left:${p.x + ext}px;top:${p.y + ext}px" ${attrs('target', p.id)} aria-pressed="${p.id === ui.target}"><img src="${buildingURL('merkez', p.age * 3 + 2, p.imp)}" alt=""><span data-ham>${esc(p.name)}</span></button>`).join('')}</div></div>
      ${sel ? `<div class="detay"><h3 data-ham>${esc(sel.name)}</h3><dl style="margin-top:8px"><dt>İmparatorluk</dt><dd>${EMPIRES[sel.imp]?.kisa ?? '-'}</dd><dt>Çağ</dt><dd>${AGES[sel.age]}</dd><dt>Puan</dt><dd class="num">${num(sel.score)}</dd>${sel.shield > now ? `<dt>Koruma</dt><dd>${left(sel.shield)}</dd>` : ''}</dl>${why(block)}</div>${block ? '' : (s.shield > now ? why('Saldırırsan kendi koruman biter.') : '') + army(ctx, 'attack', 'Saldır')}` : `<p class="soluk">${world.length > 1 ? 'Saldırmak için bir şehir seç.' : 'Şimdilik tek şehir seninki. Arkadaşların kayıt olunca burada görünür.'}</p>`}`;
  } },
  ayar: { title: 'Ayarlar', body({ s, ui, ayarlar }) {
    const k = (a, l) => `<label class="kaydir"><span>${l}</span><input type="range" min="0" max="100" step="5" value="${Math.round(ayar[a] * 100)}" data-ayar="${a}" data-key="ay-${a}"><b class="num">${Math.round(ayar[a] * 100)}</b></label>`, sec = (a, l, o) => `<div class="secenek"><span>${l}</span><div class="sekme">${o.map(([v, t]) => `<button ${attrs('ayar', [a, v])} aria-pressed="${ayar[a] === v}">${t}</button>`).join('')}</div></div>`, Y = window.YEREL;
    return `<div class="detay"><h3>Ses</h3>${k('efekt', 'İşlem ve savaş sesleri')}${k('muzik', 'Müzik')}${k('ortam', 'Çevre sesleri')}</div>
      <div class="detay"><h3>Dil</h3>${sec('dil', 'Oyun dili', [['tr', 'Türkçe'], ['en', 'English']])}</div>
      <div class="detay"><h3>Görünüm</h3>${sec('isik', 'Günün saati', [['gunduz', 'Gündüz'], ['aksam', 'Akşam'], ['gece', 'Gece'], ['saat', 'Saate göre']])}${sec('kalite', 'Çizim kalitesi', [['yuksek', 'Yüksek'], ['orta', 'Orta'], ['dusuk', 'Düşük']])}${sec('bulut', 'Bulutlar', [[true, 'Açık'], [false, 'Kapalı']])}${sec('sarsinti', 'Savaşta ekran sarsıntısı', [[true, 'Açık'], [false, 'Kapalı']])}</div>
      ${Y ? `<div class="detay"><h3>Oyun hızı</h3><div class="sekme">${Y.hizlar.map(h => `<button ${attrs('hiz', h)} aria-pressed="${h === Y.hiz}">${h}x</button>`).join('')}</div><p class="kucuk soluk">Yeni başlayan işlerde geçerli.</p></div>` : ''}
      ${Y?.testAcik || s.test ? `<div class="detay"><h3>Geliştirici denemesi</h3>${Y ? `<div class="sekme">${[[true, 'Açık'], [false, 'Kapalı']].map(([v, t]) => `<button ${attrs('test', v)} aria-pressed="${!!s.test === v}">${t}</button>`).join('')}</div>` : ''}<p class="kucuk soluk">Açıkken bekleme süresi, kaynak ve elmas sınırı yoktur. Kapatınca oyun normal kurallarla sürer.</p>${s.test && s.age < R.MAX_AGE ? `<div class="dugme">${btn(`${AGES[s.age + 1]} çağına geç`.replace('Çağı çağına', 'Çağı\'na').replace('Çağ çağına', 'Çağ\'a'), 'do', { type: 'testCag' }, { cls: 'ikincil' })}</div>` : ''}</div>` : ''}
      <div class="detay"><h3>${Y ? 'Oyun' : 'Hesap'}</h3><div class="dugme">${btn('Sesi dene', 'sesdene', undefined, { cls: 'ikincil' })}${Y ? btn(ui.sure === 'bastan' ? 'Eminim, her şeyi sil' : 'Baştan başla', 'bastan', undefined, { cls: 'tehlike' }) : btn('Çıkış yap', 'logout', undefined, { cls: 'tehlike' })}</div></div>`;
  } },
  rapor: { title: 'Raporlar', body({ reports, now }) {
    if (!reports) return '<p class="soluk">Raporlar yükleniyor…</p>'; if (!reports.length) return '<p class="soluk">Henüz savaş yok. Dünya ekranından ilk seferine çık.</p>';
    return `<div>${reports.map(r => { const won = r.kind === 'savunma' ? !r.win : r.win; return `<button class="rapor ${won ? 'z' : ''}" ${attrs('replay', r.id)}><i></i><span><b>${reportTitle(r)}</b><br><span class="kucuk soluk">${won ? 'Zafer' : 'Yenilgi'} · ${dur(now - r.at)} önce</span></span><span class="soluk kucuk">İzle</span></button>`; }).join('')}</div>`;
  } },
};
/** Teknolojinin resmi: işe yaradığı bina ya da açtığı birlik. */
export const techURL = (slot, age, imp) => ({ tarim: ['b', 'gida'], uretim: ['b', 'malzeme'], silah: ['u', 'menzilli'], ticaret: ['u', 'hizli'], zirh: ['u', 'agir'], bilim: ['b', 'arastirma'] })[slot].reduce((t, x) => t === 'b' ? buildingURL(x, age * 3 + 1, imp) : unitURL(x, age, imp));
export const splitTech = id => [id.replace(/\d+$/, ''), +id.match(/\d+$/)[0]];
export const reportTitle = r => r.kind === 'sefer' ? `${AGES[Math.floor(r.stage / 5)]} seferi, ${r.stage % 5 + 1}. karşılaşma` : r.kind === 'saldiri' ? `${esc(r.defender)} şehrine saldırdın` : `${esc(r.attacker)} şehrine saldırdı`;

function army({ s, ui }, act, label) {
  const keys = Object.keys(s.units); if (!keys.length) return `<div class="detay"><p>Savaşacak askerin yok.</p><div class="dugme">${btn('Asker eğit', 'open', 'ordu')}</div></div>`;
  const pick = armyOf(s, ui), cmd = commanderOf(s, ui), p = R.stackPower(R.stacksOf(s, pick, cmd));
  return `<div class="detay"><h3>Ordunu seç</h3>${keys.map(k => { const u = R.parseUnit(k), n = pick[k] ?? 0; return `<div class="birlik"><img src="${unitURL(u.cls, u.age, s.imp)}" alt=""><label>${unitNameOf(u.cls, u.age, s.imp)}<input type="range" min="0" max="${s.units[k]}" value="${n}" data-army="${k}" data-key="army-${k}"></label><b class="num">${n} / ${s.units[k]}</b></div>`; }).join('')}
    ${s.commanders.length ? `<label>Komutan<br><select data-commander data-key="cmd"><option value="">Komutansız</option>${s.commanders.map(c => { const d = COMMANDERS.find(x => x.id === c.id); return `<option value="${c.id}" ${c === cmd ? 'selected' : ''}>${commanderNameOf(d.id, s.imp)} (Sv. ${c.level}, ${ABILITIES[d.ability][0]})</option>`; }).join('')}</select></label>` : ''}
    <div class="dugme">${btn(label, act, undefined, { off: !p })}<span>Gücün <b class="num">${num(p)}</b></span></div></div>`;
}
/** Oyuncu seçmediyse en deneyimli komutan gider; '' komutansız demektir. */
export const commanderOf = (s, ui) => ui.commander === '' ? undefined : s.commanders.find(c => c.id === ui.commander) ?? [...s.commanders].sort((a, b) => b.level - a.level)[0];
/** Seçilen ordu; dokunulmamış birliklerin tamamı katılır. */
export const armyOf = (s, ui) => Object.fromEntries(Object.entries(s.units).map(([k, n]) => [k, Math.min(n, ui.army[k] ?? n)]).filter(([, n]) => n > 0));

/** Oyuncuya sıradaki mantıklı adımı söyler: [metin, panel]. */
export function advice(s) {
  const has = t => s.buildings.some(b => b.type === t), a = R.ageUp(s), ad = t => buildingNameOf(t, s.age, s.imp);
  for (const [t, m] of [['malzeme', 'kur, malzeme üret'], ['arastirma', 'kur, araştırmaya başla'], ['kisla', 'kur, asker eğit'], ['altin', 'kur, altın kazan']]) {
    if (has(t)) continue; const g = R.gerekler(s, t, R.startLevel(s)).find(g => !g.ok); if (!g) return [`${ad(t)} ${m}`, 'insa'];
    if (g.tur === 'tek' && !s.research) { const k = ilkTek(s, g.slot, g.age); return [`Araştır: ${techName(k, g.age)}`, 'arastirma']; }
  }
  if (!Object.keys(s.units).length && !s.train.length && has('kisla')) return ['İlk askerlerini eğit', 'ordu'];
  if (!s.stage && Object.keys(s.units).length) return ['İlk seferine çık', 'dunya'];
  if (!a) return null;
  if (a.ready) return [R.canPay(s, a.cost) ? `${AGES[s.age + 1]} seni bekliyor: çağ atla` : `${AGES[s.age + 1]} için kaynak biriktir`, 'cag'];
  if (a.missing.length && !s.research) return [`Araştır: ${techName(ilkTek(s, a.missing[0], s.age), s.age)}`, 'arastirma'];
  const m = R.centre(s); if (m.level < a.level && !m.up) { const g = R.gerekler(s, 'merkez', m.level + 1).find(g => !g.ok); return g ? [R.gerekMetni(s, g), 'insa'] : [`${ad('merkez')} ${m.level + 1}. seviyeye çıkar`, 'cag']; }
  return [`${AGES[s.age + 1]} için ${a.sart.filter(x => !x.ok).length} şart kaldı`, 'cag'];
}
/** Bir teknolojiye giden yolda ilk araştırılacak olan. */
const ilkTek = (s, slot, age) => { const r = TECH_SLOTS[slot].req.find(q => !R.hasTech(s, q, age)); return r ? ilkTek(s, r, age) : slot; };
export { AGES, RES };
