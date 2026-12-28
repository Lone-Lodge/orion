// The tab "Learn": what Orion's orbs are, made out of the code by tools/learn.sh. A program can be
// changed where it is read, for the compiler itself is in the page (run.js).
//
//   const tab = await mount(box, shell)     tab.open('craft.craft_turn')
//
// `shell.went(name)` hears what was opened, for the address.
// `shell` is the workbench it stands in, and all of it is optional: without one it is a page of its own.
import { hasPicture, join, unpacked } from './run.js';

const here = (name) => new URL(name, import.meta.url);
const got = async (name, how) => { const answer = await fetch(here(name)); if (!answer.ok) throw new Error(`${name} is not here`); return answer[how](); };
const once = (make) => { let it = null; return () => (it ||= make().catch((why) => { it = null; throw why; })); };
const NARROW = 860;

function el(kind, given = {}, ...inside) {
  const it = document.createElement(kind);
  for (const [name, value] of Object.entries(given)) {
    if (name.startsWith('on')) it.addEventListener(name.slice(2), value);
    else if (name in it && name !== 'list') it[name] = value;
    else it.setAttribute(name, value);
  }
  it.append(...inside.filter((one) => one !== null && one !== undefined));
  return it;
}

// --- Code in colours ---

const KEY = new Set('if then else choose loop break continue in where return require ensure defer use public external define type effect handle perform resume not and or deterministic parallel edit collect is try given to until while by of measure embed as proven'.split(' '));
const KIND = new Set('number truth text table list maybe result function'.split(' '));
const WORD = /(#[^\n]*)|("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])')|(0[xX][\da-fA-F_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)/g;
// `link(word, before)` answers what a name goes to, or nothing.
function painted(source, link) {
  const out = document.createDocumentFragment();
  let at = 0;
  for (const m of source.matchAll(WORD)) {
    out.append(source.slice(at, m.index));
    at = m.index + m[0].length;
    const [word, note, said, count, name] = m;
    const to = name && link && link(name);
    const look = note ? 'hl-c' : said ? 'hl-s' : count ? 'hl-n' : KEY.has(name) ? 'hl-k' : KIND.has(name) || /^[A-Z]/.test(name) ? 'hl-t' : /^(true|false|none)$/.test(name) ? 'hl-n' : source[at] === '(' ? 'hl-f' : '';
    if (!look && !to) { out.append(word); continue; }
    const it = el('span', { className: to ? `${look} learn-link` : look, textContent: word });
    if (to) it.addEventListener('click', to);
    out.append(it);
  }
  out.append(source.slice(at));
  return out;
}

// --- The guide: what our own READMEs use of Markdown ---

function inline(text, link) {
  const out = document.createDocumentFragment();
  let at = 0;
  for (const m of text.matchAll(/`([^`]+)`|\*\*(.+?)\*\*|\[((?:[^\]`]|`[^`]*`)+)\]\(([^)\s]+)\)/g)) {
    out.append(text.slice(at, m.index));
    at = m.index + m[0].length;
    if (m[1] !== undefined) {
      const to = link(m[1]);
      out.append(el('code', { className: to ? 'learn-link' : '', textContent: m[1], ...(to && { onclick: to }) }));
    } else if (m[2] !== undefined) { const it = el('b'); it.append(inline(m[2], link)); out.append(it); } else {
      const to = link(m[4], true), it = el('a', to ? { onclick: to } : /^https:/.test(m[4]) ? { href: m[4], target: '_blank', rel: 'noopener' } : {});
      it.append(inline(m[3], (word) => null));
      out.append(it.onclick || it.href || to ? it : inline(m[3], link));
    }
  }
  out.append(text.slice(at));
  return out;
}
function guide(text, link) {
  const out = el('div', { className: 'learn-guide' }), rows = text.split('\n');
  const put = (kind, said) => { const it = el(kind); it.append(inline(said, link)); return it; };
  for (let i = 0; i < rows.length;) {
    const row = rows[i];
    if (/^```/.test(row)) {
      const code = [];
      while (++i < rows.length && !/^```/.test(rows[i])) code.push(rows[i]);
      i++;
      const it = el('code');
      it.append(/^```(orion)?$/.test(row) ? painted(code.join('\n'), link) : code.join('\n'));
      out.append(el('pre', {}, it));
    } else if (/^#+ /.test(row)) { out.append(put(row.startsWith('# ') || row.startsWith('## ') ? 'h2' : 'h3', row.replace(/^#+ /, ''))); i++; } else if (/^\|/.test(row)) {
      const table = el('table');
      for (; i < rows.length && /^\|/.test(rows[i]); i++) {
        if (/^\|[-| :]+$/.test(rows[i])) continue;
        const cells = rows[i].replace(/^\||\|\s*$/g, '').split(/(?<!\\)\|/).map((cell) => cell.trim().replaceAll('\\|', '|'));
        if (cells.some(Boolean)) table.append(el('tr', {}, ...cells.map((cell) => put('td', cell))));
      }
      out.append(el('div', { className: 'learn-wide' }, table));
    } else if (/^[-*] /.test(row)) {
      const list = el('ul');
      while (i < rows.length && /^([-*] |\s+\S)/.test(rows[i])) {
        let said = rows[i++].replace(/^[-*] /, '');
        while (i < rows.length && /^\s+\S/.test(rows[i])) said += ` ${rows[i++].trim()}`;
        list.append(put('li', said));
      }
      out.append(list);
    } else if (!row.trim()) i++;
    else {
      const quote = row.startsWith('>');
      let said = '';
      while (i < rows.length && rows[i].trim() && !/^(```|#+ |\||[-*] )/.test(rows[i])) said += ` ${rows[i++].replace(/^> ?/, '').trim()}`;
      out.append(put(quote ? 'blockquote' : 'p', said.trim()));
    }
  }
  return out;
}

// --- The compiler and what runs beside the page ---

function newWorkshop() {
  let worker = null, turn = 0;
  const waits = new Map();
  const files = once(async () => ({ code: await got('worker.json', 'json'), base: await got('base.bin', 'arrayBuffer') }));
  const large = once(async () => {
    const [compiler, { orbs, beside }] = await Promise.all([got('compiler.bin', 'arrayBuffer'), got('orbs.json', 'json')]);
    return { compiler, orbs, beside: Object.fromEntries(Object.entries(beside).map(([name, it]) => [name, Uint8Array.from(atob(it), (c) => c.charCodeAt(0))])) };
  });
  const drop = (why) => { worker?.it.terminate(); worker = null; for (const [, wait] of waits) wait.done({ said: why }); waits.clear(); };
  async function ready(compiles) {
    const { code, base } = await files();
    const more = compiles && await large();
    if (!worker) {
      const it = new Worker(URL.createObjectURL(new Blob([code], { type: 'text/javascript' })));
      worker = { it, compiles: false };
      it.onmessage = ({ data }) => {
        const wait = waits.get(data.id);
        if (!wait) return;
        clearTimeout(wait.clock);
        if (data.begun) {
          wait.tell?.(data);
          // A program that never ends must not go on for ever.
          wait.clock = setTimeout(() => drop('It ran for ten seconds without coming to an end, and was stopped.'), wait.left ??= 10000);
          return;
        }
        waits.delete(data.id);
        wait.done(data);
      };
      it.onerror = (e) => drop(e.message || 'the worker stopped');
      it.postMessage({ give: { base: base.slice(0) } });
    }
    if (more && !worker.compiles) { worker.compiles = true; worker.it.postMessage({ give: { compiler: more.compiler.slice(0), orbs: more.orbs } }); }
    return more;
  }
  // Answers `{ out, code }`, `{ made }` for what has a picture, or `{ said }` for what is wrong.
  async function run({ source, beside = {}, made }, tell) {
    const more = await ready(!made), id = ++turn;
    const files = more && { ...more.beside, ...Object.fromEntries(Object.entries(beside).map(([name, text]) => [name, new TextEncoder().encode(text)])) };
    return new Promise((done) => { waits.set(id, { done, tell }); worker.it.postMessage({ id, made, source, beside: files }); });
  }
  return { run, drop, base: async () => (await files()).base };
}

// One program with a picture at a time: a card has room for few, and a phone for fewer.
const pictures = {
  now: null, turn: 0,
  // Answers nothing when something else was asked for while it started.
  async show(made, base, canvas, write) {
    this.end();
    const mine = this.turn;
    if (!await navigator.gpu?.requestAdapter()) throw new Error('This one draws with WebGPU, and this browser has none. Newer Chrome, Edge and Safari have it.');
    const { screenProgram, OrionExit } = await import(here('engine.js'));
    const own = await screenProgram(canvas, await WebAssembly.compile(base), write);
    if (mine !== this.turn) { own.drop(); return null; }
    this.now = own;
    own.joins = (raw) => join(raw, made);
    own.stopped = (why) => { if (!(why instanceof OrionExit && !why.code)) write(`${why.message}\n`, true); };
    const { exports } = await own.start();
    return mine === this.turn ? exports : null;
  },
  end() { this.turn++; this.now?.drop(); this.now = null; },
};

// Kind, now, first, least, most, layer, name and choices: runtime/dials.c.
function dialsOf(exports) {
  const all = new Uint8Array(exports.memory.buffer), from = exports.orion_page_dials();
  return new TextDecoder().decode(all.subarray(from, all.indexOf(0, from))).split('\n').filter(Boolean).map((row) => row.split('\t'));
}

// --- The tab ---

export async function mount(box, shell = {}) {
  if (!document.querySelector('link[data-learn]')) document.head.append(el('link', { rel: 'stylesheet', href: here('learn.css').href, 'data-learn': '' }));
  const pages = await got('learn.json', 'json'), work = newWorkshop();
  const facts = new Map(pages.flatMap((page) => page.facts.map((fact) => [`${page.orb}.${fact.name}`, { ...fact, orb: page.orb }])));
  const side = el('nav', { className: 'learn-side', 'aria-label': 'Orbs' }), main = el('main', { className: 'learn-main' });
  const search = el('input', { type: 'search', placeholder: 'Search', 'aria-label': 'Search names and comments' });
  const list = el('div', { style: 'display:contents' });
  side.append(search, list);
  box.replaceChildren(el('div', { className: 'learn' }, side, main));
  let page = pages[0];

  const sentence = (note) => note.split('no example:')[0].replace(/\s+/g, ' ').trim().split(/(?<=\.) /)[0];
  const told = (note) => note.split(/^no example:/m)[0].trim();
  const linkIn = (orb) => (word, isPath) => {
    if (isPath) { const to = /(?:^|\/)orbs?\/([a-z_0-9]+)|^\.\.\/([a-z_0-9]+)/.exec(word), name = to && (to[1] || to[2]); return pages.some((one) => one.orb === name) ? () => open(name) : null; }
    const key = word.includes('.') ? word : `${orb}.${word}`;
    return facts.has(key) ? () => open(key) : null;
  };
  const toCode = (path, line) => shell.openIn && shell.openIn('files', path, line);
  const copy = (text, button) => navigator.clipboard?.writeText(text).then(() => { const was = button.textContent; button.textContent = 'Copied'; setTimeout(() => { button.textContent = was; }, 1200); }).catch(() => {});

  function showList() {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) {
      list.replaceChildren(...pages.map((one) => el('button', { 'aria-current': String(one === page), onclick: () => open(one.orb) }, el('span', { textContent: one.orb }), el('small', { textContent: `${one.facts.length}` }))));
      return;
    }
    const score = (key, fact) => { let sum = 0; const about = `${key} ${fact.head} ${fact.note}`.toLowerCase(); for (const word of words) { if (fact.name.includes(word)) sum += fact.name === word ? 9 : 4; else if (about.includes(word)) sum += 1; else return 0; } return sum; };
    const hits = [...facts].map(([key, fact]) => [score(key, fact), key, fact]).filter(([n]) => n).sort((a, b) => b[0] - a[0]).slice(0, 40);
    list.replaceChildren(...(hits.length ? hits.map(([, key, fact]) => el('button', { onclick: () => open(key), title: sentence(fact.note).replaceAll('`', '') }, el('span', { className: 'learn-mono', textContent: fact.name }), el('small', { textContent: fact.orb }))) : [el('p', { style: 'padding:0 14px', textContent: `Nothing is named or described by “${search.value}”.` })]));
  }
  search.addEventListener('input', showList);

  // A program that can be changed, and what it does.
  function program(it) {
    const files = { [it.path.split('/').pop()]: it.source, ...it.beside }, first = Object.keys(files)[0], was = { ...files };
    let shown = first, made = null, turn = 0, clock = 0;
    const said = el('span', { className: 'learn-said', role: 'status' });
    const again = el('button', { textContent: 'Reset', disabled: true, onclick: () => { Object.assign(files, was); write(); go(); } });
    const start = el('button', { textContent: 'Run', onclick: () => go(true) });
    const under = el('pre'), area = el('textarea', { spellcheck: false, autocapitalize: 'off', autocomplete: 'off', 'aria-label': `The code of ${it.title}` });
    area.setAttribute('autocorrect', 'off');
    const shows = el('div', { className: 'learn-shows' });
    const paint = () => { under.replaceChildren(painted(files[shown]), '\n'); again.disabled = Object.keys(was).every((name) => files[name] === was[name]); };
    const write = () => { area.value = files[shown]; paint(); };
    const changed = () => { files[shown] = area.value; paint(); clearTimeout(clock); clock = setTimeout(go, isPicture() ? 500 : 60); };
    const isPicture = () => it.has_picture;
    area.addEventListener('input', changed);
    area.addEventListener('keydown', (e) => {
      if (e.key === 'Tab' && !e.shiftKey) { e.preventDefault(); area.setRangeText('    ', area.selectionStart, area.selectionEnd, 'end'); changed(); }
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); go(true); }
      if (e.key === 'Escape') area.blur();
    });
    // A number in the code is pulled sideways.
    const numberAt = (e) => {
      const at = area.getBoundingClientRect(), look = getComputedStyle(area), high = parseFloat(look.lineHeight), wide = letterWide(look.font);
      const row = Math.floor((e.clientY - at.top - 12) / high), col = (e.clientX - at.left - 14) / wide, rows = files[shown].split('\n');
      if (row < 0 || row >= rows.length) return null;
      for (const m of rows[row].matchAll(WORD)) {
        if (m[3] && col >= m.index - 0.2 && col <= m.index + m[0].length + 0.2 && !m[0].startsWith('0x')) return { from: rows.slice(0, row).reduce((n, one) => n + one.length + 1, 0) + m.index, word: m[0] };
      }
      return null;
    };
    let pull = null;
    area.addEventListener('pointermove', (e) => {
      if (!pull) return area.classList.toggle('on-number', Boolean(numberAt(e)));
      const far = e.clientX - pull.x;
      if (!pull.on && Math.abs(far) < 4) return undefined;
      if (!pull.on) { pull.on = true; area.setPointerCapture(e.pointerId); }
      e.preventDefault();
      const after = (pull.word.split('.')[1] || '').length, value = Number(pull.word.replaceAll('_', ''));
      const step = after ? 10 ** -after : value >= 100 ? 10 ** (Math.floor(Math.log10(value)) - 1) : 1;
      const next = Math.max(0, value + Math.round(far / 6) * step).toFixed(after);
      if (next === pull.now) return undefined;
      const text = files[shown];
      area.value = text.slice(0, pull.from) + next + text.slice(pull.from + pull.now.length);
      pull.now = next;
      area.setSelectionRange(pull.from, pull.from + next.length);
      return changed();
    });
    area.addEventListener('pointerdown', (e) => { const on = numberAt(e); area.classList.toggle('on-number', Boolean(on)); pull = on && { ...on, now: on.word, x: e.clientX, on: false }; });
    for (const name of ['pointerup', 'pointercancel']) area.addEventListener(name, () => { pull = null; });

    const tabs = Object.keys(files).length > 1 ? el('div', { className: 'learn-files' }) : null;
    const showTabs = () => tabs?.replaceChildren(...Object.keys(files).map((name) => el('button', { textContent: name, 'aria-current': String(name === shown), onclick: () => { shown = name; write(); showTabs(); } })));

    const wrong = (text) => shows.replaceChildren(el('pre', { className: 'wrong', textContent: text.replace(/^orion: compilation FAILED.*$/m, '').replaceAll('orion: ERROR at page.or:', 'line ').trim() }));
    async function go(asked) {
      clearTimeout(clock);
      const mine = ++turn, isNew = Object.keys(was).every((name) => files[name] === was[name]);
      said.textContent = isNew ? 'Starting' : 'Compiling';
      try {
        made ||= unpacked(new Uint8Array(await got(`made/${it.id}.bin`, 'arrayBuffer')));
        it.has_picture = hasPicture(made);
        let answer = isNew ? { made } : null, ms = 0;
        if (!isPicture() || !isNew) {
          // What an older text is still doing is of no use to anybody.
          if (busy && busy !== mine) work.drop('');
          busy = mine;
          answer = await work.run(isNew ? { made } : { source: files[first], beside: files }, (part) => {
            if (mine !== turn) return;
            said.textContent = 'Running';
            if (part.out) shows.replaceChildren(el('pre', { textContent: part.out }));
          });
          if (busy === mine) busy = 0;
          ms = answer.ms;
        }
        if (mine !== turn) return;
        if (answer.said !== undefined) { pictures.end(); wrong(answer.said); said.textContent = 'Not right yet'; return; }
        const time = isNew ? '' : `Compiled in ${ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`}`;
        if (answer.made) await picture(answer.made, mine);
        else shows.replaceChildren(el('pre', { textContent: answer.out + (answer.code ? `\n(ended with ${answer.code})` : '') }));
        said.textContent = time;
      } catch (why) {
        if (mine === turn) { wrong(String(why.message || why)); said.textContent = ''; }
      }
    }
    let busy = 0;
    async function picture(made, mine) {
      if (!whole.isConnected) return;
      const canvas = el('canvas', { tabIndex: 0, 'aria-label': it.title }), room = el('div', { className: 'learn-picture' }, canvas), dials = el('div', { className: 'learn-dials' });
      let words = '';
      shows.replaceChildren(room);
      const exports = await pictures.show(made, await work.base(), canvas, (text, isError) => { words += text; if (isError || /^orion: /m.test(words)) { pictures.end(); wrong(words); } });
      if (mine !== turn || !exports) return;
      start.textContent = 'Restart';
      const rows = dialsOf(exports);
      if (!rows.length) return;
      // Only those that are numbers: the kind stands first.
      for (const row of rows.filter(([kind]) => kind === '0')) dials.append(dial(exports, row));
      shows.append(dials);
    }
    write();
    showTabs();
    const whole = el('section', { className: 'learn-program' },
      el('header', {}, el('b', { textContent: it.title }), said, start, again, shell.openIn ? el('button', { textContent: 'Open file', onclick: () => toCode(it.path, 1) }) : null),
      el('div', { className: 'learn-both' }, el('div', {}, tabs, el('div', { className: 'learn-write' }, el('div', {}, under, area))), shows));
    whole.begin = go;
    return whole;
  }

  const wides = new Map();
  function letterWide(font) {
    if (!wides.has(font)) { const pen = document.createElement('canvas').getContext('2d'); pen.font = font; wides.set(font, pen.measureText('0'.repeat(100)).width / 100); }
    return wides.get(font);
  }

  function dial(exports, [, now, , least, most, layer, name]) {
    return dialRow(name, Number(now), Number(least), Number(most), (to) => {
      const text = new TextEncoder().encode(`${layer}\t${name}`).slice(0, 255), at = exports.orion_page_dial();
      new Uint8Array(exports.memory.buffer).set([...text, 0], at);
      exports.orion_page_turn(to);
    });
  }
  function dialRow(name, value, least, most, turned) {
    const says = el('output', { textContent: value }), step = most - least > 20 ? 0.5 : (most - least) / 200;
    const input = el('input', { type: 'range' });
    Object.assign(input, { min: least, max: most, step, value });
    input.addEventListener('input', () => { says.textContent = Number(Number(input.value).toFixed(2)); turned(Number(input.value)); });
    return el('label', {}, el('span', { textContent: name }), input, says);
  }

  // What stands before ` is `, outside of quotes and brackets: that is what one wants to see.
  function asked(text) {
    let deep = 0, quoted = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (c === '\\') i++;
      else if (c === '"') quoted = !quoted;
      else if (!quoted && '([{'.includes(c)) deep++;
      else if (!quoted && ')]}'.includes(c)) deep--;
      else if (!quoted && !deep && text.startsWith(' is ', i) && !/ (and|or) /.test(text)) return text.slice(0, i);
    }
    return text;
  }
  // `f(2) is 4`: proven each time Orion is tested, and here anybody may ask it something else.
  function claim(orb, text) {
    const input = el('input', { value: text, spellcheck: false, 'aria-label': 'An example to change' }), answer = el('output', { className: 'learn-mono' });
    let clock = 0, turn = 0;
    const ask = async () => {
      const mine = ++turn;
      answer.className = 'learn-mono';
      answer.textContent = '…';
      const it = await work.run({ source: `use ${orb}\n\ndefine main():\n    said = ${asked(input.value)}\n    print_line("{said}")\n` }).catch((why) => ({ said: String(why.message || why) }));
      if (mine !== turn) return;
      const wrong = it.said ?? (it.code ? it.out : undefined);
      answer.className = wrong === undefined ? 'learn-mono' : 'learn-mono wrong';
      answer.textContent = wrong === undefined ? (it.out ?? '').trimEnd() : (wrong.split('\n').find((row) => /ERROR/.test(row)) || wrong).replace(/^orion: (ERROR at \S+ - )?/, '');
    };
    input.addEventListener('input', () => { clearTimeout(clock); clock = setTimeout(ask, 150); });
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { clearTimeout(clock); ask(); } });
    return { row: el('div', { className: 'learn-claim' }, input, answer), ask };
  }

  // Who uses it to the right, what it uses to the left, and itself between them.
  function map(fact) {
    const NS = 'http://www.w3.org/2000/svg', narrow = box.clientWidth < NARROW;
    const sv = (kind, given, ...inside) => { const it = document.createElementNS(NS, kind); for (const [name, value] of Object.entries(given)) it.setAttribute(name, value); it.append(...inside); return it; };
    const places = (all, isUse) => {
      const seen = new Map();
      for (const [path, name, line, count] of all) {
        const orb = /^(?:orbs|kits)\/([^/]+)\/lib\.or$/.exec(path)?.[1], where = orb || path.split('/').slice(-2).join('/').replace(/\/src\/main\.or$/, '');
        const isTest = name.startsWith('test_') || path.startsWith('tests/'), key = isTest ? 'tests' : isUse ? `${path}${name}` : path, it = seen.get(key) || { label: isTest ? 'tests' : isUse ? (orb === fact.orb || !orb ? name : `${orb}.${name}`) : where, path, line, count: 0, key: `${orb}.${name}`, isTest, names: new Set() };
        it.count += count; it.names.add(name);
        seen.set(key, it);
      }
      return [...seen.values()].sort((a, b) => a.isTest - b.isTest || b.count - a.count);
    };
    const most = narrow ? 8 : 12, left = places(fact.uses, true), right = places(fact.used_by, false);
    if (!left.length && !right.length) return null;
    const wide = narrow ? 360 : 860, rows = Math.max(Math.min(left.length, most), Math.min(right.length, most), 3), high = rows * 24 + 62, mid = high / 2 + 8;
    // With nothing on one side it stands nearer to that side.
    const me = wide * (!left.length ? 0.2 : !right.length ? 0.8 : 0.5), far = wide * (narrow && left.length && right.length ? 0.14 : 0.23);
    const out = sv('svg', { class: 'learn-map', viewBox: `0 0 ${wide} ${high}`, role: 'group', 'aria-label': `What ${fact.name} uses and who uses it` });
    const stars = (all, isRight) => {
      const some = all.slice(0, most), from = mid - (some.length - 1) * 12;
      some.forEach((it, i) => {
        // Not in a straight row: a constellation.
        const x = me + (isRight ? 1 : -1) * (far + ((i * 37) % 5) * (narrow ? 3 : 9)), y = from + i * 24, size = Math.min(1.8 + Math.log2(it.count + 1) * 0.7, 6);
        out.append(sv('line', { x1: me, y1: mid, x2: x, y2: y }));
        const own = facts.has(it.key) && !it.isTest && !isRight, many = isRight && it.count > 1 ? `  ${it.count}` : '';
        const fits = Math.floor(((isRight ? wide - x : x) - 20) / 7) - many.length, label = it.label.length > fits ? `${it.label.slice(0, fits - 1)}…` : it.label;
        const star = sv('g', own || shell.openIn ? { tabindex: 0, role: 'link' } : {}, sv('circle', { cx: x, cy: y, r: size }), sv('text', { x: x + (isRight ? 11 : -11), y: y + 4, 'text-anchor': isRight ? 'start' : 'end' }, label + many), sv('title', {}, `${it.path}:${it.line}${isRight ? `\n${[...it.names].slice(0, 12).join(', ')}` : ''}`));
        const to = () => own ? open(it.key) : toCode(it.path, it.line);
        star.addEventListener('click', to);
        star.addEventListener('keydown', (e) => { if (e.key === 'Enter') to(); });
        out.append(star);
      });
    };
    stars(left, false);
    stars(right, true);
    const more = (all) => all.length > most ? `, ${all.length - most} more` : '';
    out.append(sv('text', { class: 'learn-sort', x: 14, y: 20 }, left.length ? `Uses${more(left)}` : 'Uses nothing of its own'), sv('text', { class: 'learn-sort', x: wide - 14, y: 20, 'text-anchor': 'end' }, right.length ? `Used by${more(right)}` : 'Used by nothing here'));
    out.append(sv('g', { class: 'is-me' }, sv('circle', { cx: me, cy: mid, r: 5 }), sv('text', { x: me, y: mid - 13, 'text-anchor': 'middle' }, fact.name)));
    return out;
  }

  // The same words that `orbit map` gives an AI.
  const asWords = (fact) => [`${fact.orb}.${fact.name}  ${fact.path}:${fact.line}`, fact.note && `# ${fact.note.replaceAll('\n', '\n# ')}`, fact.head, ...fact.examples.map((it) => `    example ${it}`), fact.uses.length && `uses: ${fact.uses.map(([, name]) => name).join(', ')}`, `used by: ${fact.used_by.map(([path, name, line]) => `${path} ${name} ${line}`).slice(0, 24).join('; ') || 'nothing here'}`].filter(Boolean).join('\n');

  function card(fact) {
    const head = el('pre'), link = linkIn(fact.orb), said = el('p');
    head.append(painted(fact.head.replace(/^public /, '').replace(/:$/, ''), (word) => word === fact.name ? null : link(word)));
    said.append(inline(told(fact.note).replace(/(\S)\n(?=\S)/g, '$1 '), link));
    const claims = fact.examples.map((text) => claim(fact.orb, text));
    const out = el('div', { className: 'learn-card' }, head, told(fact.note) ? said : null, ...claims.map((it) => it.row), map(fact), el('div', { className: 'learn-row' },
      el('button', { textContent: 'Copy for Claude', onclick: (e) => copy(asWords(fact), e.currentTarget) }),
      shell.openIn ? el('button', { textContent: `Open ${fact.path}:${fact.line}`, onclick: () => toCode(fact.path, fact.line) }) : el('span', { className: 'learn-said learn-mono', style: 'align-self:center', textContent: `${fact.path}:${fact.line}` })));
    // One after another: they share one compiler.
    (async () => { for (const it of claims) { if (!out.isConnected && it !== claims[0]) return; await it.ask(); } })();
    return out;
  }

  const items = new Map();
  function toggle(name, on) {
    const it = items.get(name);
    if (!it || on === Boolean(it.dataset.open)) return it;
    if (on) { it.dataset.open = 'true'; it.append(card(facts.get(`${page.orb}.${name}`))); } else { delete it.dataset.open; it.lastChild.remove(); }
    it.firstChild.setAttribute('aria-expanded', String(on));
    return it;
  }
  function showPage() {
    pictures.end();
    items.clear();
    const link = linkIn(page.orb), text = page.guide.replace(/^# .*\n+/, ''), lead = text.split(/\n\s*\n/)[0], first = el('p', { className: 'learn-lead' });
    first.append(inline(lead.replaceAll('\n', ' '), link));
    const row = (fact) => {
      const it = el('div', { className: 'learn-item' }, el('button', { 'aria-expanded': 'false', onclick: () => toggle(fact.name, !it.dataset.open) }, el('span', { className: 'learn-mono', textContent: fact.name }), el('span', { textContent: sentence(fact.note).replaceAll('`', '') })));
      items.set(fact.name, it);
      return it;
    };
    const parts = (name, all) => all.length ? [el('h2', { textContent: name }), el('div', { className: 'learn-list' }, ...all.map(row))] : [];
    const programs = page.examples.map((it) => ({ it, view: program(it) }));
    main.replaceChildren(el('article', { className: 'learn-page' }, el('h1', { textContent: page.orb }), first,
      ...programs.flatMap(({ it, view }) => { const about = el('p', { className: 'learn-lead' }); about.append(inline(it.about, link)); return [view, about]; }),
      ...parts('Functions', page.facts.filter((fact) => fact.kind !== 'type')), ...parts('Types', page.facts.filter((fact) => fact.kind === 'type')), guide(text.slice(lead.length), link)));
    main.scrollTop = 0;
    showList();
    programs[0]?.view.begin();
  }

  // An address holds only letters, digits and hyphens on some hosts: `craft-craft-turn` is `craft.craft_turn`.
  const plain = (name) => name.replace(/[._]/g, '-');
  const known = (what) => [...pages.map((one) => one.orb), ...facts.keys()].find((name) => name === what || plain(name) === what) || what;
  // `craft`, or `craft.craft_turn`.
  function open(what) {
    const [orb, name] = known(String(what || page.orb)).split('.'), next = pages.find((one) => one.orb === orb);
    if (!next) return false;
    if (next !== page || !main.firstChild) { page = next; showPage(); }
    if (name) toggle(name, true)?.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    else main.scrollTop = 0;
    shell.went?.(plain(name ? `${orb}.${name}` : orb));
    return true;
  }
  showPage();
  // A tab that is not seen draws nothing.
  shell.shown?.((is) => { if (!is) pictures.end(); });

  return {
    open,
    focus: () => search.focus(),
    commands: () => pages.map((one) => ({ id: `learn.${one.orb}`, name: `Learn: ${one.orb}`, run: () => open(one.orb) })),
  };
}
