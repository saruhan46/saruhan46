import { AGES, BUILDINGS, CLASSES, RES, TECH_SLOTS, COMMANDERS, MANAGERS, ABILITIES, techName, unitName, unitWeapon } from '/shared/data.js';
import * as R from '/shared/rules.js';
import { BOLGELER, TURLER, bolgeYeri } from '/shared/harita.js';
import { ERA, buildingURL, unitURL, portraitURL } from './art.js';

export const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const P = new Set(['gida', 'malzeme', 'altin', 'bilgi', 'nufus']);
const S = {
  insa: '<path d="M14 6l4 4M4 20l9-9M12 4l8 8 2-2-8-8Z"/>', arastirma: '<path d="M9 3h6M10 3v6L4 19a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3L14 9V3M7 15h10"/>', ordu: '<path d="M4 4l11 11M13 17l4-4M15 15l5 5M20 4L9 15M7 13l4 4M9 15l-5 5"/>',
  kadro: '<path d="M4 9l4 4 4-8 4 8 4-4-2 11H6Z"/>', dunya: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 4 6 4 9s-1 6-4 9c-3-3-4-6-4-9s1-6 4-9"/>', rapor: '<path d="M5 3h10l4 4v14H5ZM8 11h8M8 15h8"/>',
  kapat: '<path d="M5 5l14 14M19 5L5 19"/>', cikis: '<path d="M10 4H4v16h6M9 12h12M17 8l4 4-4 4"/>', arti: '<path d="M12 4v16M4 12h16"/>', eksi: '<path d="M4 12h16"/>', tik: '<path d="M4 13l5 5L20 6"/>', bos: '<circle cx="12" cy="12" r="8"/>', kalkan: '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6Z"/>', cekic: '<path d="M13 9L4 18l3 3 9-9M11 6l3-3 7 7-3 3Z"/>',
  tarim: '<path d="M12 21V9c-4 0-6-2-6-6 4 0 6 2 6 6 0-4 2-6 6-6 0 4-2 6-6 6M5 21h14"/>', uretim: '<path d="M13 9L4 18l3 3 9-9M11 6l3-3 7 7-3 3Z"/>', silah: '<path d="M19 3l2 2-12 12-3-3ZM5 13l6 6M8 16l-5 5"/>', ticaret: '<path d="M4 8h14l-4-4M20 16H6l4 4"/>', zirh: '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6Z"/>', bilim: '<circle cx="12" cy="12" r="2"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
};
export const icon = k => P.has(k) ? `<img class="ic" src="/img/${k}.webp" alt="">` : `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${S[k]}</svg>`;

export function num(v) {
  v = Math.floor(v); if (v < 10000) return v.toLocaleString('tr-TR');
  const [d, u] = v < 1e6 ? [1e3, ' B'] : v < 1e9 ? [1e6, ' Mn'] : [1e9, ' Mr'], x = v / d;
  return (Math.floor(x * (x < 100 ? 10 : 1)) / (x < 100 ? 10 : 1)).toLocaleString('tr-TR') + u;
}
export function dur(ms) {
  const s = Math.max(0, Math.ceil(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
  return h >= 24 ? `${Math.floor(h / 24)} gün ${h % 24} sa` : h ? `${h} sa ${m} dk` : m ? `${m} dk ${s % 60} sn` : `${s} sn`;
}
const attrs = (a, d) => `data-act="${a}"${d === undefined ? '' : ` data-d="${esc(JSON.stringify(d))}"`}`;
export const btn = (label, act, data, { cls = '', off = false } = {}) => `<button class="btn ${cls}" ${attrs(act, data)} ${off ? 'disabled' : ''}>${label}</button>`;
const cost = (s, c) => `<div class="ucret">${Object.entries(c).map(([r, v]) => `<span class="num ${s.res[r] < v ? 'yok' : ''}" title="${RES[r]}">${icon(r)} ${num(v)}</span>`).join('')}</div>`;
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
  return ['Savunma gücü', level ? num(R.stackPower([{ n: 4, atk: 26 * 1.16 ** (level - 1), hp: 160 * 1.16 ** (level - 1) }])) : '0'];
};

const yuzde = v => `%${Math.round(v * 100)}`;
/** Şehre en yakın açılabilir bölge. */
const nearLand = s => { const m = R.centre(s); return R.openLand(s).sort((a, b) => { const u = k => { const [x, y] = bolgeYeri(k); return Math.hypot(x + 3 - m.x, y + 3 - m.y); }; return u(a) - u(b); })[0]; };
const landCard = s => { const b = nearLand(s), no = R.landBlock(s); return b === undefined ? '' : `<div class="detay"><h3>Toprak <span class="soluk num">${s.toprak.length}/${R.landLimit(s)}</span></h3><p class="kucuk soluk">Karanlık bölgeleri aç: şehrin büyür, üretimin artar.</p>${no ? why(no) : cost(s, R.landCost(s)) + `<div class="dugme">${btn('Haritada göster', 'land', b, { cls: 'ikincil' })}</div>`}</div>`; };
export const panels = {
  toprak: { title: ({ ui }) => TURLER[BOLGELER[ui.land]]?.ad ?? 'Toprak', body({ s, ui }) {
    if (R.owns(s, ui.land)) return '<p>Bu toprak artık senin.</p>'; const t = TURLER[BOLGELER[ui.land]], no = R.landBlock(s), all = R.landBonus(s), k = Object.keys(all).filter(r => all[r]);
    return `<p class="soluk">Burayı açınca karanlık kalkar ve üstüne bina kurabilirsin.</p><dl><dt>Kalıcı katkı</dt><dd class="num iyi">${RES[t.res]} üretimi +${yuzde(R.LAND_BONUS)}</dd><dt>Açılan toprak</dt><dd class="num">${s.toprak.length} / ${R.landLimit(s)}</dd>${k.length ? `<dt>Topraklardan gelen</dt><dd class="num">${k.map(r => `${RES[r]} +${yuzde(all[r])}`).join(', ')}</dd>` : ''}</dl><div class="detay">${cost(s, R.landCost(s))}<div class="dugme">${btn('Toprağı aç', 'expand', ui.land, { off: !!no || !R.canPay(s, R.landCost(s)) })}</div>${why(no)}</div>`;
  } },
  insa: { title: 'İnşa', body({ s }) {
    const busy = R.busyCrews(s), crews = R.crews(s);
    return `<p class="soluk">İnşaat ekipleri: <b class="num">${crews - busy} / ${crews}</b> boşta</p>${landCard(s)}<div>` + Object.entries(BUILDINGS).filter(([t]) => t !== 'merkez').map(([t, b]) => {
      const have = s.buildings.filter(x => x.type === t).length, max = R.limit(t, s.age), to = R.startLevel(s), c = R.upgradeCost(t, to - 1), pop = R.workers(t, to);
      const no = have >= max ? 'Bu çağdaki sınırına ulaştın.' : pop > R.population(s).free ? 'Boş nüfus yok; önce ev kur.' : busy >= crews ? 'Bütün ekipler meşgul.' : '';
      return `<div class="satir" ${bg(s.age)}><img src="${buildingURL(t, to)}" alt=""><div><h3>${b.names[s.age]} <span class="soluk num">${have}/${max}</span></h3><p class="kucuk soluk">${b.desc}</p>${cost(s, c)}<div class="dugme">${btn('Yerleştir', 'place', t, { off: !!no || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.upgradeTime(s, t, to - 1))}${pop ? ` · ${pop} işçi` : ''}</span></div>${why(no)}</div></div>`; }).join('') + '</div>';
  } },
  bina: { title: ({ s, ui }) => { const b = s.buildings.find(b => b.id === ui.building); return b ? R.buildingName({ type: b.type, level: b.level || b.up.to }) : 'Bina'; }, body({ s, ui }) {
    const b = s.buildings.find(b => b.id === ui.building); if (!b) return '<p>Bu bina artık yok.</p>';
    const B = BUILDINGS[b.type], [lab, val] = bText(b.type, b.level), nx = bText(b.type, b.up?.to ?? b.level + 1)[1], block = R.upgradeBlock(s, b), top = b.level >= R.maxLevel(s.age), c = R.upgradeCost(b.type, b.level), man = s.managers.find(m => m.b === b.id);
    const go = { arastirma: ['Teknoloji ağacı', 'arastirma'], kisla: ['Asker eğit', 'ordu'], komuta: ['Komutanlar', 'kadro'], merkez: ['Çağ hedefleri', 'cag'] }[b.type];
    const newEra = b.level && R.eraOf(b.level + 1) > R.eraOf(b.level);
    return `<div class="buyuk" ${bg(R.eraOf(b.level || b.up.to))}><img src="${buildingURL(b.type, b.level || b.up.to)}" alt=""></div><p class="soluk">${B.desc}</p>
      <dl><dt>Seviye</dt><dd class="num">${b.level || 'Kuruluyor'}</dd><dt>${lab}</dt><dd class="num">${val}${top ? '' : ` <span class="iyi">→ ${nx}</span>`}</dd>${R.ASSIGNABLE.has(b.type) ? `<dt>Yönetici</dt><dd>${man ? MANAGERS.find(m => m.id === man.id).name + ` (+%${Math.round(R.managerBonus(man, b.type) * 100)})` : 'Yok'}</dd>` : ''}</dl>
      ${b.up ? `<div class="detay"><b>${b.level ? 'Yükseltiliyor' : 'Kuruluyor'}</b> · ${left(b.up.end)}${bar(b.up.start, b.up.end)}</div>` : top ? why(block) : `<div class="detay"><h3>${newEra ? `${B.names[R.eraOf(b.level + 1)]} olarak yenile` : `${b.level + 1}. seviye`}</h3>${cost(s, c)}<div class="dugme">${btn('Yükselt', 'do', { type: 'upgrade', data: { id: b.id } }, { off: !!block || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.upgradeTime(s, b.type, b.level))}</span></div>${why(block)}</div>`}
      <div class="dugme">${go ? btn(go[0], 'open', go[1], { cls: 'ikincil' }) : ''}${btn('Taşı', 'move', b.id, { cls: 'ikincil' })}${b.type === 'merkez' ? '' : btn(ui.sure === b.id ? 'Eminim, yık' : 'Yık', 'demolish', b.id, { cls: 'tehlike', off: !!b.up })}</div>`;
  } },
  cag: { title: ({ s }) => AGES[s.age], body({ s }) {
    const a = R.ageUp(s); if (!a) return `<p>Galaksi Çağı'na ulaştın. Artık bütün yıldızlar senin!</p>`;
    const m = R.centre(s), li = (ok, t) => `<li class="${ok ? 'iyi' : ''}">${icon(ok ? 'tik' : 'bos')} ${t}</li>`;
    return `<p class="soluk">Sıradaki: <b>${AGES[s.age + 1]}</b>. Yeni binalar, silahlar, birlikler, bir komutan ve bir yönetici açılır; ${R.LAND_PER_AGE} yeni toprak açabilirsin.</p>
      <div class="detay"><h3>Gerekenler</h3><ul class="liste">${li(m.level >= a.level, `Merkez ${a.level}. seviye (şu an ${m.level})`)}${a.keys.map(k => li(!a.missing.includes(k), techName(k, s.age))).join('')}</ul></div>
      <div class="detay"><h3>Çağ atlama bedeli</h3>${cost(s, a.cost)}<div class="dugme">${btn(`${AGES[s.age + 1]}'${/[eiöü][^aıou]*$/.test(AGES[s.age + 1]) ? 'ne' : 'na'} geç`, 'do', { type: 'ageUp' }, { off: !a.ready || !R.canPay(s, a.cost), cls: 'genis' })}</div></div>
      <ol class="liste kucuk">${AGES.map((n, i) => li(i <= s.age, n)).join('')}</ol>`;
  } },
  arastirma: { title: 'Araştırma merkezi', wide: true, body({ s, ui }) {
    const age = Math.min(ui.techAge ?? s.age, s.age), sel = ui.tech ?? 'tarim', lab = s.buildings.some(b => b.type === 'arastirma' && b.level), T = TECH_SLOTS[sel], known = R.hasTech(s, sel, age), open = T.req.every(r => R.hasTech(s, r, age)), id = sel + age, run = s.research;
    const ctr = k => [12.5 + TECH_SLOTS[k].col * 25, 16.67 + TECH_SLOTS[k].row * 33.33];
    const lines = Object.entries(TECH_SLOTS).flatMap(([k, t]) => t.req.map(r => { const [a, b] = ctr(r), [c, d] = ctr(k), m = (a + c) / 2; return `<path vector-effect="non-scaling-stroke" class="${R.hasTech(s, r, age) ? 'tamam' : ''}" d="M${a} ${b}H${m}V${d}H${c}"/>`; })).join('');
    const no = !lab ? 'Önce şehirde araştırma merkezi kur.' : !open ? `Önce ${T.req.map(r => techName(r, age)).join(', ')} gerekiyor.` : run ? 'Bir araştırma sürüyor.' : '', c = R.techCost(sel, age);
    return `<div class="sekme">${AGES.slice(0, s.age + 1).map((n, i) => `<button ${attrs('techAge', i)} aria-pressed="${i === age}">${n}</button>`).join('')}</div>
      ${run ? `<div class="detay"><b>${techName(...splitTech(run.id))}</b> araştırılıyor · ${left(run.end)}${bar(run.start, run.end)}</div>` : ''}
      <div class="agac"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${lines}</svg>${Object.entries(TECH_SLOTS).map(([k, t]) => `<button class="tek ${R.hasTech(s, k, age) ? 'biliniyor' : t.req.every(r => R.hasTech(s, r, age)) ? '' : 'kapali'}" style="grid-column:${t.col + 1};grid-row:${t.row + 1}" ${attrs('tech', k)} aria-pressed="${k === sel}">${icon(k)}${techName(k, age)}</button>`).join('')}</div>
      <div class="detay"><h3>${techName(sel, age)}</h3><p class="soluk">${T.fx.replace('menzilli birlik', unitName('menzilli', age)).replace('hızlı birlik', unitName('hizli', age)).replace('ağır birlik', unitName('agir', age))}${T.key ? ' · Çağ atlamak için gerekli' : ''}</p>
      ${known ? '<p class="iyi"><b>Biliniyor</b></p>' : run?.id === id ? '' : `${cost(s, c)}<div class="dugme">${btn('Araştır', 'do', { type: 'research', data: { slot: sel, age } }, { off: !!no || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.techTime(s, sel, age))}</span></div>${why(no)}`}</div>`;
  } },
  ordu: { title: 'Ordu', body({ s, ui }) {
    const age = Math.min(ui.unitAge ?? s.age, s.age), pop = R.population(s), hall = s.buildings.some(b => b.type === 'kisla' && b.level), q = s.train, all = R.stacksOf(s, s.units);
    return `<dl><dt>Ordu gücü</dt><dd class="num">${num(R.stackPower(all))}</dd><dt>Boş nüfus</dt><dd class="num">${pop.free} / ${pop.max}</dd></dl>
      ${q.length ? `<div class="detay"><h3>Eğitim sırası</h3><ul class="liste">${q.map((t, i) => { const u = R.parseUnit(t.unit); return `<li>${unitName(u.cls, u.age)} × ${t.left}${i ? '' : ` · sıradaki ${left(t.next)}`}</li>`; }).join('')}</ul></div>` : ''}
      ${all.length ? `<h3>Askerlerin</h3><div class="ordu">${Object.entries(s.units).map(([k, n]) => { const u = R.parseUnit(k); return `<div><img src="${unitURL(u.cls, u.age)}" alt=""><b class="num">${n}</b> ${unitName(u.cls, u.age)}<br>${btn(ui.sure === k ? 'Eminim' : 'Terhis et', 'disband', k, { cls: 'ikincil' })}</div>`; }).join('')}</div>` : ''}
      <h3>Asker eğit</h3>${hall ? '' : why('Önce şehirde kışla kur.')}
      ${s.age ? `<div class="sekme">${AGES.slice(0, s.age + 1).map((n, i) => `<button ${attrs('unitAge', i)} aria-pressed="${i === age}">${n}</button>`).join('')}</div>` : ''}<div>${Object.entries(CLASSES).map(([cls, C]) => {
        const n = Math.max(1, Math.min(100, ui.train[cls] ?? 5)), c = R.unitCost(cls, age); for (const r in c) c[r] *= n; const ok = R.unitUnlocked(s, cls, age), st = R.baseStats(cls, age), short = n * C.pop > pop.free;
        return `<div class="satir" ${bg(age)}><img src="${unitURL(cls, age)}" alt=""><div><h3>${unitName(cls, age)}</h3><p class="kucuk soluk">${C.name} · ${unitWeapon(cls, age)}<br>Saldırı ${Math.round(st.atk)} · Dayanıklılık ${Math.round(st.hp)} · ${C.pop} nüfus<br>${CLASSES[C.beats].name} birliklere üstün</p>${ok ? `${cost(s, c)}<div class="dugme"><input class="adet" type="number" inputmode="numeric" min="1" max="100" value="${n}" data-key="train-${cls}" data-train="${cls}" aria-label="${unitName(cls, age)} adedi">${btn('Eğit', 'do', { type: 'train', data: { cls, age, n } }, { off: !hall || short || q.length >= 5 || !R.canPay(s, c) })}<span class="kucuk soluk num">${dur(R.unitTime(s, cls, age) * n)}</span></div>${why(short ? 'Boş nüfus yetmiyor; ev kur veya yükselt.' : q.length >= 5 ? 'Eğitim sırası dolu.' : '')}` : why(`${techName(C.tech, age)} araştırılınca açılır.`)}</div></div>`; }).join('')}</div>`;
  } },
  kadro: { title: 'Kadro', body({ s, ui }) {
    const t = ui.staff ?? 'komutan', hall = s.buildings.some(b => b.type === 'komuta' && b.level);
    const head = tabs(t, 'staff', [['komutan', 'Komutanlar'], ['yonetici', 'Yöneticiler']]);
    if (t === 'komutan') return head + `<p class="soluk">Orduya bir komutan ver: birlikleri güçlendirir, savaştıkça seviye atlar.</p>${hall ? '' : why('Komutan almak için komuta binasını kur.')}<div>` + COMMANDERS.map((c, i) => {
      const m = s.commanders.find(x => x.id === c.id), b = R.commanderBonus(m?.level ?? 1), [an, ad] = ABILITIES[c.ability], h = R.hireCost(i);
      return `<div class="satir" ${bg(i)}><img class="yuz" src="${portraitURL(c)}" alt=""><div><h3>${c.name}${m ? ` <span class="soluk num">Sv. ${m.level}</span>` : ''}</h3><p class="kucuk soluk">${c.title}<br>Ordu +%${Math.round(b.all * 100)}, ${CLASSES[c.cls].name.toLocaleLowerCase('tr')} birlikler ayrıca +%${Math.round(b.cls * 100)}<br><b>${an}:</b> ${ad}</p>${m ? `${m.level < 20 ? `<div class="cubuk" title="Tecrübe"><i style="width:${m.xp / R.xpNeed(m.level) * 100}%"></i></div>` : ''}<div class="dugme">${s.defCommander === c.id ? `<span class="iyi kucuk">${icon('kalkan')} Şehri savunuyor</span>` : btn('Savunmaya ata', 'do', { type: 'setDefCommander', data: { id: c.id } }, { cls: 'ikincil' })}</div>` : i > s.age ? why(`${AGES[i]} gerekiyor.`) : `${cost(s, h)}${btn('Göreve al', 'do', { type: 'hireCommander', data: { id: c.id } }, { off: !hall || !R.canPay(s, h) })}`}</div></div>`; }).join('') + '</div>';
    return head + `<p class="soluk">Yöneticiyi bir binaya ata. Uzmanı olduğu binada etkisi iki katıdır.</p><div>` + MANAGERS.map((c, i) => {
      const m = s.managers.find(x => x.id === c.id), h = R.hireCost(i), fx = { gida: 'Gıda üretimi', malzeme: 'Malzeme üretimi', altin: 'Altın üretimi', arastirma: 'Bilgi üretimi ve araştırma hızı', kisla: 'Eğitim hızı', merkez: 'İnşaat hızı' }[c.spec], k = Math.round(R.managerBonus(m ?? { id: c.id, level: 1 }, c.spec) * 100), up = m && R.managerUpCost(m);
      return `<div class="satir" ${bg(i)}><img class="yuz" src="${portraitURL(c)}" alt=""><div><h3>${c.name}${m ? ` <span class="soluk num">Sv. ${m.level}</span>` : ''}</h3><p class="kucuk soluk">${c.title}<br>${fx} +%${k}</p>${m ? `<div class="dugme"><select data-assign="${c.id}" data-key="as-${c.id}" aria-label="${c.name} görev yeri"><option value="">Boşta</option>${s.buildings.filter(b => R.ASSIGNABLE.has(b.type) && b.level).map(b => `<option value="${b.id}" ${m.b === b.id ? 'selected' : ''}>${R.buildingName(b)} (Sv. ${b.level})${b.type === c.spec ? ' ★' : ''}</option>`).join('')}</select></div>${m.level < 10 ? `${cost(s, up)}${btn('Geliştir', 'do', { type: 'upgradeManager', data: { id: c.id } }, { cls: 'ikincil', off: !R.canPay(s, up) })}` : ''}` : i > s.age ? why(`${AGES[i]} gerekiyor.`) : `${cost(s, h)}${btn('Göreve al', 'do', { type: 'hireManager', data: { id: c.id } }, { off: !R.canPay(s, h) })}`}</div></div>`; }).join('') + '</div>';
  } },
  dunya: { title: 'Dünya', wide: true, body(ctx) {
    const { s, ui, world, now } = ctx, t = ui.world ?? 'sefer', head = tabs(t, 'world', [['sefer', 'Sefer'], ['sehirler', 'Şehirler'], ['siralama', 'Sıralama']]);
    if (t === 'sefer') {
      if (s.stage >= R.STAGES) return head + '<p>Bütün seferleri tamamladın.</p>';
      const st = R.stageInfo(s.stage), i = s.stage % 5;
      return head + `<h3>${AGES[st.age]} seferi</h3><div class="yol">${[0, 1, 2, 3, 4].map(k => `${k ? `<i class="${k <= i ? 't' : ''}"></i>` : ''}<b class="d ${k < i ? 't' : k === i ? 's' : ''} ${k === 4 ? 'p' : ''}">${k + 1}</b>`).join('')}</div>
        <div class="detay"><h3>${st.boss ? 'Düşman kalesi' : `${i + 1}. karşılaşma`}</h3><div class="ordu" style="margin:10px 0">${st.stacks.map(x => `<div><img src="${unitURL(x.cls, x.age)}" alt=""><b class="num">${x.n}</b> ${unitName(x.cls, x.age)}</div>`).join('')}</div><p class="kucuk soluk">Düşman gücü <b class="num">${num(R.stackPower(st.stacks))}</b> · Ödül</p><div class="ucret">${Object.entries(st.reward).map(([r, v]) => `<span class="num">${icon(r)} ${num(v)}</span>`).join('')}</div></div>
        ${st.age > s.age ? why(`Bu sefer için ${AGES[st.age]} gerekiyor.`) : army(ctx, 'campaign', 'Sefere çık')}`;
    }
    if (!world) return head + '<p class="soluk">Dünya yükleniyor…</p>';
    if (t === 'siralama') return head + `<table><thead><tr><th>Sıra</th><th>Şehir</th><th>Çağ</th><th class="r">Zafer</th><th class="r">Puan</th></tr></thead><tbody>${world.map((p, i) => `<tr class="${p.me ? 'ben' : ''}"><td class="num">${i + 1}</td><td>${esc(p.name)}${p.online ? '<i class="nokta" title="Çevrimiçi"></i>' : ''}</td><td>${AGES[p.age]}</td><td class="r num">${p.wins}</td><td class="r num">${num(p.score)}</td></tr>`).join('')}</tbody></table>`;
    const ext = Math.max(260, ...world.map(p => Math.hypot(p.x, p.y))) + 150, z = ext * 2, sel = world.find(p => p.id === ui.target && !p.me), block = sel && R.attackBlock(s, sel, now);
    return head + `<div class="harita" data-scroll="harita"><div style="width:${z}px;height:${z}px"><div class="kara" style="inset:50px"></div>${[...world].sort((a, b) => a.y - b.y).map(p => `<button class="kent ${p.me ? 'ben' : ''}" style="left:${p.x + ext}px;top:${p.y + ext}px" ${attrs('target', p.id)} aria-pressed="${p.id === ui.target}"><img src="${buildingURL('merkez', p.age * 3 + 2)}" alt=""><span>${esc(p.name)}</span></button>`).join('')}</div></div>
      ${sel ? `<div class="detay"><h3>${esc(sel.name)}</h3><dl style="margin-top:8px"><dt>Çağ</dt><dd>${AGES[sel.age]}</dd><dt>Puan</dt><dd class="num">${num(sel.score)}</dd>${sel.shield > now ? `<dt>Koruma</dt><dd>${left(sel.shield)}</dd>` : ''}</dl>${why(block)}</div>${block ? '' : (s.shield > now ? why('Saldırırsan kendi koruman biter.') : '') + army(ctx, 'attack', 'Saldır')}` : `<p class="soluk">${world.length > 1 ? 'Saldırmak için bir şehir seç.' : 'Şimdilik tek şehir seninki. Arkadaşların kayıt olunca burada görünür.'}</p>`}`;
  } },
  rapor: { title: 'Raporlar', body({ reports, now }) {
    if (!reports) return '<p class="soluk">Raporlar yükleniyor…</p>'; if (!reports.length) return '<p class="soluk">Henüz savaş yok. Dünya ekranından ilk seferine çık.</p>';
    return `<div>${reports.map(r => { const won = r.kind === 'savunma' ? !r.win : r.win; return `<button class="rapor ${won ? 'z' : ''}" ${attrs('replay', r.id)}><i></i><span><b>${reportTitle(r)}</b><br><span class="kucuk soluk">${won ? 'Zafer' : 'Yenilgi'} · ${dur(now - r.at)} önce</span></span><span class="soluk kucuk">İzle</span></button>`; }).join('')}</div>`;
  } },
};
const splitTech = id => [id.replace(/\d+$/, ''), +id.match(/\d+$/)[0]];
export const reportTitle = r => r.kind === 'sefer' ? `${AGES[Math.floor(r.stage / 5)]} seferi, ${r.stage % 5 + 1}. karşılaşma` : r.kind === 'saldiri' ? `${esc(r.defender)} şehrine saldırdın` : `${esc(r.attacker)} şehrine saldırdı`;

function army({ s, ui }, act, label) {
  const keys = Object.keys(s.units); if (!keys.length) return `<div class="detay"><p>Savaşacak askerin yok.</p><div class="dugme">${btn('Asker eğit', 'open', 'ordu')}</div></div>`;
  const pick = armyOf(s, ui), cmd = commanderOf(s, ui), p = R.stackPower(R.stacksOf(s, pick, cmd));
  return `<div class="detay"><h3>Ordunu seç</h3>${keys.map(k => { const u = R.parseUnit(k), n = pick[k] ?? 0; return `<div class="birlik"><img src="${unitURL(u.cls, u.age)}" alt=""><label>${unitName(u.cls, u.age)}<input type="range" min="0" max="${s.units[k]}" value="${n}" data-army="${k}" data-key="army-${k}"></label><b class="num">${n} / ${s.units[k]}</b></div>`; }).join('')}
    ${s.commanders.length ? `<label>Komutan<br><select data-commander data-key="cmd"><option value="">Komutansız</option>${s.commanders.map(c => { const d = COMMANDERS.find(x => x.id === c.id); return `<option value="${c.id}" ${c === cmd ? 'selected' : ''}>${d.name} (Sv. ${c.level}, ${ABILITIES[d.ability][0]})</option>`; }).join('')}</select></label>` : ''}
    <div class="dugme">${btn(label, act, undefined, { off: !p })}<span>Gücün <b class="num">${num(p)}</b></span></div></div>`;
}
/** Oyuncu seçmediyse en deneyimli komutan gider; '' komutansız demektir. */
export const commanderOf = (s, ui) => ui.commander === '' ? undefined : s.commanders.find(c => c.id === ui.commander) ?? [...s.commanders].sort((a, b) => b.level - a.level)[0];
/** Seçilen ordu; dokunulmamış birliklerin tamamı katılır. */
export const armyOf = (s, ui) => Object.fromEntries(Object.entries(s.units).map(([k, n]) => [k, Math.min(n, ui.army[k] ?? n)]).filter(([, n]) => n > 0));

/** Oyuncuya sıradaki mantıklı adımı söyler: [metin, panel]. */
export function advice(s) {
  const has = t => s.buildings.some(b => b.type === t), a = R.ageUp(s);
  if (!has('malzeme')) return [`${BUILDINGS.malzeme.names[s.age]} kur, malzeme üret`, 'insa'];
  if (!has('arastirma')) return [`${BUILDINGS.arastirma.names[s.age]} kur, araştırmaya başla`, 'insa'];
  if (!has('altin')) return [`${BUILDINGS.altin.names[s.age]} kur, altın kazan`, 'insa'];
  if (!has('kisla')) return [`${BUILDINGS.kisla.names[s.age]} kur, asker eğit`, 'insa'];
  if (!Object.keys(s.units).length && !s.train.length) return ['İlk askerlerini eğit', 'ordu'];
  if (!s.stage) return ['İlk seferine çık', 'dunya'];
  if (!a) return null;
  if (a.ready) return [R.canPay(s, a.cost) ? `${AGES[s.age + 1]} seni bekliyor: çağ atla` : `${AGES[s.age + 1]} için kaynak biriktir`, 'cag'];
  if (a.missing.length && !s.research) return [`Araştır: ${techName(a.missing[0], s.age)}`, 'arastirma'];
  if (R.centre(s).level < a.level && !R.centre(s).up) return [`Merkezi ${a.level}. seviyeye çıkar`, 'cag'];
  return null;
}
export { AGES, RES };
