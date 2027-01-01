// The tab "Learn": what Orion's orbs are, made out of the code by tools/learn.sh. A program can be
// changed where it is read, for the compiler itself is in the page (run.js).
//
//   const tab = await mount(box, shell)     tab.open('craft.craft_turn')
//
// `shell.went(name)` hears what was opened, for the address.
// `shell` is the workbench it stands in, and all of it is optional: without one it is a page of its own.
import { atStart, isDone, numbersIn, numbersOf, rowOf, seenAt, shapeOf, standsFor, withNumber, WORD } from './numbers.js';
import { PARTS } from './parts.js';
import { hasPicture, join, unpacked } from './run.js';
import { SIGNS } from './signs.js';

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

function sign(name, size = 16) {
  const it = el('span', { className: 'learn-sign' });
  it.innerHTML = `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${SIGNS[name] || SIGNS.orb}</svg>`;
  return it;
}
// The mark of Orion's documentation: an open book that an orbit cuts, with an amber ribbon.
const MARK = '<svg width="22" height="22" viewBox="0 0 64 64" aria-hidden="true"><path d="M7 16Q20 10 30 18V51Q20 43 7 47ZM34 18Q44 10 57 16V47Q44 43 34 51Z" fill="currentColor"/><path d="M8 46L57 23" stroke="var(--side)" stroke-width="4"/><path fill="#F4A928" d="M45 13H52V26L48.5 23 45 26Z"/></svg>';

// --- Code in colours ---

const KEY = new Set('if then else choose loop break continue in where return require ensure defer use public external define type effect handle perform resume not and or deterministic parallel edit collect is try given to until while by of measure embed as proven'.split(' '));
const KIND = new Set('number truth text table list maybe result function'.split(' '));
// `link(word)` answers what a name goes to, or nothing, and `number(it)` is given each number.
function painted(source, link, number) {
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
    if (count && number) number(it);
    out.append(it);
  }
  out.append(source.slice(at));
  return out;
}

const copy = (text, button) => navigator.clipboard?.writeText(text).then(() => { button.classList.add('is-done'); button.setAttribute('aria-label', 'Copied'); setTimeout(() => { button.classList.remove('is-done'); button.setAttribute('aria-label', 'Copy'); }, 1200); }).catch(() => {});
const copier = (text) => el('button', { className: 'learn-copy', 'aria-label': 'Copy', title: 'Copy', onclick: (e) => copy(text(), e.currentTarget) }, sign('copy'), sign('keep'));
// Code that is only read.
function box_of(code, name, link) {
  const it = el('code');
  it.append(name === 'orion' ? painted(code, link) : code);
  const rows = code.split('\n').length, more = rows > 14 ? el('button', { className: 'learn-more', onclick: () => { all.classList.remove('is-long'); more.remove(); } }, sign('chevron-down', 14), `All ${rows} lines`) : null;
  const all = el('div', { className: more ? 'learn-box is-long' : 'learn-box' }, el('header', {}, el('span', { className: 'learn-mono', textContent: name || 'text' }), copier(() => code)), el('pre', {}, it), more);
  return all;
}

// --- The guide: what our own READMEs use of Markdown ---

function inline(text, link) {
  const out = document.createDocumentFragment();
  let at = 0;
  for (const m of text.matchAll(/`([^`]+)`|\*\*(.+?)\*\*|\[((?:[^\]`]|`[^`]*`)+)\]\(([^)\s]+)\)|(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])/g)) {
    out.append(text.slice(at, m.index));
    at = m.index + m[0].length;
    if (m[1] !== undefined) {
      const to = link(m[1]);
      out.append(el('code', { className: to ? 'learn-link' : '', textContent: m[1], ...(to && { onclick: to }) }));
    } else if (m[2] !== undefined) { const it = el('b'); it.append(inline(m[2], link)); out.append(it); } else if (m[5] !== undefined) out.append(el('i', { textContent: m[5] })); else {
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
      const isEffect = /^(effect|config|scene) /.test(code[0] || '');
      out.append(box_of(code.join('\n'), /^```(orion)?$/.test(row) && !isEffect ? 'orion' : row.slice(3) || (isEffect ? code[0].split(' ')[0] : ''), link));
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
    } else if (/^!\[/.test(row)) {
      const [, says, from] = /^!\[([^\]]*)\]\(([^)]+)\)/.exec(row);
      out.append(el('img', { src: here(from).href, alt: says, loading: 'lazy' }));
      i++;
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

// One program with a picture at a time: a card has room for few, and a phone for fewer. On a
// computer the one before goes on until the next one draws.
const pictures = {
  now: null, turn: 0,
  // `ready(raw)` is told before it begins. Answers nothing when something else was asked for while it started.
  async show(made, base, canvas, write, ready) {
    const mine = ++this.turn;
    if (innerWidth < NARROW) this.drop();
    if (!await navigator.gpu?.requestAdapter()) { this.drop(); throw new Error(NO_CARD); }
    const { screenProgram, OrionExit } = await import(here('engine.js'));
    const own = await screenProgram(canvas, await WebAssembly.compile(base), write);
    if (mine !== this.turn) { own.drop(); return null; }
    own.joins = (raw) => { join(raw, made); ready?.(raw); };
    own.stopped = (why) => { if (!(why instanceof OrionExit && !why.code)) write(`${why.message}\n`, true); };
    let exports;
    try { ({ exports } = await own.start()); } catch (why) { own.drop(); throw why; }
    if (mine !== this.turn) { own.drop(); return null; }
    this.drop();
    this.now = own;
    return exports;
  },
  drop() { this.now?.drop(); this.now = null; },
  end() { this.turn++; this.drop(); },
};
const NO_CARD = 'This one draws with WebGPU, and this browser has none. Newer Chrome, Edge and Safari have it.';

// Kind, now, first, least, most, layer, name and choices: runtime/dials.c.
function dialsOf(exports) {
  const all = new Uint8Array(exports.memory.buffer), from = exports.orion_page_dials();
  return new TextDecoder().decode(all.subarray(from, all.indexOf(0, from))).split('\n').filter(Boolean).map((row) => row.split('\t'));
}
function turn(exports, layer, name, to) {
  new Uint8Array(exports.memory.buffer).set([...new TextEncoder().encode(`${layer}\t${name}`).slice(0, 255), 0], exports.orion_page_dial());
  exports.orion_page_turn(to);
}
// What was made, with other words in place of those it embeds: `texts` holds [was, now], as long as each other.
function reworded(made, texts) {
  const utf8 = new TextEncoder(), put = made.put.map(([at, bytes]) => [at, bytes]);
  for (const [was, now] of texts) {
    const from = utf8.encode(was), to = utf8.encode(now);
    const found = put.some((it) => {
      const [at, bytes] = it;
      for (let i = bytes.indexOf(from[0]); i >= 0; i = bytes.indexOf(from[0], i + 1)) {
        if (!from.every((c, n) => bytes[i + n] === c)) continue;
        it[1] = bytes.slice();
        it[1].set(to, i);
        return true;
      }
      return false;
    });
    if (!found) return null;
  }
  return { ...made, put };
}

// --- The tab ---

export async function mount(box, shell = {}) {
  if (!document.querySelector('link[data-learn]')) document.head.append(el('link', { rel: 'stylesheet', href: here('learn.css').href, 'data-learn': '' }));
  const pages = await got('learn.json', 'json'), work = newWorkshop();
  const facts = new Map(pages.flatMap((page) => page.facts.map((fact) => [`${page.orb}.${fact.name}`, { ...fact, orb: page.orb }])));
  const side = el('nav', { className: 'learn-side', 'aria-label': 'Libraries' }), main = el('main', { className: 'learn-main' });
  const whole = el('div', { className: 'learn' }, side, main);
  box.replaceChildren(whole);
  // `orbit learn` in somebody's own project puts pages made of that code first.
  const own = pages.filter((one) => one.own);
  let page = own[0] || pages.find((one) => one.orb === 'vfx') || pages[0];
  const signOf = (orb) => PARTS.flatMap((part) => part.groups).find(([, , all]) => all.includes(orb))?.[1] || 'orb';
  // Who uses what is the largest part, and only asked for when a function is opened.
  const webs = once(() => got('uses.json', 'json'));

  const sentence = (note) => note.split('no example:')[0].replace(/\s+/g, ' ').trim().split(/(?<=\.) /)[0];
  const told = (note) => note.split(/^no example:/m)[0].trim();
  const linkIn = (orb) => (word, isPath) => {
    if (isPath) { const name = (/(?:^|\/)orbs?\/([a-z_0-9]+)/.exec(word) || /^\.\.\/([a-z_0-9]+)/.exec(word))?.[1]; return pages.some((one) => one.orb === name) ? () => open(name) : null; }
    const key = word.includes('.') ? word : `${orb}.${word}`;
    return facts.has(key) ? () => open(key) : null;
  };
  const toCode = (path, line) => shell.openIn && shell.openIn('files', path, line);

  // --- The menu to the side ---

  const theme = {
    now: () => whole.dataset.theme || 'dark',
    set(to) { whole.dataset.theme = to; try { localStorage.setItem('orion learn', to); } catch { /* a page that may keep nothing */ } },
  };
  try { const kept = localStorage.getItem('orion learn'); if (kept === 'light' || kept === 'dark') whole.dataset.theme = kept; } catch { /* the same */ }
  whole.dataset.theme = theme.now();

  const has = (orb) => pages.some((one) => one.orb === orb);
  const parts = PARTS.map((part) => ({ ...part, groups: part.groups.map(([name, its, all]) => [name, its, all.filter(has)]).filter(([, , all]) => all.length) })).filter((part) => part.groups.length);
  if (own.length) parts.unshift({ name: 'Yours', says: 'Made of your own code', groups: [['Your program', 'play', own.map((one) => one.orb)]] });
  const placed = new Set(parts.flatMap((part) => part.groups.flatMap(([, , all]) => all))), rest = pages.map((one) => one.orb).filter((orb) => !placed.has(orb));
  if (rest.length) parts.push({ name: 'More', says: 'The other libraries', groups: [['Libraries', 'orb', rest]] });
  // A guide has a title of its own.
  const nameOf = (orb) => pages.find((one) => one.orb === orb)?.title || orb;
  const partOf = (orb) => parts.find((part) => part.groups.some(([, , all]) => all.includes(orb)));
  // The groups that somebody has opened, beside the one that the page is in.
  const unfolded = new Set();
  let choosing = false;
  function showSide() {
    const part = partOf(page.orb), was = side.querySelector('.learn-names')?.scrollTop || 0;
    const mark = el('b', { className: 'learn-mark' });
    mark.innerHTML = MARK;
    mark.append('Orion');
    const swap = (to) => el('button', { 'aria-label': `${to === 'dark' ? 'Dark' : 'Light'}`, title: to === 'dark' ? 'Dark' : 'Light', 'aria-pressed': String(theme.now() === to), onclick: () => { theme.set(to); showSide(); } }, sign(to === 'dark' ? 'moon' : 'light', 15));
    side.replaceChildren(
      el('header', {}, mark, el('button', { className: 'learn-plain', 'aria-label': 'Hide the menu', title: 'Hide the menu', onclick: () => { whole.classList.remove('is-open'); whole.classList.add('is-alone'); } }, sign('panel-left'))),
      el('button', { className: 'learn-find', onclick: find }, sign('search', 15), 'Search', el('span', {}, el('kbd', { textContent: /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘' : 'Ctrl' }), el('kbd', { textContent: 'K' }))),
      el('div', { className: 'learn-part' },
        el('button', { 'aria-expanded': String(choosing), onclick: () => { choosing = !choosing; showSide(); } }, sign('library', 16), part.name, sign('chevron-down', 14)),
        choosing ? el('div', {}, ...parts.map((one) => el('button', { 'aria-current': String(one === part), onclick: () => { choosing = false; open(one.groups[0][2][0]); } }, el('b', { textContent: one.name }), el('small', { textContent: one.says })))) : null),
      el('div', { className: 'learn-names' }, ...part.groups.map(([name, its, all]) => {
        const isOpen = part.groups.length < 3 || unfolded.has(name);
        return el('section', {}, el('button', { 'aria-expanded': String(isOpen), onclick: () => { if (isOpen) unfolded.delete(name); else unfolded.add(name); showSide(); } }, sign(its), name, sign('chevron-right', 14)),
          isOpen ? el('div', {}, ...all.map((orb) => el('button', { 'aria-current': String(orb === page.orb), onclick: () => open(orb) }, nameOf(orb)))) : null);
      })),
      el('footer', {}, el('a', { href: here('llms.txt').href, target: '_blank', rel: 'noopener', textContent: 'For an AI', title: 'llms.txt: every library as Markdown' }), el('span', {}, swap('light'), swap('dark'))));
    side.querySelector('.learn-names').scrollTop = was;
  }

  // --- Search over everything ---

  const finds = pages.flatMap((one) => [
    { name: nameOf(one.orb), kind: signOf(one.orb), says: one.guide.replace(/^# .*\n+/, '').split('\n\n')[0].replaceAll('\n', ' '), to: one.orb, is: 3 },
    ...one.examples.map((it) => ({ name: it.title, kind: 'play', says: it.about.replaceAll('\n', ' '), orb: one.orb, to: one.orb, is: 2 })),
    ...[...one.guide.replace(/^```[\s\S]*?^```/gm, '').matchAll(/^##+ (.+)$/gm)].map(([, name]) => ({ name, kind: 'text', says: '', orb: one.orb, to: one.orb, part: name, is: 1 })),
    ...one.facts.map((fact) => ({ name: fact.name, kind: 'code', says: sentence(fact.note), more: `${fact.head} ${fact.note}`, orb: one.orb, to: `${one.orb}.${fact.name}`, is: 1 })),
  ]).map((it) => ({ ...it, low: it.name.toLowerCase(), all: `${it.name} ${it.orb || ''} ${it.says} ${it.more || ''}`.toLowerCase() }));
  function find() {
    whole.classList.remove('is-open');
    if (whole.querySelector('.learn-over')) return;
    const input = el('input', { type: 'search', placeholder: 'Search', 'aria-label': 'Search everything', autocomplete: 'off', spellcheck: false }), list = el('div', { role: 'listbox' });
    const over = el('div', { className: 'learn-over', onclick: (e) => { if (e.target === over) over.remove(); } }, el('div', { role: 'dialog', 'aria-label': 'Search' }, el('label', {}, sign('search', 18), input, el('kbd', { textContent: 'Esc' })), list));
    let hits = [], at = 0;
    const go = (it) => { over.remove(); open(it.to); if (it.part) to_part(it.part); };
    const mark = () => { [...list.children].forEach((row, i) => row.setAttribute('aria-selected', String(i === at))); list.children[at]?.scrollIntoView({ block: 'nearest' }); };
    const show = () => {
      const words = input.value.toLowerCase().split(/[\s.]+/).filter(Boolean);
      const score = (it) => { let sum = it.is / 10; for (const word of words) { if (it.low === word) sum += 12; else if (it.low.startsWith(word)) sum += 7; else if (it.low.includes(word)) sum += 4; else if (it.all.includes(word)) sum += 1; else return 0; } return sum; };
      hits = (words.length ? finds.map((it) => [score(it), it]).filter(([n]) => n).sort((a, b) => b[0] - a[0]).map(([, it]) => it) : finds.filter((it) => it.is === 3)).slice(0, 40);
      at = 0;
      list.replaceChildren(...(hits.length ? hits.map((it) => el('button', { role: 'option', tabIndex: -1, onclick: () => go(it) }, sign(it.kind), el('span', {}, el('b', { className: it.kind === 'code' ? 'learn-mono' : '', textContent: it.name }), it.says ? el('small', { textContent: it.says.replaceAll('`', '') }) : null), it.orb ? el('i', { textContent: nameOf(it.orb) }) : null)) : [el('p', { textContent: `Nothing is named or described by “${input.value}”.` })]));
      if (hits.length) mark();
    };
    input.addEventListener('input', show);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : hits.length - 1)) % (hits.length || 1); mark(); }
      if (e.key === 'Enter' && hits[at]) go(hits[at]);
      if (e.key === 'Escape') { e.preventDefault(); over.remove(); }
    });
    whole.append(over);
    show();
    input.focus();
  }
  (shell.openIn ? box : document).addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); find(); } });

  // --- A program that can be changed, and what it does ---

  const done = new Set();
  try { for (const name of JSON.parse(localStorage.getItem('orion learn done')) || []) done.add(name); } catch { /* a page that may keep nothing */ }
  const keepDone = () => { try { localStorage.setItem('orion learn done', JSON.stringify([...done])); } catch { /* the same */ } };

  function program(it) {
    const first = it.path.split('/').pop(), files = { [first]: it.source, ...it.beside }, was = { ...files }, shows = it.shows;
    let shown = shows?.opens || first, made = null, asked = 0, clock = 0, ran = null, layer = '', lit = null, busy = 0;
    const said = el('span', { className: 'learn-said', role: 'status' }), wrongs = el('pre', { className: 'learn-wrong', hidden: true });
    const again = el('button', { className: 'learn-plain', 'aria-label': 'As it was', title: 'As it was', hidden: true, onclick: () => { Object.assign(files, was); write(); changed(); } }, sign('revert'));
    const under = el('pre'), area = el('textarea', { spellcheck: false, autocapitalize: 'off', autocomplete: 'off', 'aria-label': `The code of ${it.title}` });
    area.setAttribute('autocorrect', 'off');
    const code = el('div', { className: 'learn-write' }, el('div', {}, under, area)), out = el('pre', { className: 'learn-out' });
    const room = el('div', { className: 'learn-stage' }), stars = el('div', { className: 'learn-stars' }), dials = el('div', { className: 'learn-dials' });
    if (it.still) room.style.backgroundImage = `url("${here(it.still).href}")`;
    const canTurn = new Set(it.live || []);

    // The rows that the picture is about, and the rest when it is asked for.
    const parts = shows ? [...(shows.points || []).map((one) => one.row), ...(shows.lines || [])] : [];
    let isWhole = !shows;
    const more = shows ? el('button', { className: 'learn-more', onclick: () => { isWhole = !isWhole; paint(); } }) : null;
    function paint() {
      const text = files[shown], rows = text.split('\n'), isFolded = !isWhole && shown === first;
      const near = shows && shown === first ? parts.map((part) => rowOf(text, part)) : [];
      let which = 0;
      const all = numbersOf(text);
      under.replaceChildren(...rows.map((row, i) => {
        const line = el('div', { className: isFolded && !near.includes(i) ? 'is-away' : lit !== null && near[lit] === i ? 'is-lit' : '' });
        line.append(painted(row, null, (span) => {
          const own = all[which];
          span.dataset.which = which;
          if (shown !== first || own.dial || (canTurn.has(which) && !own.isEnd)) span.classList.add('is-loose');
          which++;
        }), row ? '' : ' ');
        if (isFolded) line.style.textIndent = `-${/^ */.exec(row)[0].length}ch`;
        if (near.includes(i)) line.dataset.point = near.indexOf(i);
        return line;
      }));
      code.classList.toggle('is-folded', isFolded);
      if (more) { more.hidden = shown !== first; more.replaceChildren(sign(isWhole ? 'chevron-right' : 'chevron-down', 14), isWhole ? 'Only the lines that matter' : `All ${rows.length} lines`); more.classList.toggle('is-whole', isWhole); }
      again.hidden = Object.keys(was).every((name) => files[name] === was[name]);
    }
    const write = () => { area.value = files[shown]; paint(); };
    const light = (which) => { if (which !== lit) { lit = which; paint(); if (shows?.points) [...stars.children].forEach((star, i) => star.classList.toggle('is-lit', i === which)); } };

    // What the numbers are to be against what it was made with, by the names of its dials, or
    // nothing when it has to be compiled again.
    const turnsFrom = (source, isMade) => {
      const now = files[first];
      if (shapeOf(now) !== shapeOf(source)) return null;
      const before = numbersOf(source), out = [], begins = atStart(now);
      let again = false;
      const fine = numbersOf(now).every((one, which) => {
        if (one.word === before[which].word) return true;
        if (!one.dial && !(isMade && canTurn.has(which))) return false;
        out.push([one.dial || standsFor(which), Number(one.word.replaceAll('_', ''))]);
        again ||= begins(which);
        return true;
      });
      return fine ? { all: out, again } : null;
    };
    const wordsFit = () => Object.keys(it.beside || {}).every((name) => files[name] === was[name] || new TextEncoder().encode(files[name].trimEnd()).length <= (it.room?.[name] || 0));
    function changed() {
      clearTimeout(clock);
      if (!it.has_picture) { clock = setTimeout(go, 60); return; }
      const turns = ran && turnsFrom(ran.source, ran.isMade), sameWords = ran && Object.keys(it.beside).every((name) => files[name] === ran.files[name]);
      if (turns) for (const [name, to] of turns.all) turn(ran.exports, '', name, to);
      if (turns && sameWords && !turns.again) { ran.source = files[first]; showDials(); look(); return; }
      // A text it embeds, or a number it begins with: it begins again, and is not compiled.
      const isQuick = it.live && turnsFrom(was[first], true) && wordsFit();
      clock = setTimeout(go, isQuick ? 220 : 700);
    }
    const put = (which, to) => {
      const text = withNumber(files[shown], which, to);
      if (text === files[shown]) return;
      files[shown] = text;
      write();
      changed();
    };
    // The dial of that name, with how far it goes.
    const dialAt = (name) => {
      const all = numbersOf(files[first]), which = all.findIndex((one) => one.dial === name);
      return which < 0 ? null : { which, value: Number(all[which].word), least: Number(all[which + 1].word), most: Number(all[which + 2].word) };
    };
    const turnDial = (name, to) => { const own = dialAt(name), at = shown; if (!own) return; shown = first; put(own.which, Math.min(own.most, Math.max(own.least, to))); if (at !== first) { shown = at; write(); } };

    area.addEventListener('input', () => { files[shown] = area.value; paint(); changed(); });
    area.addEventListener('keydown', (e) => {
      if (e.key === 'Tab' && !e.shiftKey) { e.preventDefault(); area.setRangeText('    ', area.selectionStart, area.selectionEnd, 'end'); files[shown] = area.value; paint(); changed(); }
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); clearTimeout(clock); go(); }
      if (e.key === 'Escape') area.blur();
    });
    // A number is pulled sideways, wherever it stands.
    const numberAt = (e) => document.elementsFromPoint(e.clientX, e.clientY).find((one) => one.dataset?.which !== undefined && under.contains(one));
    let pull = null;
    code.addEventListener('pointerdown', (e) => {
      const span = numberAt(e);
      if (!span) return;
      const which = Number(span.dataset.which), one = numbersOf(files[shown])[which], value = Number(one.word.replaceAll('_', ''));
      if (Number.isNaN(value)) return;
      const after = (one.word.split('.')[1] || '').length, own = one.dial && dialAt(one.dial);
      pull = { which, value, x: e.clientX, on: false, own, least: own ? own.least : one.signed ? -Infinity : 0, most: own ? own.most : Infinity, step: own ? Math.max((own.most - own.least) / 200, 10 ** -after) : after ? 10 ** -after : value >= 100 ? 10 ** (Math.floor(Math.log10(value)) - 1) : 1 };
    });
    code.addEventListener('pointermove', (e) => {
      if (!pull) { code.classList.toggle('on-number', Boolean(numberAt(e))); return; }
      const far = e.clientX - pull.x;
      if (!pull.on && Math.abs(far) < 4) return;
      if (!pull.on) { pull.on = true; code.setPointerCapture(e.pointerId); code.classList.add('on-number'); }
      e.preventDefault();
      put(pull.which, Math.min(pull.most, Math.max(pull.least, pull.value + Math.round(far / (pull.own ? 2 : 6)) * pull.step)));
    });
    for (const name of ['pointerup', 'pointercancel']) code.addEventListener(name, () => { pull = null; });
    code.addEventListener('pointerover', (e) => { const row = e.target.closest?.('[data-point]'); if (row && !pull) light(Number(row.dataset.point)); });
    code.addEventListener('pointerleave', () => { if (!pull) light(null); });

    // The things in the picture: each has a star that lights its line, and turns its number.
    if (shows?.points) {
      shows.points.forEach((one, i) => {
        const value = el('output'), star = el('button', { className: 'learn-star', title: one.says, 'aria-label': `${one.name}. ${one.says}` }, el('i'), el('span', { textContent: one.name }), value);
        let from = null;
        star.addEventListener('pointerenter', () => light(i));
        star.addEventListener('focus', () => light(i));
        star.addEventListener('pointerleave', () => { if (!from) light(null); });
        star.addEventListener('click', () => { if (one.press && ran) turn(ran.exports, '', one.press, 1); });
        star.addEventListener('keydown', (e) => { const by = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key], own = by && one.dial && dialAt(one.dial); if (own) { e.preventDefault(); turnDial(one.dial, own.value + by * (own.most - own.least) / 40); } });
        star.addEventListener('pointerdown', (e) => { const own = one.dial && dialAt(one.dial); if (own) { from = { x: e.clientX, y: e.clientY, own }; star.setPointerCapture(e.pointerId); } });
        star.addEventListener('pointermove', (e) => { if (from) { const by = one.pull === 'up' ? (from.y - e.clientY) / room.clientHeight : (e.clientX - from.x) / room.clientWidth; turnDial(one.dial, from.own.value + by * 1.6 * (from.own.most - from.own.least)); } });
        for (const name of ['pointerup', 'pointercancel']) star.addEventListener(name, () => { from = null; });
        stars.append(star);
      });
      // Pulling the picture itself goes round what it shows.
      let from = null;
      const eye = () => shows.eye && numbersIn(files[first], shows.eye);
      room.addEventListener('pointerdown', (e) => { const all = eye(); if (!e.target.closest('.learn-star') && all?.[3].dial) { from = { x: e.clientX, y: e.clientY, turned: all[3], tilt: all[4] }; room.setPointerCapture(e.pointerId); } });
      room.addEventListener('pointermove', (e) => { if (!from) return; const { turned, tilt } = from; turnDial(turned.dial, turned.value - (e.clientX - from.x) * 0.006); if (tilt.dial) turnDial(tilt.dial, tilt.value + (e.clientY - from.y) * 0.004); });
      for (const name of ['pointerup', 'pointercancel']) room.addEventListener(name, () => { from = null; });
      const place = () => {
        if (!whole.isConnected) return;
        const all = eye()?.map((one) => one.value), wide = room.clientWidth / room.clientHeight;
        shows.points.forEach((one, i) => {
          const star = stars.children[i], at = one.on || (all?.length === 6 && seenAt(one.at, all, wide)), own = one.dial && dialAt(one.dial);
          star.hidden = !at || at[0] < 0.02 || at[0] > 0.98 || at[1] < 0.03 || at[1] > 0.97;
          if (at) { star.style.left = `${(at[0] * 100).toFixed(2)}%`; star.style.top = `${(at[1] * 100).toFixed(2)}%`; star.classList.toggle('to-left', at[0] > 0.8); }
          star.querySelector('output').textContent = own ? String(own.value) : '';
        });
        requestAnimationFrame(place);
      };
      requestAnimationFrame(place);
    }

    const tabs = el('div', { className: 'learn-files' });
    const showTabs = () => tabs.replaceChildren(...Object.keys(files).map((name) => el('button', { className: 'learn-mono', textContent: name, 'aria-current': String(name === shown), onclick: () => { shown = name; write(); showTabs(); } })));

    const wrong = (text) => { wrongs.hidden = !text; wrongs.textContent = text.replace(/^orion: compilation FAILED.*$/m, '').replaceAll('orion: ERROR at page.or:', 'line ').replace(/^orion: ERROR at (ui\/.*?):/gm, '$1, line ').trim(); };
    async function go() {
      clearTimeout(clock);
      const mine = ++asked;
      try {
        made ||= unpacked(new Uint8Array(await got(`made/${it.id}.bin`, 'arrayBuffer')));
        it.has_picture = hasPicture(made);
        const isNew = Object.keys(was).every((name) => files[name] === was[name]);
        const turns = it.live ? turnsFrom(was[first], true) : isNew ? { all: [] } : null;
        const fits = (isNew || (it.live && wordsFit())) && turns;
        const own = fits && reworded(made, Object.keys(it.beside || {}).filter((name) => files[name] !== was[name]).map((name) => [was[name].trimEnd().padEnd(it.room[name], '\n'), files[name].trimEnd().padEnd(it.room[name], '\n')]));
        const now = { source: files[first], files: { ...files }, isMade: Boolean(own) };
        if (own && it.has_picture) { said.textContent = ''; await picture(own, mine, now, turns.all); if (mine === asked) { wrong(''); said.textContent = ''; } return; }
        said.textContent = isNew ? '' : it.has_picture ? 'Compiling' : '';
        // What an older text is still doing is of no use to anybody.
        if (busy && busy !== mine) work.drop('');
        busy = mine;
        const answer = await work.run(own ? { made: own } : { source: files[first], beside: Object.fromEntries(Object.entries(files).filter(([name]) => name !== first)) }, (part) => { if (mine === asked && part.out) out.textContent = part.out; });
        if (busy === mine) busy = 0;
        if (mine !== asked) return;
        if (answer.said !== undefined) { wrong(answer.said); said.textContent = ''; return; }
        if (answer.made) await picture(answer.made, mine, now, []);
        else out.textContent = answer.out + (answer.code ? `\n(ended with ${answer.code})` : '');
        if (mine !== asked) return;
        wrong('');
        look();
        said.textContent = isNew ? '' : `Compiled in ${answer.ms < 1000 ? `${Math.round(answer.ms)} ms` : `${(answer.ms / 1000).toFixed(1)} s`}`;
      } catch (why) {
        if (mine === asked) { wrong(String(why.message || why)); said.textContent = ''; room.classList.toggle('is-still', why.message === NO_CARD); }
      }
    }
    async function picture(from, mine, now, turns) {
      if (!whole.isConnected) return;
      const canvas = el('canvas', { tabIndex: 0, 'aria-label': it.title }), before = [...room.querySelectorAll('canvas')];
      let words = '';
      // The file its dials belong to, as the one that ran before says: each is there from its first use.
      layer ||= (ran && dialsOf(ran.exports)[0]?.[5]) || '';
      room.prepend(canvas);
      const exports = await pictures.show(from, await work.base(), canvas, (text, isError) => { words += text; if (isError || /^orion: /m.test(words)) { pictures.end(); ran = null; wrong(words); } }, (raw) => { if (layer) for (const [name, to] of turns) turn(raw, layer, name, to); });
      if (mine !== asked || !exports) { canvas.remove(); return; }
      ran = { ...now, exports };
      // What was turned while it started.
      changed();
      let left = 4;
      const reveal = () => { if (left--) requestAnimationFrame(reveal); else { canvas.classList.add('is-seen'); before.forEach((one) => one.remove()); } };
      reveal();
    }
    // Something to try, each with a star that is lit once it is done, and stays so.
    const tries = (shows?.tries || []).map((one, i) => {
      const name = `${it.id} ${i + 1}`, row = el('button', { onclick: () => {
        shown = one.file || first;
        isWhole ||= !one.dial && shown === first;
        write();
        showTabs();
        under.children[rowOf(files[shown], one.dial ? `dial("${one.dial}"` : one.row)]?.classList.add('is-lit');
      } }, el('i'), el('span', { textContent: one.does }), el('small', { textContent: one.how }));
      const mark = () => { row.classList.add('is-done'); row.lastChild.textContent = 'Done'; };
      if (done.has(name)) mark();
      return { one, name, row, mark };
    });
    // Only what runs counts, so this is asked when the picture has it.
    function look() {
      for (const { one, name, row, mark } of tries) {
        if (done.has(name) || !isDone(one, files, first)) continue;
        done.add(name);
        keepDone();
        mark();
        row.classList.add('is-new');
      }
    }
    const rows = new Map();
    function showDials() {
      if (shows?.points || !it.has_picture) return;
      for (const one of numbersOf(files[first])) {
        if (!one.dial) continue;
        const own = dialAt(one.dial);
        if (!rows.has(one.dial)) { rows.set(one.dial, dialRow(one.dial, own.value, own.least, own.most, (to) => turnDial(one.dial, to))); dials.append(rows.get(one.dial).row); } else rows.get(one.dial).set(own.value);
      }
    }
    write();
    showTabs();
    const whole = el('section', { className: 'learn-program' }, it.live ? room : null,
      el('header', {}, tabs, said, again, shell.openIn ? el('button', { className: 'learn-plain', 'aria-label': 'Open file', title: 'Open file', onclick: () => toCode(it.path, 1) }, sign('code')) : null, copier(() => files[shown])), code, more, wrongs, it.live ? dials : out,
      tries.length ? el('div', { className: 'learn-tries', role: 'status' }, ...tries.map(({ row }) => row)) : null);
    room.append(stars);
    it.has_picture = Boolean(it.live);
    showDials();
    whole.begin = go;
    return whole;
  }

  function dialRow(name, value, least, most, turned) {
    const says = el('output', { textContent: value }), step = most - least > 20 ? 0.5 : (most - least) / 200;
    const input = el('input', { type: 'range' });
    Object.assign(input, { min: least, max: most, step, value });
    input.addEventListener('input', () => { says.textContent = Number(Number(input.value).toFixed(2)); turned(Number(input.value)); });
    return { row: el('label', {}, el('span', { textContent: name }), input, says), set: (to) => { if (document.activeElement !== input) input.value = to; says.textContent = to; } };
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
    // The compiler in the page has only Orion's own orbs. `orbit test` asks these.
    if (own.some((one) => one.orb === orb)) return { row: el('div', { className: 'learn-claim' }, el('pre', {}, painted(text))), ask: () => {} };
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
        const orb = /^(?:orbs|kits|packs)\/([^/]+)\/lib\.or$/.exec(path)?.[1], where = orb || path.split('/').slice(-2).join('/').replace(/\/src\/main\.or$/, '');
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
    // Until who uses it is here it is told without.
    let known = { ...fact, uses: [], used_by: [] };
    const web = el('div');
    (fact.uses ? Promise.resolve({ [`${fact.orb}.${fact.name}`]: [fact.uses, fact.used_by] }) : webs()).then((all) => { const [uses, used_by] = all[`${fact.orb}.${fact.name}`] || [[], []]; known = { ...fact, uses, used_by }; web.append(map(known) || ''); }).catch(() => {});
    const out = el('div', { className: 'learn-card' }, head, told(fact.note) ? said : null, ...claims.map((it) => it.row), web, el('div', { className: 'learn-row' },
      copier(() => asWords(known)),
      shell.openIn ? el('button', { textContent: `Open ${fact.path}:${fact.line}`, onclick: () => toCode(fact.path, fact.line) }) : el('span', { className: 'learn-said learn-mono', textContent: `${fact.path}:${fact.line}` })));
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
  const idOf = (name) => `learn-${name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
  const to_part = (name) => main.querySelector(`#${CSS.escape(idOf(name))}`)?.scrollIntoView({ block: 'start', behavior: slowly() });
  const slowly = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
  function showPage() {
    pictures.end();
    items.clear();
    const link = linkIn(page.orb), text = page.guide.replace(/^# .*\n+/, ''), lead = text.split(/\n\s*\n/)[0], first = el('p', { className: 'learn-lead' });
    first.append(inline(lead.replaceAll('\n', ' '), link));
    const row = (fact) => {
      const it = el('div', { className: 'learn-item' }, el('button', { 'aria-expanded': 'false', onclick: () => toggle(fact.name, !it.dataset.open) }, el('span', { className: 'learn-mono', textContent: fact.name }), el('span', { textContent: sentence(fact.note).replaceAll('`', '') }), sign('chevron-right', 14)));
      items.set(fact.name, it);
      return it;
    };
    const listed = (name, all) => all.length ? [el('h2', { textContent: name }), el('div', { className: 'learn-list' }, ...all.map(row))] : [];
    const programs = page.examples.map((it) => ({ it, view: program(it) }));
    const part = partOf(page.orb), group = part.groups.find(([, , all]) => all.includes(page.orb));
    const names = part.groups.flatMap(([, , all]) => all), at = names.indexOf(page.orb);
    const md = el('button', { onclick: async () => { try { await navigator.clipboard.writeText(await got(`${page.orb}.md`, 'text')); md.lastChild.textContent = 'Copied'; } catch { globalThis.open(here(`${page.orb}.md`), '_blank'); } setTimeout(() => { md.lastChild.textContent = 'Copy as Markdown'; }, 1400); } }, sign('copy', 14), el('span', { textContent: 'Copy as Markdown' }));
    const article = el('article', { className: 'learn-page' },
      el('div', { className: 'learn-path' }, part.name, sign('chevron-right', 12), group[0]),
      el('div', { className: 'learn-title' }, el('h1', { textContent: nameOf(page.orb) }), md), first,
      ...programs.flatMap(({ it, view }) => { const about = el('p'); about.append(inline(it.about, link)); return [view, about]; }),
      guide(text.slice(lead.length), link),
      ...listed('Functions', page.facts.filter((fact) => fact.kind !== 'type')), ...listed('Types', page.facts.filter((fact) => fact.kind === 'type')),
      el('div', { className: 'learn-next' }, names[at - 1] ? el('button', { onclick: () => open(names[at - 1]) }, el('small', { textContent: 'Before' }), nameOf(names[at - 1])) : el('span'), names[at + 1] ? el('button', { onclick: () => open(names[at + 1]) }, el('small', { textContent: 'Next' }), nameOf(names[at + 1])) : el('span')));
    const heads = [...article.querySelectorAll('h2')];
    for (const head of heads) head.id = idOf(head.textContent);
    const toc = el('aside', { className: 'learn-toc', 'aria-label': 'On this page' }, el('b', { textContent: 'On this page' }), ...heads.map((head) => el('button', { textContent: head.textContent, onclick: () => to_part(head.textContent) })));
    const top = el('div', { className: 'learn-top' }, el('button', { className: 'learn-plain', 'aria-label': 'Show the menu', title: 'Show the menu', onclick: () => { whole.classList.remove('is-alone'); whole.classList.toggle('is-open'); } }, sign('panel-left', 18)), el('b', { textContent: nameOf(page.orb) }), el('button', { className: 'learn-plain', 'aria-label': 'Search', title: 'Search', onclick: find }, sign('search', 18)));
    main.replaceChildren(top, el('div', { className: 'learn-middle' }, article, toc));
    const where = () => { const edge = main.getBoundingClientRect().top + 120, now = heads.findLast((head) => head.getBoundingClientRect().top < edge); heads.forEach((head, i) => toc.children[i + 1].setAttribute('aria-current', String(head === now))); };
    unfolded.clear();
    unfolded.add(group[0]);
    main.onscroll = where;
    main.scrollTop = 0;
    showSide();
    programs[0]?.view.begin();
  }
  whole.addEventListener('click', (e) => { if (e.target === whole) whole.classList.remove('is-open'); });

  // An address holds only letters, digits and hyphens on some hosts: `craft-craft-turn` is `craft.craft_turn`.
  const plain = (name) => name.replace(/[._]/g, '-');
  const known = (what) => [...pages.map((one) => one.orb), ...facts.keys()].find((name) => name === what || plain(name) === what) || what;
  // `craft`, or `craft.craft_turn`.
  function open(what) {
    const [orb, name] = known(String(what || page.orb)).split('.'), next = pages.find((one) => one.orb === orb);
    if (!next) return false;
    whole.classList.remove('is-open');
    if (next !== page || !main.firstChild) { page = next; showPage(); }
    if (name) toggle(name, true)?.scrollIntoView({ block: 'start', behavior: slowly() });
    else main.scrollTop = 0;
    shell.went?.(plain(name ? `${orb}.${name}` : orb));
    return true;
  }
  showPage();
  // A tab that is not seen draws nothing.
  shell.shown?.((is) => { if (!is) pictures.end(); });

  return {
    open,
    focus: find,
    commands: () => pages.map((one) => ({ id: `learn.${one.orb}`, name: `Learn: ${nameOf(one.orb)}`, run: () => open(one.orb) })),
  };
}
