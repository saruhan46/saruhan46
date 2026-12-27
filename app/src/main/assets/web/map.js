// One mind map. The tablet does the editing and layout; this draws what it sends.
import { COLORS, NEON, attempt, cancel, confirm, dialog, get, h, icon, icons, mapIcons, neonEnd, post, s, shape, t, tool, button } from './ui.js';

const PAD = 18, HANDLE = 11, PICTURE = 32;
const still = matchMedia('(prefers-reduced-motion: reduce)');
const curve = (a, b) => { const bend = (b[0] - a[0]) / 2; return `M${a[0]} ${a[1]}C${a[0] + bend} ${a[1]} ${b[0] - bend} ${b[1]} ${b[0]} ${b[1]}`; };

export class MapView {
  constructor(id, focus, nav) {
    Object.assign(this, { id, focus, nav, zoom: 1, pan: [0, 0], selected: null, at: new Map(), chain: Promise.resolve(), waiting: 0 });
    this.world = s('g');
    this.svg = s('svg', { class: 'canvas', tabindex: 0, role: 'application', 'aria-label': t('Zihin haritası') }, this.world);
    this.title = h('h1');
    this.undo = tool('undo', t('Geri al'), () => this.edit('undo'));
    this.redo = tool('redo', t('Yinele'), () => this.edit('redo'));
    this.bar = h('div', { class: 'bar glass', hidden: true });
    this.stage = h('div', { class: 'stage' }, this.svg, h('div', { class: 'corner' }, tool('fit', t('Haritayı sığdır'), () => this.fit())), this.bar);
    this.el = h('section', { class: 'screen mapscreen' },
      h('header', { class: 'top' }, tool('back', t('Haritalara dön'), nav.back), this.title,
        h('div', { class: 'actions' }, this.undo, this.redo, tool('tidy', t('Dalları yerleştir'), () => this.edit('tidy')))), this.stage);
    this.svg.addEventListener('pointerdown', e => this.down(e));
    this.svg.addEventListener('wheel', e => {
      e.preventDefault();
      if (e.ctrlKey || !e.shiftKey && Math.abs(e.deltaX) < 1) this.zoomBy(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0015)), e);
      else { this.pan[0] -= e.deltaX || e.deltaY; this.pan[1] -= e.deltaX ? e.deltaY : 0; this.move(); }
    }, { passive: false });
    this.svg.addEventListener('keydown', e => this.key(e));
    this.open();
  }

  async open() {
    try {
      let view = await get('map/' + encodeURIComponent(this.id));
      if (this.focus) view = await post('map/edit', { id: this.id, op: 'reveal', node: this.focus }).catch(() => view);
      if (this.closed) return;
      this.adopt(view, false);
      this.fit();
      const node = this.focus && this.node(this.focus);
      if (node) { this.zoom = 1; this.centre(node); this.select(node.id); }
      this.svg.focus({ preventScroll: true });
    } catch (e) {
      if (e.status === 404 && !this.closed) this.nav.back();
      else if (e.status === undefined) throw e;
    }
  }
  close() { this.closed = true; cancelAnimationFrame(this.frame); }

  /** Takes news of a change made on the tablet or in another window. */
  async changed(message) {
    const [kind, id, revision] = message.split(' ');
    if (message !== 'again' && (kind !== 'map' || id !== this.id || revision <= this.view?.revision) || this.waiting || !this.view) return;
    try { const view = await get('map/' + encodeURIComponent(this.id)); if (!this.closed && !this.waiting) this.adopt(view); }
    catch (e) { if (e.status === 404) this.nav.back(); }
  }

  /** Edits go one after another, so each builds on the last. */
  edit(op, more) {
    this.waiting++;
    return this.chain = this.chain.then(() => attempt(async () => {
      try { const view = await post('map/edit', { id: this.id, op, ...more }); this.adopt(view, true, op === 'toggle' && more.node); return view; }
      finally { this.waiting--; }
    }));
  }

  node(id) { return this.view.nodes.find(n => n.id === id); }

  /** Shows a new state, gliding there. [hold] keeps that branch still on screen. */
  adopt(view, glide = true, hold) {
    const from = this.at;
    const before = this.view;
    this.view = view;
    this.title.textContent = view.title;
    this.undo.disabled = !view.canUndo;
    this.redo.disabled = !view.canRedo;
    const old = hold && from.get(hold), now = hold && this.node(hold);
    if (old && now) { this.pan[0] += (old[0] - now.x) * this.zoom; this.pan[1] += (old[1] - now.y) * this.zoom; }
    const shift = old && now ? [now.x - old[0], now.y - old[1]] : [0, 0];
    const target = new Map(view.nodes.map(n => [n.id, [n.x, n.y]]));
    const start = new Map(view.nodes.map(n => {
      const known = from.get(n.id) ?? from.get(n.parentId);
      return [n.id, known ? [known[0] + shift[0], known[1] + shift[1]] : [n.x, n.y]];
    }));
    this.draw();
    if (this.selected && !this.node(this.selected)) this.selected = null;
    this.select(this.selected);
    cancelAnimationFrame(this.frame);
    if (!glide || !before || still.matches) { this.at = target; this.place(); }
    else {
      const begun = performance.now();
      const step = time => {
        const t = Math.min((time - begun) / 380, 1);
        const k = 1 - (1 - Math.max(t, 0)) ** 3;
        this.at = new Map([...target].map(([id, b]) => { const a = start.get(id); return [id, [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]]; }));
        this.place();
        if (t < 1) this.frame = requestAnimationFrame(step);
      };
      this.at = start;
      this.place();
      this.frame = requestAnimationFrame(step);
    }
    if (now && !now.collapsed) this.reveal(now);
    this.move();
  }

  // ---- Drawing

  draw() {
    const nodes = this.view.nodes;
    const root = nodes.find(n => !n.parentId);
    const byId = new Map(nodes.map(n => [n.id, n]));
    this.links = [];
    this.groups = new Map();
    const links = nodes.filter(n => n.parentId).map(n => {
      const main = n.parentId === root.id;
      const width = main ? 4.5 : 2.5;
      const gradient = s('linearGradient', { id: 'link-' + n.id, gradientUnits: 'userSpaceOnUse' },
        s('stop', { offset: 0, 'stop-color': neonEnd(n.color), class: 'far' }), s('stop', { offset: 1, 'stop-color': NEON[n.color] }));
      const path = (cls, w, more) => s('path', { class: cls, 'stroke-width': w, stroke: NEON[n.color], ...more });
      const paths = [path('halo', width * 4.4), path('halo', width * 2.2), path('line', width, { stroke: `url(#link-${n.id})` })];
      const delay = { style: { animationDelay: -(n.number * .74) + 's' } };
      const sparks = [path('spark glow', 9, delay), path('spark', 3, { ...delay, stroke: '#fff' })];
      const group = s('g', { class: 'link' + (main ? ' main' : '') }, gradient, paths, sparks);
      this.links.push({ node: n, parent: byId.get(n.parentId), gradient, paths: [...paths, ...sparks], group });
      return group;
    });
    const boxes = nodes.map(n => {
      const group = s('g', { class: 'node ' + (n === root ? 'root' : n.parentId === root.id ? 'main' : 'sub'), 'data-id': n.id, style: { '--color': COLORS[n.color], '--neon': NEON[n.color] } },
        this.box(n, root));
      this.groups.set(n.id, group);
      return group;
    });
    this.hub = this.emblem(root);
    this.world.replaceChildren(this.aurora ??= s('g', { class: 'aurora' }, [[0, -420, -160], [4, 420, -120], [2, 0, 260]].map(([c, x, y]) => [
      s('radialGradient', { id: 'aurora' + c }, s('stop', { offset: 0, 'stop-color': NEON[c] }), s('stop', { offset: 1, 'stop-color': NEON[c], 'stop-opacity': 0 })),
      s('circle', { cx: x, cy: y, r: 620, fill: `url(#aurora${c})` })])), ...links, this.hub, ...boxes);
    // The tablet measured the words in its own font; squeeze any that come out wider here.
    const wide = [];
    for (const n of nodes) {
      const room = n.w - 2 * PAD - (n === root ? 16 : 0) - (n.picture ? PICTURE : 0) - 24 * (!!n.task + !!n.page);
      for (const t of this.groups.get(n.id).querySelectorAll('.text')) if (t.getComputedTextLength() > room + 1) wide.push([t, room]);
    }
    for (const [t, room] of wide) { t.setAttribute('textLength', room); t.setAttribute('lengthAdjust', 'spacingAndGlyphs'); }
  }

  box(n, root) {
    const top = n === root, main = n.parentId === root.id;
    const [w, hh] = [n.w, n.h];
    const r = top ? hh / 2 : main ? Math.min(hh / 2, 24) : 14;
    const rect = (by, props) => s('rect', { x: -w / 2 - by, y: -hh / 2 - by, width: w + 2 * by, height: hh + 2 * by, rx: r + by, ...props });
    const parts = [
      main && [1, 2, 3].map(i => rect(i * 2.5, { class: 'glow' })), rect(6, { class: 'ring' }),
      rect(0, { class: 'face', fill: main ? `url(#branch${n.color})` : null }),
    ];
    let x = -w / 2 + PAD + (top ? 8 : 0);
    if (n.picture) {
      const at = -w / 2 + PAD - 4 + PICTURE / 2 - 3;
      if (main) parts.push(s('circle', { cx: at, r: 14, class: 'disc' }));
      const size = main ? 18 : 20;
      if (n.icon) parts.push(s('path', { d: mapIcons[n.icon].path, class: 'picture', transform: `translate(${at - size / 2} ${-size / 2}) scale(${size / 24})` }));
      else parts.push(s('text', { x: at, y: 4.5, class: 'number' }, n.number));
      x += PICTURE;
    }
    const line = top ? 27 : 21, size = top ? 22 : 16;
    n.lines.forEach((text, i) => parts.push(s('text', { x, y: (i - n.lines.length / 2 + .5) * line + size * .35, class: 'text' }, text)));
    let end = w / 2 - PAD;
    for (const [id, name, open] of [[n.page, 'note', this.nav.openPage], [n.task, 'addtask', this.nav.openTask]]) {
      if (!id) continue;
      parts.push(s('g', {
        class: 'badge', transform: `translate(${end - 20} -10)`,
        onclick: () => { if (!this.moved) open(id); },
      }, s('rect', { width: 20, height: 20, fill: 'transparent' }), s('path', { d: icons.ui[name], transform: 'scale(.833)' })));
      end -= 24;
    }
    if (!top && n.kids) {
      const side = n.x < this.view.nodes.find(p => p.id === n.parentId).x ? -1 : 1;
      parts.push(s('g', { class: 'handle', transform: `translate(${side * (w / 2 + HANDLE + 3)} 0)` },
        s('circle', { r: 20, fill: 'transparent' }), s('circle', { r: HANDLE + 4, class: 'halo' }), s('circle', { r: HANDLE }), s('text', { y: 4 }, n.collapsed ? n.kids : '−')));
    }
    return parts;
  }

  emblem(root) {
    const [w, hh] = [root.w, root.h];
    const ring = (by, props) => s('rect', { x: -w / 2 - by, y: -hh / 2 - by, width: w + 2 * by, height: hh + 2 * by, rx: hh / 2 + by, ...props });
    const picture = root.ownIcon === '' ? null : mapIcons[root.icon ?? 'hub'];
    const arc = (r, from, length) => {
      const p = a => `${r * Math.cos(a * Math.PI / 180)} ${r * Math.sin(a * Math.PI / 180)}`;
      return `M${p(from)}A${r} ${r} 0 0 1 ${p(from + length)}`;
    };
    return s('g', { class: 'hub' },
      s('linearGradient', { id: 'hubline', gradientUnits: 'userSpaceOnUse', x1: -w / 2, x2: w / 2 },
        s('stop', { offset: 0, 'stop-color': NEON[0] }), s('stop', { offset: .5, 'stop-color': NEON[2] }), s('stop', { offset: 1, 'stop-color': NEON[4] })),
      ring(5, { 'stroke-width': 10, opacity: .22 }), ring(5, { 'stroke-width': 2 }), ring(13, { 'stroke-width': 2.5, class: 'run', 'stroke-dasharray': '70 40 8 40' }),
      ring(20, { 'stroke-width': 1.2, opacity: .55, class: 'run back', 'stroke-dasharray': '3 11' }),
      picture && s('g', { transform: `translate(0 ${-hh / 2 - 66})` },
        s('path', { d: 'M0 31V52', 'stroke-width': 2 }), s('circle', { r: 48, class: 'bloom' }), s('circle', { r: 31, class: 'plate' }),
        s('g', { class: 'turn' }, [0, 120, 240].map((a, i) => s('path', { d: arc(37, a, 70), stroke: NEON[i === 1 ? 4 : 0], 'stroke-width': 2.6 }))),
        s('g', { class: 'turn back' }, [0, 120, 240].map(a => s('path', { d: arc(43, a, 34), stroke: NEON[2], 'stroke-width': 1.6 }))),
        s('path', { d: picture.path, class: 'sign', transform: 'translate(-17 -17) scale(1.4167)' })));
  }

  /** Puts everything where `at` says. */
  place() {
    const drag = this.drag;
    const at = n => { const [x, y] = this.at.get(n.id); return drag?.ids.has(n.id) ? [x + drag.by[0], y + drag.by[1]] : [x, y]; };
    for (const { node, parent, gradient, paths } of this.links) {
      const a = at(parent), b = at(node);
      const side = b[0] < a[0] ? -1 : 1;
      const from = parent.parentId ? [a[0] + side * parent.w / 2, a[1]] : a;
      const to = [b[0] - side * node.w / 2, b[1]];
      const d = curve(from, to);
      paths.forEach(p => p.setAttribute('d', d));
      gradient.setAttribute('x1', from[0]); gradient.setAttribute('y1', from[1]);
      gradient.setAttribute('x2', to[0]); gradient.setAttribute('y2', to[1]);
    }
    for (const n of this.view.nodes) this.groups.get(n.id).setAttribute('transform', `translate(${at(n).join(' ')})`);
    const root = this.view.nodes.find(n => !n.parentId);
    this.hub.setAttribute('transform', `translate(${at(root).join(' ')})`);
  }

  // ---- Moving about

  move() {
    this.world.setAttribute('transform', `translate(${this.pan[0]} ${this.pan[1]}) scale(${this.zoom})`);
    let step = 40 * this.zoom;
    while (step < 28) step *= 2;
    this.stage.style.setProperty('--step', step + 'px');
    this.stage.style.setProperty('--x', this.pan[0] + 'px');
    this.stage.style.setProperty('--y', this.pan[1] + 'px');
    this.placeField();
  }
  size() { const box = this.stage.getBoundingClientRect(); return [box.width, box.height, box]; }
  zoomBy(factor, e) {
    const [, , box] = this.size();
    const x = e.clientX - box.left, y = e.clientY - box.top;
    const next = Math.min(3, Math.max(.2, this.zoom * factor));
    this.pan = [x - (x - this.pan[0]) * next / this.zoom, y - (y - this.pan[1]) * next / this.zoom];
    this.zoom = next;
    this.move();
  }
  fit() {
    const all = this.view.nodes, [w, hh] = this.size();
    const left = Math.min(...all.map(n => n.x - n.w / 2)), right = Math.max(...all.map(n => n.x + n.w / 2));
    const top = Math.min(...all.map(n => n.y - n.h / 2)), bottom = Math.max(...all.map(n => n.y + n.h / 2));
    this.zoom = Math.max(.2, Math.min(w / (right - left + 120), hh / (bottom - top + 200), 1.15));
    this.pan = [w / 2 - (left + right) / 2 * this.zoom, hh / 2 - (top + bottom) / 2 * this.zoom];
    this.move();
  }
  centre(n) { const [w, hh] = this.size(); this.pan = [w / 2 - n.x * this.zoom, hh / 2 - n.y * this.zoom]; this.move(); }

  /** Slides just enough to show what a branch opened, without pushing the branch itself off the other edge. */
  reveal(n) {
    const all = [n, ...this.view.nodes.filter(k => k.parentId === n.id)];
    const [w, hh] = this.size();
    const shift = (low, high, own, ownEnd, from, to) => high > to ? Math.max(to - high, Math.min(from - own, 0)) : low < from ? Math.min(from - low, Math.max(to - ownEnd, 0)) : 0;
    const X = v => v * this.zoom + this.pan[0], Y = v => v * this.zoom + this.pan[1];
    this.pan[0] += shift(X(Math.min(...all.map(k => k.x - k.w / 2))), X(Math.max(...all.map(k => k.x + k.w / 2))), X(n.x - n.w / 2), X(n.x + n.w / 2), 40, w - 40);
    this.pan[1] += shift(Y(Math.min(...all.map(k => k.y - k.h / 2))), Y(Math.max(...all.map(k => k.y + k.h / 2))), Y(n.y - n.h / 2), Y(n.y + n.h / 2), 40, hh - 90);
  }

  pointers = new Map();
  down(e) {
    if (e.button > 1 || !this.view) return;
    const id = e.target.closest?.('.node')?.dataset.id;
    const node = id && this.node(id);
    const onHandle = e.target.closest?.('.handle'), onBadge = e.target.closest?.('.badge');
    this.finishNaming();
    this.svg.focus({ preventScroll: true });
    this.pointers.set(e.pointerId, [e.clientX, e.clientY]);
    if (this.pointers.size > 1) { this.pinched = true; this.drag = null; this.place(); return; }
    this.moved = this.pinched = false;
    const start = [e.clientX, e.clientY];
    const canDrag = node?.parentId && !onHandle && e.button === 0;
    const move = ev => {
      const last = this.pointers.get(ev.pointerId);
      if (!last) return;
      const other = [...this.pointers].find(([p]) => p !== ev.pointerId)?.[1];
      const by = [ev.clientX - last[0], ev.clientY - last[1]];
      if (other) {
        const gap = p => Math.hypot(p[0] - other[0], p[1] - other[1]);
        this.pan[0] += by[0] / 2; this.pan[1] += by[1] / 2;
        this.zoomBy(gap([ev.clientX, ev.clientY]) / Math.max(gap(last), 1), { clientX: (ev.clientX + other[0]) / 2, clientY: (ev.clientY + other[1]) / 2 });
      } else {
        const total = [ev.clientX - start[0], ev.clientY - start[1]];
        if (!this.moved && Math.hypot(...total) > 5) this.moved = true;
        if (this.moved && !this.pinched && canDrag) {
          this.drag ??= { ids: this.under(id) };
          this.drag.by = total.map(v => v / this.zoom);
          this.place();
        } else if (this.moved) { this.pan[0] += by[0]; this.pan[1] += by[1]; this.move(); }
      }
      this.pointers.set(ev.pointerId, [ev.clientX, ev.clientY]);
    };
    const up = ev => {
      this.pointers.delete(ev.pointerId);
      if (this.pointers.size) return;
      removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up);
      const drag = this.drag;
      this.drag = null;
      if (drag) {
        for (const k of drag.ids) { const p = this.at.get(k); this.at.set(k, [p[0] + drag.by[0], p[1] + drag.by[1]]); }
        this.place();
        this.edit('move', { node: id, dx: drag.by[0], dy: drag.by[1] });
      } else if (!this.moved && !this.pinched && ev.type === 'pointerup' && !onBadge) {
        if (onHandle) this.edit('toggle', { node: id });
        else if (id && this.selected === id) this.name(id);
        else this.select(id ?? null);
      }
    };
    addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
  }
  under(id) {
    const ids = new Set([id]);
    for (const n of this.view.nodes) if (ids.has(n.parentId)) ids.add(n.id); // Parents come first.
    return ids;
  }

  // ---- Editing

  select(id) {
    this.selected = id;
    const lit = new Set();
    for (let n = id && this.node(id); n; n = this.node(n.parentId)) lit.add(n.id);
    for (const [k, g] of this.groups ?? []) g.classList.toggle('selected', k === id);
    for (const l of this.links ?? []) { l.group.classList.toggle('lit', lit.has(l.node.id)); l.group.classList.toggle('near', l.parent.id === id); }
    const n = id && this.node(id);
    this.bar.hidden = !n;
    if (!n) return;
    const act = (name, label, run) => button(label, run, 'quiet', name);
    this.bar.replaceChildren(
      act('child', t('Alt dal'), () => this.add('child')), ...(n.parentId ? [act('sibling', t('Yan dal'), () => this.add('sibling'))] : []),
      act('addtask', n.task ? t('Göreve git') : t('Görev yap'), async () => { const v = await this.edit('task', { node: id }); if (v?.made) this.nav.openTask(v.made); }),
      act('addnote', n.page ? t('Nota git') : t('Not yap'), async () => { const v = await this.edit('page', { node: id }); if (v?.made) this.nav.openPage(v.made); }),
      h('i', { class: 'divider' }), tool('edit', t('Adını değiştir'), () => this.name(id)), tool('picture', t('Görsel seç'), () => this.pick(n)),
      ...(n.parentId ? [
        ...(n.kids ? [tool(n.collapsed ? 'unfold' : 'fold', n.collapsed ? t('Dalı aç') : t('Dalı daralt'), () => this.edit('toggle', { node: id }))] : []),
        tool('delete', t('Dalı sil'), () => this.remove(n)),
        ...COLORS.map((c, i) => h('button', { type: 'button', class: 'dot', title: t('Renk {0}', i + 1), 'aria-label': t('Renk {0}', i + 1), 'aria-pressed': n.color === i, style: { '--color': c }, onclick: () => this.edit('color', { node: id, color: i }) })),
      ] : []));
  }
  remove(n) { this.select(n.parentId); this.edit('delete', { node: n.id }); }

  pick(n) {
    const choose = value => { box.close(); this.edit('icon', { node: n.id, icon: value }); };
    const box = dialog(t('Görsel seç'), [
      h('div', { class: 'segments' }, h('button', { type: 'button', 'aria-pressed': n.ownIcon === null, onclick: () => choose(null) }, t('Otomatik')),
        h('button', { type: 'button', 'aria-pressed': n.ownIcon === '', onclick: () => choose('') }, t('Görselsiz'))),
      h('div', { class: 'pictures' }, icons.map.map(i => tool(shape(i.path), i.label, () => choose(i.key), { 'aria-pressed': n.ownIcon === i.key }))),
    ], cancel(t('Kapat')));
  }

  add(op) {
    const n = this.node(this.selected);
    if (!n) return;
    const root = !n.parentId || op === 'sibling' && !this.node(n.parentId).parentId;
    this.field({ value: '', at: n, below: true, done: async text => {
      const view = await this.edit(root && op === 'sibling' && !n.parentId ? 'child' : op, { node: n.id, text });
      if (view?.made) { this.select(view.made); this.reveal(this.node(view.made)); this.move(); }
    } });
  }
  name(id) {
    const n = this.node(id);
    this.select(id);
    this.field({ value: n.text, at: n, done: text => { if (text !== n.text) this.edit('rename', { node: id, text }); } });
  }

  field({ value, at, below, done }) {
    this.finishNaming();
    const input = h('input', {
      type: 'text', class: 'naming', value, placeholder: t('Dal adı'), 'aria-label': t('Dal adı'), maxlength: 5000,
      onkeydown: e => {
        e.stopPropagation();
        if (e.key === 'Enter' || e.key === 'Tab') { e.preventDefault(); this.finishNaming(); this.svg.focus(); }
        if (e.key === 'Escape') { this.naming = null; input.remove(); this.svg.focus(); }
      },
      onblur: () => this.finishNaming(),
    });
    this.naming = { input, at, below, done };
    this.stage.append(input);
    this.placeField();
    input.focus();
    input.select();
  }
  placeField() {
    if (!this.naming) return;
    const { input, at, below } = this.naming;
    const [w, hh] = this.size();
    const x = at.x * this.zoom + this.pan[0], y = (at.y + (below ? at.h / 2 + 30 : 0)) * this.zoom + this.pan[1];
    input.style.left = Math.min(Math.max(x, 140), w - 140) + 'px';
    input.style.top = Math.min(Math.max(y, 30), hh - 30) + 'px';
  }
  finishNaming() {
    const now = this.naming;
    if (!now) return;
    this.naming = null;
    now.input.remove();
    const text = now.input.value.trim();
    if (text) now.done(text);
  }

  key(e) {
    const n = this.selected && this.node(this.selected);
    const ctrl = e.ctrlKey || e.metaKey;
    const run = {
      z: () => ctrl && this.edit(e.shiftKey ? 'redo' : 'undo') || !ctrl, y: () => ctrl && this.edit('redo') || !ctrl,
      Tab: () => n && !e.shiftKey ? this.add('child') : 'pass', Enter: () => n ? this.add(n.parentId ? 'sibling' : 'child') : 'pass',
      F2: () => n && this.name(n.id), Delete: () => n?.parentId && this.remove(n), Escape: () => this.select(null),
      ' ': () => n?.parentId && n.kids && this.edit('toggle', { node: n.id }),
      ArrowLeft: () => this.walk(-1, 0), ArrowRight: () => this.walk(1, 0), ArrowUp: () => this.walk(0, -1), ArrowDown: () => this.walk(0, 1),
    }[e.key];
    if (!run || !this.view) return;
    const result = run();
    if (result !== 'pass' && result !== true) e.preventDefault();
  }
  /** Selects the nearest branch that way. */
  walk(dx, dy) {
    const from = this.node(this.selected) ?? this.view.nodes.find(n => !n.parentId);
    const cost = n => { const x = n.x - from.x, y = n.y - from.y, ahead = x * dx + y * dy; return ahead < 5 ? Infinity : ahead + 3 * Math.abs(x * dy + y * dx); };
    const best = this.selected ? this.view.nodes.reduce((a, b) => cost(b) < cost(a) ? b : a) : from;
    if (this.selected && cost(best) === Infinity) return;
    this.select(best.id);
    const [w, hh] = this.size(), x = best.x * this.zoom + this.pan[0], y = best.y * this.zoom + this.pan[1];
    if (x < 80 || y < 60 || x > w - 80 || y > hh - 110) this.centre(best);
  }
}
