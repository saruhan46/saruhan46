// A page of writing and ink, 720 units wide at any size so that both stay aligned with the tablet.
import { listKind, shiftList, toggleList, typedInList } from './lists.js';
import { Failure, attempt, dialog, get, h, icon, post, s, shape, t, tool, banner } from './ui.js';

const WIDTH = 720;
const PAPERS = { LINED: t('Çizgili'), GRID: t('Kareli'), DOTTED: t('Noktalı'), BLANK: t('Düz') };
const WIDTHS = [[1.6, t('İnce')], [2.6, t('Orta')], [4.5, t('Kalın')]];
const LISTS = [['BULLET', 'bullets', t('Madde işaretleri')], ['NUMBER', 'numbers', t('Numaralandırma')], ['OUTLINE', 'tidy', t('Çok düzeyli liste')]];
/** How far ink can go; the page itself has no end. */
const FAR = 999_000;
const INKS = [t('Mürekkep'), t('Mavi'), t('Kırmızı'), t('Yeşil'), t('Turuncu')];
const ERASER = 'M16.24,3.56l4.95,4.94c0.78,0.79 0.78,2.05 0,2.84L12,20.53c-1.56,1.56 -4.09,1.56 -5.66,0L2.81,17c-0.78,-0.79 -0.78,-2.05 0,-2.84l10.6,-10.6c0.79,-0.78 2.05,-0.78 2.83,0zM4.22,15.58l3.54,3.53c0.78,0.79 2.04,0.79 2.83,0l3.53,-3.53 -4.95,-4.95 -4.95,4.95z';
const TEXT = 'M5,4v3h5.5v12h3V7H19V4z';
/** Chosen once for all pages. */
const pen = { tool: 'text', color: 0, width: 2.6 };

// ---- Ink, drawn as the app draws it

function decode(text) {
  const bytes = Uint8Array.from(atob(text), c => c.charCodeAt(0));
  const view = new DataView(bytes.buffer);
  return Array.from({ length: bytes.length / 12 | 0 }, (_, i) => [view.getFloat32(i * 12), view.getFloat32(i * 12 + 4), view.getFloat32(i * 12 + 8)]);
}
function encode(points) {
  const view = new DataView(new ArrayBuffer(points.length * 12));
  points.forEach((p, i) => p.forEach((v, k) => view.setFloat32(i * 12 + k * 4, v)));
  let text = '';
  for (const b of new Uint8Array(view.buffer)) text += String.fromCharCode(b);
  return btoa(text);
}
const n = v => v.toFixed(2);
function smooth(points) {
  let d = '';
  for (let i = 1; i < points.length - 1; i++) {
    const [a, b] = [points[i], points[i + 1]];
    d += `Q${n(a[0])} ${n(a[1])} ${n((a[0] + b[0]) / 2)} ${n((a[1] + b[1]) / 2)}`;
  }
  return points.length > 1 ? d + `L${n(points.at(-1)[0])} ${n(points.at(-1)[1])}` : d;
}
const centre = points => `M${n(points[0][0])} ${n(points[0][1])}` + (points.length === 1 ? 'h.1' : smooth(points));
function outline(points, width) {
  const half = p => width * (.45 + 1.1 * p[2]) / 2;
  const cap = p => { const r = half(p); return `M${n(p[0] - r)} ${n(p[1])}a${n(r)} ${n(r)} 0 1 1 ${n(2 * r)} 0a${n(r)} ${n(r)} 0 1 1 ${n(-2 * r)} 0Z`; };
  if (points.length === 1) return cap(points[0]);
  const left = [], right = [];
  points.forEach((p, i) => {
    const a = points[Math.max(i - 1, 0)], b = points[Math.min(i + 1, points.length - 1)];
    const length = Math.max(Math.hypot(b[0] - a[0], b[1] - a[1]), .001);
    const x = (b[1] - a[1]) / length * half(p), y = -(b[0] - a[0]) / length * half(p);
    left.push([p[0] + x, p[1] + y]);
    right.unshift([p[0] - x, p[1] - y]);
  });
  return cap(points[0]) + cap(points.at(-1)) + `M${n(left[0][0])} ${n(left[0][1])}` + smooth(left) + `L${n(right[0][0])} ${n(right[0][1])}` + smooth(right) + 'Z';
}
function hits(points, x, y, radius) {
  if (points.length === 1) return Math.hypot(points[0][0] - x, points[0][1] - y) <= radius;
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]];
    const dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy;
    const t = l ? Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy) / l)) : 0;
    if (Math.hypot(a[0] + t * dx - x, a[1] + t * dy - y) <= radius) return true;
  }
  return false;
}
const paint = stroke => stroke.highlighter
  ? s('path', { d: centre(stroke.list), class: 'marker ink' + stroke.color, 'stroke-width': stroke.width * 6 })
  : s('path', { d: outline(stroke.list, stroke.width), class: 'pen ink' + stroke.color });

export class PageView {
  constructor(id, titled) {
    Object.assign(this, { id, strokes: [], revision: -1, waiting: 0, chain: Promise.resolve(), dirty: {}, timers: {} });
    this.text = h('textarea', { 'aria-label': t('Sayfa metni'), placeholder: t('Yazmak için tıklayın'), spellcheck: 'false', oninput: e => this.typing(e), onkeydown: e => this.key(e), onblur: () => this.flush() });
    this.title = titled && h('input', { type: 'text', class: 'pagetitle', placeholder: t('Başlık'), 'aria-label': t('Sayfa başlığı'), maxlength: 1000, oninput: () => this.later('title', this.title.value), onblur: () => this.flush() });
    this.ink = s('svg', { class: 'ink', 'aria-hidden': 'true' });
    this.live = s('g');
    this.sheet = h('div', { class: 'sheet' }, h('div', { class: 'lines' }), this.text, this.ink);
    this.frame = h('div', { class: 'paper', 'data-loading': true }, h('div', { class: 'holder' }, this.sheet));
    this.tools = h('span', { class: 'extra' });
    this.bar = h('div', { class: 'pagebar' });
    this.el = h('div', { class: 'page' }, titled ? h('div', { class: 'titlebar' }, this.title, this.tools) : null, this.bar, this.frame);
    // The journal keeps its width, as in the app, where swiping sideways turns to another day.
    this.wide = !id.startsWith('journal-');
    this.frame.classList.toggle('wide', this.wide);
    this.frame.addEventListener('scroll', () => this.size(), { passive: true });
    this.marks = () => { if (document.activeElement === this.text) this.mark(); };
    document.addEventListener('selectionchange', this.marks);
    this.toolbar();
    this.sizer = new ResizeObserver(() => this.stretch());
    this.sizer.observe(this.frame);
    this.sheet.addEventListener('pointerdown', e => this.down(e), true);
    // A pen draws even while typing is chosen, as on the tablet.
    this.sheet.addEventListener('touchstart', e => { if (this.active != null || e.touches[0]?.touchType === 'stylus') e.preventDefault(); }, { passive: false });
    this.load();
  }

  async load() {
    try {
      const view = await get('page/' + encodeURIComponent(this.id));
      if (this.closed) return;
      this.adopt(view);
      this.frame.removeAttribute('data-loading');
    } catch (e) { if (!(e instanceof Failure)) throw e; }
  }

  adopt(view) {
    this.revision = view.revision;
    [this.canUndo, this.canRedo, this.paper] = [view.canUndo, view.canRedo, view.paper];
    this.sheet.dataset.paper = view.paper;
    // What is being typed here wins; it is on its way.
    if (this.dirty.text === undefined && this.text.value !== view.text) {
      const at = this.text.selectionEnd;
      this.text.value = view.text;
      if (document.activeElement === this.text) this.text.setSelectionRange(at, at);
    }
    if (this.title && this.dirty.title === undefined && this.title.value !== view.title) this.title.value = view.title;
    if (view.strokes) {
      const known = new Map(this.strokes.map(k => [k.id, k]));
      this.strokes = view.strokes.map(k => known.get(k.id) ?? { ...k, list: decode(k.points) });
      this.redraw();
    }
    this.last = this.typed();
    this.toolbar();
    this.stretch();
  }
  redraw() { this.ink.replaceChildren(...this.strokes.map(k => k.el ??= paint(k)), this.live); }

  /** Takes news of a change made on the tablet or in another window. */
  changed(message) {
    const [kind, id, revision] = message.split(' ');
    if (message === 'again' || kind === 'page' && id === this.id && revision > this.revision && !this.waiting) this.load();
  }

  edit(op, more, options) {
    this.waiting++;
    return this.chain = this.chain.then(() => attempt(async () => {
      try {
        const view = await post('page/edit', { id: this.id, op, ...more }, options);
        if (this.closed) return view;
        // Someone else's change came in between, so the ink has to be fetched too.
        const missed = !view.strokes && view.revision > this.revision + 1;
        this.adopt(view);
        if (missed && this.waiting === 1) this.load();
        return view;
      } finally { this.waiting--; }
    }));
  }
  later(what, value) {
    this.dirty[what] = value;
    clearTimeout(this.timers[what]);
    this.timers[what] = setTimeout(() => this.flush(), 350);
  }
  flush(options) {
    for (const [what, value] of Object.entries(this.dirty)) {
      if (this.sending?.[what] === value) continue;
      this.sending = { ...this.sending, [what]: value };
      this.edit(what, { text: value }, options).then(done => {
        delete this.sending[what];
        if (this.dirty[what] === value && done) delete this.dirty[what];
        // Not delivered: keep it and try again rather than lose it.
        else if (!done && this.dirty[what] !== undefined && !this.gone) this.timers[what] = setTimeout(() => this.flush(), 3000);
      });
    }
  }
  close() { this.flush({ keepalive: this.text.value.length < 15_000 }); this.closed = true; this.sizer.disconnect(); document.removeEventListener('selectionchange', this.marks); }
  /** For a page about to be deleted: nothing more is sent. */
  discard() { this.dirty = {}; this.gone = true; Object.values(this.timers).forEach(clearTimeout); }

  // ---- Writing

  typed() { return { text: this.text.value, start: this.text.selectionStart, end: this.text.selectionEnd }; }
  typing(e) {
    if (this.showing) return;
    const now = this.typed();
    // Undoing brings back a text as it was, lists and all.
    if (!e.isComposing && !e.inputType?.startsWith('history')) this.show(typedInList(now, this.last ?? now));
    this.last = this.typed();
    this.later('text', this.text.value);
    this.stretch();
    this.mark();
  }
  /** Changes the text the way typing does, so that the browser can undo it. */
  show({ text, start, end }) {
    const old = this.text.value;
    if (text !== old) {
      let a = 0, z = 0;
      while (a < Math.min(text.length, old.length) && text[a] === old[a]) a++;
      while (z < Math.min(text.length, old.length) - a && text.at(-1 - z) === old.at(-1 - z)) z++;
      const more = text.slice(a, text.length - z);
      this.showing = true;
      this.text.setSelectionRange(a, old.length - z);
      if (!document.execCommand(more ? 'insertText' : 'delete', false, more) || this.text.value !== text) this.text.value = text;
      this.showing = false;
    }
    this.text.setSelectionRange(start, end);
  }
  list(change) {
    if (this.revision < 0) return;
    if (pen.tool !== 'text') { pen.tool = 'text'; this.toolbar(); }
    this.text.focus({ preventScroll: true });
    this.show(change(this.typed()));
    this.last = this.typed();
    this.later('text', this.text.value);
    this.stretch();
    this.mark();
  }
  key(e) {
    // Elsewhere the key goes on to the next field as usual.
    if (e.key !== 'Tab' || e.ctrlKey || e.altKey || e.metaKey || !listKind(this.typed())) return;
    e.preventDefault();
    this.list(typed => shiftList(typed, e.shiftKey ? -1 : 1));
  }
  mark() {
    const kind = listKind(this.typed());
    this.lists?.forEach((button, i) => i < LISTS.length ? button.setAttribute('aria-pressed', LISTS[i][0] === kind) : button.disabled = !kind);
  }

  // ---- Size

  stretch() {
    if (!this.frame.clientWidth) return;
    this.end = this.strokes.reduce(([x, y], k) => {
      k.end ??= k.list.reduce((a, p) => [Math.max(a[0], p[0]), Math.max(a[1], p[1])], [0, 0]);
      return [Math.max(x, k.end[0]), Math.max(y, k.end[1])];
    }, [0, 0]);
    this.text.style.height = '0';
    this.words = this.text.scrollHeight;
    this.text.style.height = this.words + 'px';
    this.size(true);
  }
  /** The page reaches past its contents and past what is in view, so that scrolling never meets an end. */
  size(always) {
    const { clientWidth, clientHeight, scrollLeft, scrollTop } = this.frame, scale = clientWidth / WIDTH;
    if (!scale || !this.end) return;
    const reach = (at, view, contents) => Math.ceil(Math.max(contents + view / 2, (Math.floor(at / view) + 2) * view));
    const view = clientHeight / scale;
    const width = this.wide ? reach(scrollLeft / scale, WIDTH, this.end[0]) : WIDTH;
    const height = reach(scrollTop / scale, view, Math.max(this.end[1], this.words - view / 2));
    if (!always && width === this.width && height === this.height) return;
    Object.assign(this, { width, height, scale });
    Object.assign(this.sheet.style, { width: width + 'px', height: height + 'px', transform: `scale(${scale})` });
    this.text.style.minHeight = height + 'px';
    Object.assign(this.sheet.parentElement.style, { width: width * scale + 'px', height: height * scale + 'px' });
    this.ink.setAttribute('viewBox', `0 0 ${width} ${height}`);
  }

  toolbar() {
    const pick = change => () => { Object.assign(pen, change); this.toolbar(); };
    const choose = (key, name, label) => tool(name, label, pick({ tool: key }), { 'aria-pressed': pen.tool === key });
    this.sheet.dataset.tool = pen.tool;
    this.bar.replaceChildren(
      choose('text', shape(TEXT), t('Yazı')), choose('pen', 'edit', t('Kalem')), choose('marker', 'marker', t('Fosforlu kalem')), choose('eraser', shape(ERASER), t('Silgi')), h('i', { class: 'divider' }),
      ...INKS.map((name, i) => h('button', { type: 'button', class: 'dot ink' + i, title: name, 'aria-label': name, 'aria-pressed': pen.color === i,
        onclick: pick({ color: i, tool: pen.tool === 'marker' ? 'marker' : 'pen' }) })),
      h('select', { 'aria-label': t('Kalınlık'), title: t('Kalınlık'), onchange: e => { pen.width = +e.target.value; } }, WIDTHS.map(([w, name]) => h('option', { value: w, selected: w === pen.width }, name))),
      h('i', { class: 'divider' }),
      tool('undo', t('Çizimi geri al'), () => this.edit('undo'), { disabled: !this.canUndo }), tool('redo', t('Çizimi yinele'), () => this.edit('redo'), { disabled: !this.canRedo }),
      h('select', { 'aria-label': t('Kâğıt'), title: t('Kâğıt'), onchange: e => this.edit('paper', { paper: e.target.value }) }, Object.entries(PAPERS).map(([key, name]) => h('option', { value: key, selected: key === this.paper }, name))),
      h('i', { class: 'divider' }), ...this.lists = [
        ...LISTS.map(([kind, name, label]) => tool(name, label, () => this.list(typed => toggleList(typed, kind)))),
        tool('outdent', t('Girintiyi azalt'), () => this.list(typed => shiftList(typed, -1))), tool('indent', t('Girintiyi artır'), () => this.list(typed => shiftList(typed, 1))),
      ]);
    this.mark();
  }

  down(e) {
    const stylus = e.pointerType === 'pen';
    if (this.revision < 0 || this.active != null || e.button > 0 && !stylus || pen.tool === 'text' && !stylus) return;
    e.preventDefault();
    e.stopPropagation();
    this.active = e.pointerId;
    const erasing = pen.tool === 'eraser' || stylus && (e.buttons & 0x22) !== 0; // Eraser end or side button.
    const marker = pen.tool === 'marker';
    const { color, width } = pen;
    const box = this.sheet.getBoundingClientRect();
    const points = [], gone = new Set();
    const shown = s('path', { class: `${marker ? 'marker' : 'pen'} ink${color}`, 'stroke-width': width * 6 });
    if (!erasing) this.live.append(shown);
    const put = ev => {
      const at = this.sheet.getBoundingClientRect();
      for (const c of ev.getCoalescedEvents?.().length ? ev.getCoalescedEvents() : [ev]) {
        const p = [Math.min(this.wide ? FAR : 780, Math.max(-40, (c.clientX - at.left) / this.scale)), Math.min(FAR, Math.max(-40, (c.clientY - at.top) / this.scale)), stylus ? Math.min(1, c.pressure) : .5];
        if (erasing) for (const k of this.strokes) {
          if (!gone.has(k.id) && hits(k.list, p[0], p[1], 10 + k.width / 2)) { gone.add(k.id); k.el.remove(); }
        } else if (!points.length || Math.hypot(points.at(-1)[0] - p[0], points.at(-1)[1] - p[1]) > .8) points.push(p);
      }
      if (!erasing) shown.setAttribute('d', marker ? centre(points) : outline(points, width));
    };
    const move = ev => { if (ev.pointerId === this.active) { ev.preventDefault(); put(ev); } };
    const up = async ev => {
      if (ev.pointerId !== this.active) return;
      this.active = null;
      ['pointermove', 'pointerup', 'pointercancel'].forEach((name, i) => removeEventListener(name, i ? up : move));
      if (erasing) {
        if (!gone.size) return;
        this.strokes = this.strokes.filter(k => !gone.has(k.id));
        if (!await this.edit('erase', { strokes: [...gone] })) this.load();
        return;
      }
      const list = points.slice(0, 20_000);
      const done = await this.edit('draw', { points: encode(list), color, width, highlighter: marker });
      shown.remove();
      if (done?.drawn && !this.strokes.some(k => k.id === done.drawn.id)) { this.strokes.push({ ...done.drawn, list }); this.redraw(); this.stretch(); }
    };
    addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    put(e);
  }
}
