import {
  NEON, attempt, askName, banner, button, cancel, clock, confirm, dialog, format, fromIso, get, h, hud, icon, iso, long, mapIcons, monday, monthName, net, post, s, send,
  shape, short, submit, t, tint, tool, today, lang, COLORS, ENDS,
} from './ui.js';
import { MapView } from './map.js';
import { PageView } from './page.js';

const store = { tasks: null, maps: null, folders: [], links: [], notebooks: null, pages: [] };
const STATUS = { TODO: t('Yapılacak'), DOING: t('Yapılıyor'), DONE: t('Bitti') };
const PRIORITY = { LOW: t('Düşük'), NORMAL: t('Normal'), HIGH: t('Yüksek') };
const STATUS_COLOR = { TODO: 3, DOING: 2, DONE: 5 };
const late = task => task.day != null && task.day < today() && task.status !== 'DONE';
const go = (...parts) => { location.hash = '/' + parts.filter(p => p != null).join('/'); };

// ---- Tasks

const saveTask = task => attempt(() => post('task', task));

function meta(task, dated) {
  const parts = [
    task.priority === 'HIGH' && h('span', { class: 'flag', title: t('Yüksek öncelik') }, icon('flag')),
    dated && task.day != null && h('span', { class: late(task) ? 'late' : '' }, short(task.day)),
    task.reminderMinute != null && h('span', null, icon('bell'), clock(task.reminderMinute)),
  ].filter(Boolean);
  return parts.length > 0 && h('div', { class: 'meta' }, parts);
}
const taskColor = task => task.priority === 'HIGH' && task.status !== 'DONE' ? 1 : STATUS_COLOR[task.status];

function taskRow(task, dated) {
  const done = task.status === 'DONE';
  return h('div', { class: 'task' + (done ? ' done' : ''), style: tint(taskColor(task)) },
    h('button', {
      type: 'button', class: 'check', role: 'checkbox', 'aria-checked': done, 'aria-label': task.title,
      onclick: () => saveTask({ ...task, status: done ? 'TODO' : 'DONE' }),
    }, done && icon('check')),
    h('button', { type: 'button', class: 'open', onclick: () => editTask(task) }, h('span', { class: 'title' }, task.title), meta(task, dated)));
}
const taskCard = (task, dated) => h('button', {
  type: 'button', class: 'card' + (task.status === 'DONE' ? ' done' : ''), style: tint(taskColor(task)), draggable: 'true',
  onclick: () => editTask(task),
  ondragstart: e => { e.dataTransfer.setData('text/plain', task.id); e.dataTransfer.effectAllowed = 'move'; },
}, h('span', { class: 'title' }, task.title), meta(task, dated));

/** Lets a task card be dropped on [el]. */
const dropTarget = (el, change) => dropZone(el, id => {
  const task = store.tasks.find(t => t.id === id);
  if (task) saveTask({ ...task, ...change });
});
function dropZone(el, onDrop) {
  let depth = 0;
  const lit = on => el.classList.toggle('aimed', on);
  el.addEventListener('dragenter', () => { depth++; lit(true); });
  el.addEventListener('dragleave', () => { if (--depth <= 0) { depth = 0; lit(false); } });
  el.addEventListener('dragover', e => e.preventDefault());
  el.addEventListener('drop', e => {
    e.preventDefault(); depth = 0; lit(false);
    onDrop(e.dataTransfer.getData('text/plain'));
  });
  return el;
}

function choice(name, label, options, value) {
  return h('fieldset', { class: 'choice' }, h('legend', null, label),
    Object.entries(options).map(([key, text]) => h('label', null, h('input', { type: 'radio', name, value: key, checked: key === value }), h('span', null, text))));
}

function editTask(task) {
  const exists = !!task.id;
  const link = store.links.find(l => l.target === task.id);
  const title = h('input', { type: 'text', value: task.title ?? '', placeholder: t('Ne yapılacak?'), 'aria-label': t('Ne yapılacak?'), required: true, maxlength: 5000 });
  const notes = h('textarea', { value: task.notes ?? '', placeholder: t('Açıklama'), 'aria-label': t('Açıklama'), rows: 3 });
  const day = h('input', { type: 'date', value: task.day != null ? iso(task.day) : '', min: '1900-01-01', max: '2140-01-01' });
  const time = h('input', { type: 'time', value: task.reminderMinute != null ? clock(task.reminderMinute) : '' });
  time.addEventListener('change', () => { if (time.value && !day.value) day.value = iso(today()); });
  const box = dialog(exists ? t('Görev') : t('Yeni görev'), [
    title, notes,
    h('div', { class: 'pair' }, h('label', null, t('Tarih'), day), h('label', null, t('Hatırlatma'), time)),
    choice('priority', t('Öncelik'), PRIORITY, task.priority ?? 'NORMAL'), choice('status', t('Durum'), STATUS, task.status ?? 'TODO'),
    h('p', { class: 'hint' }, t('Hatırlatma, tabletinizde bildirim olarak gelir.')),
  ], [cancel(), submit(t('Kaydet'))]);
  if (link) box.querySelector('header').append(tool('map', t('Haritada göster'), () => { box.close(); go('harita', link.mapId, link.nodeId); }));
  if (exists) box.querySelector('header').append(tool('delete', t('Görevi sil'), () => { box.close(); attempt(() => post('task/delete', { id: task.id })); }));
  if (!exists) title.focus();
  box.querySelector('form').addEventListener('submit', e => {
    if (!title.value.trim()) { e.preventDefault(); return; }
    const [hour, minute] = time.value.split(':').map(Number);
    const data = new FormData(e.target);
    const date = day.value ? fromIso(day.value) : null;
    saveTask({
      ...task, title: title.value, notes: notes.value, day: date, reminderMinute: time.value && date != null ? hour * 60 + minute : null,
      priority: data.get('priority'), status: data.get('status'),
    });
  });
}

// ---- Screens. Each has `el`, and may have `update()` for new data and `close()`.

const header = (title, ...actions) => h('header', { class: 'top' }, h('h1', null, title), h('div', { class: 'actions' }, actions));
const empty = (title, hint) => h('div', { class: 'empty' }, h('h2', null, title), h('p', null, hint));

function todayScreen(dayText) {
  const day = (dayText && fromIso(dayText)) ?? today();
  const now = today();
  const name = { [now]: t('Bugün'), [now + 1]: t('Yarın'), [now - 1]: t('Dün') }[day];
  const list = h('div', { class: 'scroll' });
  const ring = h('div', { class: 'day' });
  const input = h('input', { type: 'text', placeholder: t('Görev ekle'), 'aria-label': t('Görev ekle'), maxlength: 5000 });
  const page = new PageView('journal-' + day);
  const update = () => {
    const mine = store.tasks.filter(t => t.day === day).sort((a, b) => (a.status === 'DONE') - (b.status === 'DONE'));
    const overdue = day === now ? store.tasks.filter(late) : [];
    const left = mine.filter(t => t.status !== 'DONE').length;
    ring.replaceChildren(
      hud(mine.length ? (mine.length - left) / mine.length : 0, h('b', null, format(day, { day: 'numeric' })), h('span', null, format(day, { month: 'short' }))),
      h('div', null,
        h('strong', null, mine.length === 0 ? t('Bu güne görev yok') : left === 0 ? t('Hepsi bitti') : t('{0} görev kaldı', left)),
        mine.length > 0 && h('span', null, t('{0} görevin {1} tanesi bitti', mine.length, mine.length - left))));
    list.replaceChildren(
      ...(overdue.length ? [h('h3', { class: 'late' }, t('Geciken')), ...overdue.map(t => taskRow(t, true))] : []),
      ...(overdue.length && mine.length ? [h('h3', null, name ?? t('Bu gün'))] : []), ...mine.map(t => taskRow(t, false)));
  };
  const el = h('section', { class: 'screen' },
    header(long(day) + (format(day, { year: 'numeric' }) === format(now, { year: 'numeric' }) ? '' : ' ' + format(day, { year: 'numeric' })),
      name && h('span', { class: 'tag' }, name), day !== now && button(t('Bugüne dön'), () => go('bugun'), 'quiet'),
      tool('left', t('Önceki gün'), () => go('bugun', iso(day - 1))), tool('right', t('Sonraki gün'), () => go('bugun', iso(day + 1)))),
    h('div', { class: 'split' },
      h('aside', { class: 'glass tasks' }, ring, list,
        h('form', {
          class: 'quick', onsubmit: e => {
            e.preventDefault();
            const title = input.value.trim();
            if (title) { input.value = ''; saveTask({ title, day }); }
          },
        }, input, h('button', { class: 'tool', 'aria-label': t('Görevi ekle') }, icon('add')))),
      page.el));
  update();
  return { el, update, close: () => page.close(), changed: message => page.changed(message) };
}

function planScreen(view = 'hafta', at) {
  const anchor = (at && fromIso(at)) ?? today();
  const now = today();
  const body = h('div', { class: 'plan ' + view });
  const week = Array.from({ length: 7 }, (_, i) => monday(anchor) + i);
  const [year, month] = iso(anchor).split('-').map(Number);
  const first = Date.UTC(year, month - 1, 1) / 864e5;
  const last = Date.UTC(year, month, 0) / 864e5;
  const title = view === 'hafta' ? `${short(week[0])} – ${short(week[6])}` : view === 'ay' ? monthName(anchor) : t('Pano');
  const step = by => go('plan', view, iso(view === 'hafta' ? anchor + 7 * by : by < 0 ? first - 1 : last + 1));

  const drawWeek = () => week.map(day => {
    const mine = store.tasks.filter(t => t.day === day).sort((a, b) => (a.status === 'DONE') - (b.status === 'DONE'));
    const done = mine.filter(t => t.status === 'DONE').length;
    return dropTarget(h('div', { class: 'glass column' + (day === now ? ' now' : '') },
      h('button', { type: 'button', class: 'dayhead', onclick: () => go('bugun', iso(day)) },
        h('span', null, format(day, { weekday: 'short' })), h('b', null, format(day, { day: 'numeric' })),
        h('i', { class: 'meter', style: { '--part': mine.length ? done / mine.length : 0 } })),
      h('div', { class: 'scroll' }, mine.map(t => taskCard(t, false))),
      tool('add', t('{0} için görev ekle', long(day)), () => editTask({ day }))), { day });
  });
  const drawMonth = () => {
    const start = monday(first);
    const days = Array.from({ length: monday(last) + 7 - start }, (_, i) => start + i);
    return [
      days.slice(0, 7).map(d => h('span', { class: 'weekday' }, format(d, { weekday: 'short' }))),
      days.map(day => {
        const mine = store.tasks.filter(t => t.day === day);
        const open = mine.filter(t => t.status !== 'DONE').length;
        return dropTarget(h('button', {
          type: 'button', class: 'cell' + (day === now ? ' now' : '') + (day < first || day > last ? ' outside' : ''), 'aria-label': long(day),
          style: { '--heat': Math.min(open, 5) / 5 }, onclick: () => go('bugun', iso(day)),
        }, h('b', null, format(day, { day: 'numeric' })),
        mine.slice(0, mine.length > 3 ? 2 : 3).map(t => h('span', { class: 'chip' + (t.status === 'DONE' ? ' done' : ''), style: tint(taskColor(t)) }, t.title)),
        mine.length > 3 && h('small', null, `+${mine.length - 2}`)), { day });
      }),
    ];
  };
  const drawBoard = () => Object.entries(STATUS).map(([status, label]) => {
    const mine = store.tasks.filter(t => t.status === status);
    return dropTarget(h('div', { class: 'glass column lane', style: tint(STATUS_COLOR[status]) },
      h('div', { class: 'lanehead' }, h('span', null, label), h('b', null, mine.length)),
      h('div', { class: 'scroll' }, mine.map(t => taskCard(t, true))),
      button(t('Görev ekle'), () => editTask({ status }), 'quiet', 'add')), { status });
  });
  const update = () => {
    // Keeps each list where it was scrolled to.
    const tops = [...body.querySelectorAll('.scroll')].map(e => e.scrollTop);
    body.replaceChildren(...(view === 'hafta' ? drawWeek() : view === 'ay' ? drawMonth().flat() : drawBoard()));
    body.querySelectorAll('.scroll').forEach((e, i) => { e.scrollTop = tops[i] ?? 0; });
  };
  const el = h('section', { class: 'screen' },
    header(title,
      h('nav', { class: 'segments' }, [['hafta', t('Hafta')], ['ay', t('Ay')], ['pano', t('Pano')]].map(([key, label]) =>
        h('button', { type: 'button', 'aria-pressed': key === view, onclick: () => go('plan', key, at) }, label))),
      view !== 'pano' && [button(t('Bugün'), () => go('plan', view), 'quiet'), tool('left', t('Önceki'), () => step(-1)), tool('right', t('Sonraki'), () => step(1))],
      button(t('Görev'), () => editTask({}), 'main', 'add')),
    body);
  update();
  return { el, update };
}

function thumbnail(nodes) {
  if (!nodes.length) return null;
  const left = Math.min(...nodes.map(n => n.x)) - 60, right = Math.max(...nodes.map(n => n.x)) + 60;
  const top = Math.min(...nodes.map(n => n.y)) - 27, bottom = Math.max(...nodes.map(n => n.y)) + 27;
  return s('svg', { viewBox: `${left} ${top} ${right - left} ${bottom - top}`, class: 'thumb', 'aria-hidden': 'true' },
    nodes.map(n => {
      const p = nodes[n.parent];
      if (!p) return null;
      const bend = (n.x - p.x) / 2;
      return s('path', { d: `M${p.x} ${p.y}C${p.x + bend} ${p.y} ${n.x - bend} ${n.y} ${n.x} ${n.y}`, stroke: NEON[n.color % 8], fill: 'none', 'stroke-width': 4 });
    }),
    nodes.map(n => s('rect', { x: n.x - 50, y: n.y - 17, width: 100, height: 34, rx: 17, class: n.parent < 0 ? 'root' : '', fill: `url(#branch${n.color % 8})` })));
}

/** Folders below their parents with their depth, leaving out [without] and all it holds. */
const folderTree = (without, parent = null, depth = 0) => store.folders.filter(f => f.parentId === parent && f.id !== without)
  .flatMap(f => [[f, depth], ...folderTree(without, f.id, depth + 1)]);
const toFolder = id => go('harita', id && 'klasor', id);
const newFolder = (parent, label, then) => askName(t('Yeni klasör'), '', label, title => attempt(async () => {
  const { id } = await post('folder/new', { title, to: parent });
  then?.(id);
}));

/** Asks for a folder, the top (null) or a new one, made in [parent]. */
function pickFolder(title, tree, current, parent, onPick) {
  const row = (name, color, label, depth, id, onclick) => h('button', {
    type: 'button', class: 'pick', disabled: id === current, style: { '--neon': color, paddingLeft: `${12 + 22 * Math.min(depth, 6)}px` },
    onclick: () => { box.close(); onclick(); },
  }, icon(name), h('span', null, label), id === current && h('small', null, t('Şu an burada')));
  const box = dialog(title, h('div', { class: 'picks' },
    row('map', NEON[0], t('Haritalar (klasörsüz)'), 0, null, () => onPick(null)),
    tree.map(([f, depth]) => row('folder', NEON[f.color % 8], f.title, depth, f.id, () => onPick(f.id))),
    row('add', NEON[0], t('Yeni klasöre'), 0, undefined, () => newFolder(parent, t('Oluştur ve taşı'), onPick))), cancel());
}

function fetchMaps(folder) {
  const others = store.maps.filter(m => m.folder !== folder);
  if (!others.length) return dialog(t('Hangi haritalar gelsin?'), h('p', null, t('Bütün haritalar zaten bu klasörde.')), cancel(t('Tamam')));
  const box = dialog(t('Hangi haritalar gelsin?'), h('div', { class: 'picks' }, others.map(m => h('label', { class: 'pick' },
    h('input', { type: 'checkbox', value: m.id }), h('span', null, m.title), h('small', null, store.folders.find(f => f.id === m.folder)?.title)))), [cancel(), submit(t('Getir'))]);
  box.querySelector('form').addEventListener('submit', () => {
    const ids = [...box.querySelectorAll(':checked')].map(c => c.value);
    if (ids.length) attempt(() => post('map/move', { ids, to: folder }));
  });
}

const folderTools = (folder, onDeleted) => [
  tool('edit', t('Klasörün adını değiştir'), () => askName(t('Klasörün adı'), folder().title, t('Kaydet'), title => attempt(() => post('folder/rename', { id: folder().id, title })))),
  tool('move', t('Klasörü taşı'), () => pickFolder(t('"{0}" nereye taşınsın?', folder().title), folderTree(folder().id), folder().parentId, folder().parentId,
    to => attempt(() => post('folder/move', { ids: [folder().id], to })))),
  tool('delete', t('Klasörü sil'), () => confirm(t('Klasör silinsin mi?'), t('Yalnızca "{0}" klasörü silinir. İçindeki haritalar ve klasörler silinmez, bir üst düzeye taşınır.', folder().title), t('Sil'),
    () => attempt(async () => { const { id, parentId } = folder(); await post('folder/delete', { id }); onDeleted?.(parentId); }))),
];

function folderCard(folder) {
  const maps = store.maps.filter(m => m.folder === folder.id), inner = store.folders.filter(f => f.parentId === folder.id).length;
  const detail = [inner > 0 && t('{0} klasör', inner), (maps.length > 0 || !inner) && t('{0} harita', maps.length)].filter(Boolean).join(', ');
  return dropZone(h('article', { class: 'glass map folder', style: tint(folder.color % 8), draggable: 'true', ondragstart: e => drag(e, 'folder', folder.id) },
    h('button', { type: 'button', class: 'cardface', onclick: () => toFolder(folder.id) },
      h('div', { class: 'peek' }, h('i', { class: 'emblem' }, icon('folder')), h('div', null, maps.slice(0, 2).map(m => thumbnail(m.nodes)))),
      h('span', null, folder.title), h('small', null, detail)),
    h('div', { class: 'cardtools' }, folderTools(() => folder))), dropped => moveInto(dropped, folder.id));
}
const drag = (e, kind, id) => { e.dataTransfer.setData('text/plain', `${kind} ${id}`); e.dataTransfer.effectAllowed = 'move'; };
function moveInto(dropped, to) {
  const [kind, id] = dropped.split(' ');
  if (id !== to && (kind === 'map' || kind === 'folder')) attempt(() => post(kind + '/move', { ids: [id], to }));
}

function mapGrid(folderId = null) {
  let folder = store.folders.find(f => f.id === folderId);
  if (!folder) folderId = null;
  const grid = h('div', { class: 'grid maps scroll' });
  const title = h('span', null, t('Haritalar'));
  const file = h('input', {
    type: 'file', multiple: true, hidden: true, onchange: async () => {
      let failed = false;
      for (const f of [...file.files].reverse()) try { await send('map/import', f, folderId && { 'X-Folder': folderId }); } catch { failed = true; }
      file.value = '';
      if (failed) dialog(t('Dosya eklenemedi'), h('p', null, t('Harita dosyası (.mm) ya da içinde harita dosyaları olan bir .zip seçin. Mevcut haritalarınız değişmedi.')), cancel(t('Tamam')));
    },
  });
  const mapCard = map => h('article', { class: 'glass map', draggable: 'true', ondragstart: e => drag(e, 'map', map.id) },
    h('button', { type: 'button', class: 'cardface', onclick: () => go('harita', map.id) }, thumbnail(map.nodes), h('span', null, map.title)),
    h('div', { class: 'cardtools' },
      tool('move', t('{0} haritasını klasöre taşı', map.title), () => pickFolder(t('"{0}" nereye taşınsın?', map.title), folderTree(), map.folder, folderId, to => attempt(() => post('map/move', { ids: [map.id], to })))),
      tool('delete', t('{0} haritasını sil', map.title), () => confirm(t('Harita silinsin mi?'), t('"{0}" kalıcı olarak silinir. Dallardan oluşan görev ve notlar kalır.', map.title), t('Sil'),
        () => attempt(() => post('map/delete', { id: map.id }))))));
  const update = () => {
    if (folderId) {
      folder = store.folders.find(f => f.id === folderId);
      if (!folder) return toFolder(null); // Deleted elsewhere.
      title.textContent = folder.title;
    }
    const cards = [...store.folders.filter(f => f.parentId === folderId).map(folderCard), ...store.maps.filter(m => m.folder === folderId).map(mapCard)];
    grid.replaceChildren(...(cards.length ? cards : [folderId
      ? empty(t('Bu klasör boş'), t('Yeni harita ile başlayın ya da Harita getir ile var olanları buraya alın.'))
      : empty(t('Henüz harita yok'), t('Ortaya bir konu yazın, dallara ayırın; dalları göreve ya da nota çevirin.'))]));
  };
  const el = h('section', { class: 'screen' }, header(title, file,
    folderId && folderTools(() => folder, toFolder), folderId && button(t('Harita getir'), () => fetchMaps(folderId), 'quiet'),
    button(t('Dosyadan ekle'), () => file.click(), 'quiet'), button(t('Yeni klasör'), () => newFolder(folderId, t('Oluştur')), 'quiet', 'folder'),
    button(t('Yeni harita'), () => askName(t('Yeni harita'), '', t('Oluştur'), name => attempt(async () => go('harita', (await post('map/new', { title: name, to: folderId })).id))), 'main', 'add')), grid);
  // Things can also be dropped on the way back, to take them out of the folder.
  if (folderId) el.querySelector('.top').prepend(dropZone(tool('back', t('Üst klasöre dön'), () => toFolder(folder.parentId)), dropped => moveInto(dropped, folder.parentId)));
  update();
  return { update, el };
}

function mapScreen(id, focus) {
  if (!id || id === 'klasor') return mapGrid(focus);
  const view = new MapView(id, focus, {
    back: () => toFolder(store.maps.find(m => m.id === id)?.folder),
    openTask: async taskId => {
      // A task just made from a branch may be ahead of the list.
      if (!store.tasks.some(t => t.id === taskId)) await load('tasks');
      const task = store.tasks.find(t => t.id === taskId);
      if (task) editTask(task);
    },
    openPage: async pageId => {
      if (!store.pages.some(p => p.id === pageId)) await load('notes');
      const page = store.pages.find(p => p.id === pageId);
      if (page) go('notlar', page.notebookId, page.id);
    },
  });
  return { el: view.el, close: () => view.close(), changed: message => view.changed(message) };
}

function notebookGrid() {
  const grid = h('div', { class: 'grid books scroll' });
  const update = () => grid.replaceChildren(...(store.notebooks.length ? store.notebooks.map(book => {
    const count = store.pages.filter(p => p.notebookId === book.id).length;
    return h('button', { type: 'button', class: 'book', style: tint(book.color % 8), onclick: () => go('notlar', book.id) },
      h('span', { class: 'emblem' }, shape((mapIcons[book.icon] ?? mapIcons.book).path)), h('strong', null, book.title), h('small', null, t('{0} sayfa', count)));
  }) : [empty(t('Henüz defter yok'), t('Yeni defter ile bir konu açın; sayfalarına yazabilir ve çizebilirsiniz.'))]));
  update();
  return {
    update, el: h('section', { class: 'screen' }, header(t('Notlar'),
      button(t('Yeni defter'), () => askName(t('Yeni defter'), '', t('Oluştur'), title => attempt(async () => {
        const page = await post('notebook/new', { title });
        await load('notes');
        go('notlar', page.notebookId, page.id);
      })), 'main', 'add')), grid),
  };
}

function notesScreen(bookId, pageId) {
  const book = store.notebooks.find(b => b.id === bookId);
  if (!book) return notebookGrid();
  const pages = () => store.pages.filter(p => p.notebookId === bookId);
  const id = pages().some(p => p.id === pageId) ? pageId : pages()[0]?.id;
  const page = id && new PageView(id, true);
  const link = () => store.links.find(l => l.target === id);
  const toMap = tool('map', t('Haritada göster'), () => go('harita', link().mapId, link().nodeId));
  const title = h('span');
  const list = h('div', { class: 'scroll' });
  const update = () => {
    // Deleted elsewhere: leave.
    const current = store.notebooks.find(b => b.id === bookId);
    if (!current || id && !pages().some(p => p.id === id)) { show(); return; }
    title.textContent = current.title;
    toMap.hidden = !link();
    list.replaceChildren(...pages().map(p => h('button', {
      type: 'button', class: 'leaf', 'aria-current': p.id === id && 'page', onclick: () => go('notlar', bookId, p.id),
    }, p.label)));
  };
  if (page) page.tools.append(
    toMap,
    tool('delete', t('Sayfayı sil'), () => confirm(t('Sayfa silinsin mi?'), t('Sayfadaki yazı ve çizimler kalıcı olarak silinir.'), t('Sil'), () => attempt(async () => {
      page.discard();
      await post('page/delete', { id });
    }))));
  const el = h('section', { class: 'screen', style: tint(book.color % 8) },
    header(title,
      tool('edit', t('Defterin adını değiştir'), () => askName(t('Defterin adı'), title.textContent, t('Kaydet'), name => attempt(() => post('notebook/rename', { id: bookId, title: name })))),
      tool('delete', t('Defteri sil'), () => confirm(t('Defter silinsin mi?'), t('"{0}" ve içindeki {1} sayfa kalıcı olarak silinir.', title.textContent, pages().length), t('Sil'), () => attempt(async () => {
        page?.discard();
        await post('notebook/delete', { id: bookId });
        go('notlar');
      })))),
    h('div', { class: 'split narrow' },
      h('aside', { class: 'glass leaves' }, list, button(t('Sayfa ekle'), () => attempt(async () => {
        const made = await post('page/new', { id: bookId });
        await load('notes');
        go('notlar', bookId, made.id);
      }), 'quiet', 'add')),
      page ? page.el : empty(t('Bu defter boş'), t('Sayfa ekle ile başlayın.'))));
  el.querySelector('.top').prepend(tool('back', t('Defterlere dön'), () => go('notlar')));
  update();
  return { el, update, close: () => page?.close(), changed: message => page?.changed(message) };
}

// ---- The frame around them

const SECTIONS = { bugun: [t('Bugün'), 'today', todayScreen], harita: [t('Harita'), 'map', mapScreen], plan: [t('Plan'), 'plan', planScreen], notlar: [t('Notlar'), 'notes', notesScreen] };
let screen = null;
let frame = null;
let events = null;

function show() {
  if (!frame) return;
  const [name, ...rest] = location.hash.replace(/^#\/?/, '').split('/').map(decodeURIComponent);
  const key = SECTIONS[name] ? name : 'bugun';
  screen?.close?.();
  screen = SECTIONS[key][2](...rest.map(r => r || undefined));
  frame.main.replaceChildren(screen.el);
  frame.links.forEach((link, k) => k === key ? link.setAttribute('aria-current', 'page') : link.removeAttribute('aria-current'));
}

async function load(kind) {
  if (kind === 'tasks') store.tasks = await get('tasks');
  if (kind === 'maps') ({ maps: store.maps, folders: store.folders, links: store.links } = await get('maps'));
  if (kind === 'notes') ({ notebooks: store.notebooks, pages: store.pages } = await get('notes'));
}

function theme(next) {
  document.documentElement.dataset.theme = next;
  localStorage.setItem('theme', next);
}

async function enter() {
  try { await Promise.all(['tasks', 'maps', 'notes'].map(load)); } catch { return; }
  document.querySelector('.login')?.remove();
  const links = new Map(Object.entries(SECTIONS).map(([key, [label, name]]) => [key, h('a', { href: '#/' + key }, h('span', { class: 'pill' }, icon(name)), label)]));
  const swap = () => document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  const themeButton = tool(swap(), t('Açık ya da koyu görünüm'), () => { theme(swap()); themeButton.replaceChildren(icon(swap())); });
  frame = { main: h('main'), links };
  frame.el = h('div', { class: 'frame' },
    h('nav', { class: 'rail' }, [...links.values()], h('span', { class: 'space' }), themeButton,
      h('a', { class: 'tool', href: 'api/backup', download: 'ajanda-yedek.json', title: t('Yedek indir'), 'aria-label': t('Yedek indir') }, icon('download')),
      tool('logout', t('Bağlantıyı kes'), () => confirm(t('Bağlantı kesilsin mi?'), t('Bu tarayıcıdan yeniden girmek için tabletteki kod gerekir.'), t('Kes'), async () => {
        await attempt(() => post('logout', {}));
        signedOut();
      }))),
    frame.main);
  document.body.append(frame.el);
  show();
  listen();
}

function listen() {
  events?.close();
  events = new EventSource('api/events');
  let lost = false;
  const waiting = {};
  events.onmessage = async ({ data }) => {
    if (lost) { lost = false; banner(null); screen?.changed?.('again'); }
    if (data === 'beat') return;
    if (data.startsWith('language ')) {
      // Leaving the screen first saves what is being written.
      if (data !== 'language ' + lang.code) { screen?.close?.(); setTimeout(() => location.reload(), 600); }
      return;
    }
    if (/^(map|page) /.test(data)) { screen?.changed?.(data); return; }
    if (waiting[data]) { waiting[data] = 'again'; return; }
    do { // Changes arriving during a load make one more.
      waiting[data] = 'now';
      try { await load(data); } catch { break; }
      screen?.update?.();
    } while (waiting[data] === 'again');
    waiting[data] = null;
  };
  events.onerror = () => {
    lost = true;
    banner(t('Tablete ulaşılamıyor. Ajanda\'da web bağlantısının açık olduğuna bakın; bağlanınca kendiliğinden sürer.'));
    // A refusal ends the stream for good, unlike a lost connection.
    if (events.readyState === EventSource.CLOSED) setTimeout(() => get('tasks').then(listen, () => {}), 3000);
  };
}

function signedOut() {
  events?.close();
  screen?.close?.();
  screen = null;
  frame?.el.remove();
  frame = null;
  banner(null);
  document.querySelectorAll('dialog').forEach(d => d.close());
  if (document.querySelector('.login')) return;
  const code = h('input', {
    type: 'text', inputmode: 'numeric', autocomplete: 'one-time-code', maxlength: 7, placeholder: '000 000', 'aria-label': t('Tabletteki 6 haneli kod'), required: true, autofocus: true,
  });
  const note = h('p', { class: 'late', role: 'alert' });
  const button = h('button', { class: 'button main' }, t('Bağlan'));
  document.body.append(h('div', { class: 'login' }, h('form', {
    class: 'glass', onsubmit: async e => {
      e.preventDefault();
      button.disabled = true;
      note.textContent = '';
      try { await post('login', { code: code.value }); await enter(); } catch (error) {
        note.textContent = error.status === 403 ? t('Kod doğru değil. Tablette şu an görünen kodu yazın.') : t('Tablete ulaşılamadı. Yeniden deneyin.');
        code.select();
      }
      button.disabled = false;
    },
  }, hud(.72, icon('map')), h('h1', null, 'Ajanda'), h('p', null, t('Tablette Web bağlantısı ekranında görünen kodu yazın.')), code, button, note)));
  code.focus();
}

theme(localStorage.getItem('theme') ?? 'dark');
document.body.append(s('svg', { width: 0, height: 0, class: 'defs', 'aria-hidden': 'true' }, s('defs', null, COLORS.map((c, i) =>
  s('linearGradient', { id: 'branch' + i, x1: 0, y1: 0, x2: 1, y2: 1 }, s('stop', { offset: 0, 'stop-color': c }), s('stop', { offset: 1, 'stop-color': ENDS[i] }))))));
net.onSignedOut = signedOut;
addEventListener('hashchange', show);
enter();
