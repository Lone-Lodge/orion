// The numbers in a program's text: which are there, what stands for them while it runs, and what
// in its picture they belong to.
export const WORD = /(#[^\n]*)|("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])')|(0[xX][\da-fA-F_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)/g;

// Every number: where it stands, its sign with it where there can be no other, and the name of the
// `dial` that it is the first value of.
export function numbersOf(source) {
  const out = [];
  let dial = null;
  for (const m of source.matchAll(WORD)) {
    if (m[2]) dial = /\bdial\($/.test(source.slice(0, m.index)) ? { name: m[2].slice(1, -1), to: m.index + m[0].length } : dial;
    if (!m[3]) continue;
    const before = source.slice(Math.max(0, m.index - 40), m.index), sign = /(?:[(,[=:]|\.\.) *-$/.test(before) ? 1 : 0;
    const own = dial && /^, *-?$/.test(source.slice(dial.to, m.index)) ? dial.name : null;
    // Those that say how far a dial goes.
    const isEnd = !own && dial && /^[^)\n]*$/.test(source.slice(dial.to, m.index));
    out.push({ at: m.index - sign, word: source.slice(m.index - sign, m.index + m[0].length), signed: /(?:[(,[=:]|\.\.) *-?$/.test(before), dial: own, isEnd, isWhole: /^\d+$/.test(m[3]) });
  }
  return out;
}

// The text with its numbers taken out: two with the same differ in numbers alone.
export function shapeOf(source) {
  let out = '', from = 0;
  for (const it of numbersOf(source)) { out += `${source.slice(from, it.at)}#`; from = it.at + it.word.length; }
  return out + source.slice(from);
}

export function withNumber(source, which, to) {
  const it = numbersOf(source)[which], after = (it.word.split('.')[1] || '').length;
  const word = Number.isInteger(to) && it.isWhole ? String(to) : to.toFixed(after);
  return source.slice(0, it.at) + word.replace(/^-(0(?:\.0*)?)$/, '$1') + source.slice(it.at + it.word.length);
}

// The same program with every number as a dial that a page can turn while it runs, but for those in
// `not`, by their lines. What it is counted by, divided by or ended by is left as it is.
export const standsFor = (which) => `number ${which}`;
// An orb that wants whole numbers says so in itself, and not by a line here: `noWhole` leaves them be.
export function tunable(source, not = [], noWhole = false) {
  const rows = source.split('\n'), numbers = numbersOf(source), live = [], main = source.search(/^define main\(/m);
  let out = '', from = 0;
  numbers.forEach((it, which) => {
    if (it.dial) { live.push(which); return; }
    const row = source.slice(0, it.at).split('\n').length, text = rows[row - 1], before = source.slice(0, it.at);
    if (it.isEnd || (noWhole && it.isWhole) || /^0x/i.test(it.word) || not.includes(row) || (main >= 0 && it.at > main) || /^\s*(type|example|public type|require)\b|loop while/.test(text) || /[/%] *$|\b(until|to) $/.test(before) || /^ (until|to)\b/.test(source.slice(it.at + it.word.length))) return;
    out += `${source.slice(from, it.at)}dial("${standsFor(which)}", ${it.word}, ${it.signed ? '-1000000000' : '0'}, 1000000000)`;
    from = it.at + it.word.length;
    live.push(which);
  });
  return { source: out + source.slice(from), live };
}

// Those that are read when it begins, and not for each picture: it has to begin again to see them.
export function atStart(source) {
  const begin = /\bshow\([^\n]*?, *(\w+), *\w+\)/.exec(source)?.[1], from = begin ? source.search(new RegExp(`^define ${begin}\\(`, 'm')) : -1;
  if (from < 0) return () => false;
  const next = source.slice(from).search(/\n\S/), to = next < 0 ? source.length : from + next;
  return (which) => { const it = numbersOf(source)[which]; return it.at >= from && it.at < to; };
}

// The numbers of a line as it stands, where a dial counts as one: `vec3(dial("wind", 0.5, -6, 6), 0, 0)` is 0.5, 0, 0.
export function numbersIn(source, part) {
  const row = rowOf(source, part);
  if (row < 0) return null;
  const from = source.split('\n').slice(0, row).join('\n').length + (row ? 1 : 0), to = from + source.split('\n')[row].length;
  return numbersOf(source).map((it, which) => ({ ...it, which, value: Number(it.word.replaceAll('_', '')) })).filter((it) => it.at >= from && it.at < to && !it.isEnd);
}
export function rowOf(source, part) { return source.split('\n').findIndex((row) => row.includes(part) && !/^\s*#/.test(row)); }

// Where in the picture a thing is, 0 to 1 across and down, or nothing when it is behind the eye.
// `eye` is what `eye_round` was given: at, turned, tilt, far.
export function seenAt([x, y, z], [ax, ay, az, turned, tilt, far], wide, fov = 0.8) {
  const st = Math.sin(turned), ct = Math.cos(turned), sl = Math.sin(tilt), cl = Math.cos(tilt);
  const dx = x - ax - st * cl * far, dy = y - ay - sl * far, dz = z - az - ct * cl * far;
  const deep = -(dx * st * cl + dy * sl + dz * ct * cl);
  if (deep < 0.1) return null;
  const right = dx * ct - dz * st, up = -dx * st * sl + dy * cl - dz * ct * sl, k = 0.5 / Math.tan(fov / 2) / deep;
  return [0.5 + right * k / wide, 0.5 - up * k];
}

// Something to try is done when its number is `least` or more, or `most` or less: that of a dial in
// the program, or the first on a line of one of its files.
export function isDone(one, files, first) {
  const text = files[one.file || first], word = one.dial ? numbersOf(text).find((it) => it.dial === one.dial)?.word : numbersIn(text, one.row)?.[0]?.word;
  if (word === undefined) return false;
  const value = Number(word.replaceAll('_', ''));
  return value >= (one.least ?? -Infinity) && value <= (one.most ?? Infinity);
}

// What is wrong with the file that says what a picture shows, or nothing.
export function wrongPoints(source, { eye, points = [], lines = [], tries = [] }, beside = {}) {
  const wrong = [], dials = numbersOf(source).map((it) => it.dial).filter(Boolean), once = (part) => source.split('\n').filter((row) => row.includes(part) && !/^\s*#/.test(row)).length === 1;
  if (eye && (!once(eye) || numbersIn(source, eye)?.length !== 6)) wrong.push(`no line with six numbers has: ${eye}`);
  for (const part of lines) if (!once(part)) wrong.push(`not in one line: ${part}`);
  for (const it of points) {
    if (!once(it.row)) wrong.push(`${it.name}: not in one line: ${it.row}`);
    if (it.dial && !dials.includes(it.dial)) wrong.push(`${it.name}: no dial ${it.dial}`);
    if (it.press && !source.includes(`dial_press("${it.press}")`)) wrong.push(`${it.name}: no dial_press ${it.press}`);
  }
  for (const one of tries) {
    const files = { ...beside, '': source }, { file = '', dial, row } = one;
    if (files[file] === undefined || (dial ? !dials.includes(dial) : !numbersIn(files[file], row)?.length)) wrong.push(`${one.does}: no such number`);
    else if (isDone(one, files, '')) wrong.push(`${one.does}: it is done from the beginning`);
  }
  return wrong;
}
