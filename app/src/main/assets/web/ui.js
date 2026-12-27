// Building blocks shared by all screens.

const load = async path => (await fetch(path)).json();
export const [icons, lang] = await Promise.all([load('icons.json'), load('lang.json')]);
document.documentElement.lang = lang.code;
document.documentElement.dir = lang.rtl ? 'rtl' : 'ltr';
/** The Turkish [text] in the language the app is set to, with {0}, {1}… replaced by [values]. */
export const t = (text, ...values) => (lang.texts[text] ?? text).replace(/\{(\d)\}/g, (_, i) => values[i]);
export const mapIcons = Object.fromEntries(icons.map.map(i => [i.key, i]));

const SVG = 'http://www.w3.org/2000/svg';
function fill(el, props, children) {
  for (const [key, value] of Object.entries(props ?? {})) {
    // Pressed or not has to be spelled out, unlike plain attributes.
    if (key.startsWith('aria-') && value != null) { el.setAttribute(key, value); continue; }
    if (value == null || value === false) continue;
    if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
    else if (key === 'style') for (const [k, v] of Object.entries(value)) k.startsWith('--') ? el.style.setProperty(k, v) : el.style[k] = v;
    else if (key === 'value' || key === 'checked') el[key] = value;
    else el.setAttribute(key, value === true ? '' : value);
  }
  el.append(...children.flat(9).filter(c => c != null && c !== false));
  return el;
}
/** Text always goes in as text, never as markup. */
export const h = (tag, props, ...children) => fill(document.createElement(tag), props, children);
export const s = (tag, props, ...children) => fill(document.createElementNS(SVG, tag), props, children);

export const shape = path => s('svg', { viewBox: '0 0 24 24', class: 'icon', 'aria-hidden': 'true' }, s('path', { d: path }));
export const icon = name => {
  const image = shape(icons.ui[name]);
  if (lang.rtl && ['left', 'right', 'back', 'logout'].includes(name)) image.classList.add('mirrored');
  return image;
};
export const tool = (name, label, onclick, props) =>
  h('button', { type: 'button', class: 'tool', title: label, 'aria-label': label, onclick, ...props }, typeof name === 'string' ? icon(name) : name);
export const button = (label, onclick, kind = '', name) =>
  h('button', { type: 'button', class: 'button ' + kind, onclick }, name && icon(name), label);

// ---- Talking to the tablet

export const net = { onSignedOut() {} };
export class Failure extends Error { constructor(status) { super('HTTP ' + status); this.status = status; } }

async function call(path, options) {
  let reply;
  try { reply = await fetch('api/' + path, options); } catch { banner(t('Tablete ulaşılamıyor. Bağlantı ekranının açık olduğuna bakın.')); throw new Failure(0); }
  if (reply.status === 401) net.onSignedOut();
  if (!reply.ok) throw new Failure(reply.status);
  return reply.json();
}
export const get = path => call(path);
export const post = (path, body, more) =>
  call(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), ...more });
export const send = (path, file, headers) => call(path, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream', ...headers }, body: file });

const strip = h('div', { class: 'banner', role: 'status', hidden: true });
document.body.append(strip);
let stripTimer;
/** A message at the top: until null is given, or for a while with [seconds]. */
export function banner(text, seconds) {
  clearTimeout(stripTimer);
  strip.hidden = !text;
  strip.textContent = text ?? '';
  if (seconds) stripTimer = setTimeout(() => banner(null), seconds * 1000);
}
/** Runs a change and says so if it did not go through. */
export async function attempt(work) {
  try { return await work(); } catch (e) {
    if (!(e instanceof Failure)) throw e;
    if (e.status > 0 && e.status !== 401) banner(t('Bu işlem yapılamadı.'), 4);
  }
}

// ---- Dialogs

export function dialog(title, body, actions, props) {
  const box = h('dialog', { class: 'dialog', ...props },
    h('form', { method: 'dialog' }, h('header', null, h('h2', null, title)), h('div', { class: 'body' }, body), h('footer', null, actions)));
  box.addEventListener('close', () => box.remove());
  box.addEventListener('pointerdown', e => { if (e.target === box) box.close(); });
  document.body.append(box);
  box.showModal();
  return box;
}
export const cancel = (label = t('Vazgeç')) => h('button', { type: 'button', class: 'button quiet', onclick: e => e.target.closest('dialog').close() }, label);
export const submit = (label, danger) => h('button', { type: 'submit', class: 'button ' + (danger ? 'danger' : 'main') }, label);

export function askName(title, initial, label, onName) {
  const input = h('input', { type: 'text', value: initial, required: true, maxlength: 900, 'aria-label': t('Ad'), autofocus: true });
  const box = dialog(title, input, [cancel(), submit(label)]);
  input.select();
  box.querySelector('form').addEventListener('submit', () => { if (input.value.trim()) onName(input.value.trim()); });
}
export function confirm(title, text, label, onYes) {
  dialog(title, h('p', null, text), [cancel(), submit(label, true)]).querySelector('form').addEventListener('submit', onYes);
}

// ---- Colours, as in the app

export const COLORS = ['#0F766E', '#C2412D', '#2F62B5', '#A8590B', '#7A4CB0', '#3F7A2E', '#B23A74', '#52606D'];
export const ENDS = ['#0369A1', '#B3185F', '#6D28D9', '#C2412D', '#B02A88', '#0F766E', '#7A4CB0', '#2F62B5'];
export const NEON = ['#1FDCC8', '#FF6B57', '#4F9BFF', '#FFAE2B', '#B277FF', '#6FDD4C', '#FF5CA6', '#93AED0'];
const NEON_ENDS = [2, 6, 4, 1, 6, 0, 4, 2];
export const neonEnd = i => NEON[NEON_ENDS[i]];
export const tint = i => ({ '--color': COLORS[i], '--end': ENDS[i], '--neon': NEON[i] });

// ---- Dates, as days since 1970

const DAY = 864e5;
export const today = () => { const d = new Date(); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY); };
export const toDate = day => new Date(day * DAY);
const formats = {};
export const format = (day, options) =>
  (formats[JSON.stringify(options)] ??= new Intl.DateTimeFormat(lang.code + '-u-nu-latn', { timeZone: 'UTC', ...options })).format(toDate(day));
/** Many languages write days and months small, but these start a line. */
const capital = text => text.charAt(0).toLocaleUpperCase(lang.code) + text.slice(1);
export const long = day => capital(format(day, { day: 'numeric', month: 'long', weekday: 'long' }));
export const monthName = day => capital(format(day, { month: 'long', year: 'numeric' }));
export const short = day => format(day, { day: 'numeric', month: 'short' });
export const monday = day => day - (toDate(day).getUTCDay() + 6) % 7;
export const iso = day => toDate(day).toISOString().slice(0, 10);
export const fromIso = text => { const t = Date.parse(text + 'T00:00:00Z'); return Number.isNaN(t) ? null : t / DAY; };
export const clock = minute => String(minute / 60 | 0).padStart(2, '0') + ':' + String(minute % 60).padStart(2, '0');

/** Rings turning round something, the sign of the app's futuristic look. [part] is how much of the inner one is lit. */
export function hud(part, ...inside) {
  const round = 2 * Math.PI * 46;
  return h('div', { class: 'hud' },
    s('svg', { viewBox: '-60 -60 120 120', 'aria-hidden': 'true' },
      s('defs', null, s('linearGradient', { id: 'sweep', x1: 0, y1: 0, x2: 1, y2: 1 },
        s('stop', { offset: 0, 'stop-color': NEON[0] }), s('stop', { offset: .5, 'stop-color': NEON[2] }), s('stop', { offset: 1, 'stop-color': NEON[4] }))),
      s('circle', { r: 46, class: 'track' }),
      part > 0 && s('circle', { r: 46, class: 'lit wide', 'stroke-dasharray': `${round * part} ${round}`, transform: 'rotate(-90)' }),
      part > 0 && s('circle', { r: 46, class: 'lit', 'stroke-dasharray': `${round * part} ${round}`, transform: 'rotate(-90)' }),
      s('circle', { r: 54, class: 'turn', 'stroke-dasharray': '62 51' }), s('circle', { r: 58, class: 'turn back', 'stroke-dasharray': '3 9' })),
    h('div', { class: 'inside' }, inside));
}
