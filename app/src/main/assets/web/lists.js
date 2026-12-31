// Lists as part of the text itself; core/Lists.kt does the same in the app and says how.
// A typed text is { text, start, end }, where start and end are what is selected.

const INDENT = 6, DEEPEST = 8, BULLETS = '•◦▪', FIRM = '\u00A0';
const HEAD = /^( *)(?:([•◦▪])|(\d{1,3})((?:\.\d{1,3})*)\.|([a-z]{1,8})\.)([ \u00A0])/;

const plain = body => ({ head: '', body, kind: null, level: 0, number: 1 });
const startOf = line => line.kind && !line.level ? line.number : null;

function read(line) {
  const match = HEAD.exec(line);
  if (!match) return plain(line);
  const [head, indent, bullet, number, more, letters, space] = match;
  const level = Math.floor(indent.length / INDENT), firm = space === FIRM;
  const kind = level > DEEPEST ? null
    : bullet ? !firm && 'BULLET'
    : number ? firm ? 'OUTLINE' : !more && level % 3 === 0 && 'NUMBER'
    : !firm && (level % 3 === 1 ? letters.length <= 2 : level % 3 === 2 && /^[ivxlc]+$/.test(letters)) && 'NUMBER';
  return kind ? { head, body: line.slice(head.length), kind, level, number: number && !level ? +number : 1 } : plain(line);
}

const letters = n => n > 26 ? letters(Math.floor((n - 1) / 26)) + letters((n - 1) % 26 + 1) : String.fromCharCode(96 + n);
function roman(n) {
  let text = '';
  for (const [value, sign] of [[100, 'c'], [90, 'xc'], [50, 'l'], [40, 'xl'], [10, 'x'], [9, 'ix'], [5, 'v'], [4, 'iv'], [1, 'i']])
    while (n >= value) { text += sign; n -= value; }
  return text;
}
function headOf(kind, counts) {
  const level = counts.length - 1, n = counts[level];
  return ' '.repeat(level * INDENT) + (kind === 'BULLET' ? BULLETS[level % 3] + ' '
    : kind === 'OUTLINE' ? counts.join('.') + '.' + FIRM : [String, letters, roman][level % 3](n) + '. ');
}

function count(lines, from, to, start) {
  let i = Math.max(from, 0);
  while (i > 0 && lines[i]?.kind && lines[i - 1].kind) i--;
  while (i <= Math.min(to, lines.length - 1)) {
    if (!lines[i].kind) { i++; continue; }
    const first = i, counts = [], kinds = [];
    for (; lines[i]?.kind; i++) {
      const line = lines[i], level = Math.min(line.level, i === first ? 0 : counts.length);
      counts.length = kinds.length = Math.min(counts.length, level + 1);
      counts[level] = i === first ? (first >= from ? start : null) ?? line.number : kinds[level] === line.kind ? counts[level] + 1 : 1;
      kinds[level] = line.kind;
      lines[i] = { ...line, head: headOf(line.kind, counts), level, number: level ? 1 : counts[0] };
    }
  }
}

const breaks = text => text.split('\n').length - 1;
const lineStart = (text, at) => at ? text.lastIndexOf('\n', at - 1) + 1 : 0;

function draft({ text, start, end }) {
  const lines = text.split('\n').map(read), old = [...lines];
  const place = at => [breaks(text.slice(0, at)), at - lineStart(text, at)];
  const [a, b] = [place(Math.min(start, end)), place(Math.max(start, end))];
  const before = line => lines.slice(0, line).reduce((sum, l) => sum + l.head.length + l.body.length + 1, 0) + lines[line].head.length;
  const at = ([line, column]) => {
    const head = lines[line].head.length, inside = column - old[line].head.length;
    // Before or in the marker it stays there.
    return before(line) + (inside < 0 ? Math.min(column, head) - head : Math.min(inside, lines[line].body.length));
  };
  const all = () => lines.map(l => l.head + l.body).join('\n');
  return {
    lines, from: a[0], to: b[0] > a[0] && !b[1] ? b[0] - 1 : b[0],
    typed: () => ({ text: all(), start: at(a), end: at(b) }),
    typedAt: line => ({ text: all(), start: before(line), end: before(line) }),
    unlist(from, to) {
      const start = startOf(lines[from]);
      for (let i = from; i <= to; i++) lines[i] = plain(lines[i].body);
      count(lines, to + 1, to + 1, start);
    },
  };
}

export function listKind({ text, start }) {
  const end = text.indexOf('\n', start);
  return read(text.slice(lineStart(text, start), end < 0 ? text.length : end)).kind;
}

export function toggleList(typed, kind) {
  const d = draft(typed), { lines, from, to } = d, now = lines[from].kind;
  const chosen = lines.map((_, i) => i).filter(i => i >= from && i <= to && (from === to || lines[i].kind || lines[i].body.trim()));
  if (!chosen.length) return typed;
  if (chosen.every(i => lines[i].kind === kind)) d.unlist(from, to);
  else {
    let first = from, last = to;
    if (from === to && now) {
      while (lines[first - 1]?.kind) first--;
      while (lines[last + 1]?.kind) last++;
    }
    for (let i = first; i <= last; i++) if (chosen.includes(i) || from === to && lines[i].kind === now) lines[i] = { ...lines[i], kind };
    count(lines, first, last, null);
  }
  return d.typed();
}

export function shiftList(typed, by) {
  const d = draft(typed), { lines, from, to } = d;
  for (let i = from; i <= to; i++) if (lines[i].kind) lines[i] = { ...lines[i], level: Math.min(Math.max(lines[i].level + by, 0), DEEPEST) };
  count(lines, from, to, null);
  return d.typed();
}

export function typedInList(typed, before) {
  const { text, start, end } = typed, old = before.text;
  if (text === old) return typed;
  const room = Math.min(old.length, text.length - end);
  let same = 0;
  while (same < room && text[text.length - 1 - same] === old[old.length - 1 - same]) same++;
  const most = Math.min(old.length, text.length) - same;
  let at = 0;
  while (at < most && text[at] === old[at]) at++;
  const added = text.slice(at, text.length - same), gone = old.slice(at, old.length - same);

  if (!added && gone.length === 1 && gone !== '\n') {
    const was = draft({ text: old, start: at, end: at }), head = was.lines[was.from].head.length;
    if (!head || at + 1 !== lineStart(old, at) + head) return typed;
    was.unlist(was.from, was.from);
    return was.typedAt(was.from);
  }
  if (!added.includes('\n') && !gone.includes('\n')) return typed;

  const d = draft(typed), { lines, from: line } = d;
  if (added.endsWith('\n') && breaks(added) === 1 && start === end && end === at + added.length && lines[line - 1].kind) {
    const above = lines[line - 1], rest = lines[line].head + lines[line].body;
    if (!above.body.trim() && !rest.trim()) {
      lines.splice(line, 1);
      if (above.level) {
        lines[line - 1] = { ...above, level: above.level - 1 };
        count(lines, line - 1, line - 1, null);
      } else d.unlist(line - 1, line - 1);
      return d.typedAt(line - 1);
    }
    lines[line] = { ...above, body: rest };
    count(lines, line - 1, line, null);
    return d.typedAt(line);
  }
  const first = breaks(text.slice(0, at));
  count(lines, first, first + breaks(added), startOf(read(old.split('\n')[first])));
  return d.typed();
}
