// node speed.js <folder with name.wasm> [--write] [name...]: what each picture of some example
// games asks of the graphics card, on a telephone, held against the numbers in tools/speed.txt.
// tools/speed_test.sh builds the games and runs it.
//
// node speed.js game.wasm [--pictures 60] [--hz 60] [press 540,300] [set_fault 1]: the same for
// any page, with the shaders that ask for the most. What stands last is done before counting, and a
// whole number for the program is written `64n`.
//
// node speed.js game.wasm --held [--laps 24] set_way,1 set_way,2: does the one and the other over and over, and fails when it
// goes on taking memory. tools/memory_test.sh does that.
//
// node speed.js game.wasm --play [--pictures 6000] [--seed 1] [--rest 1800] [--computer]: plays it as one who presses this and that, or
// with --edits as one who builds in its editor, and fails when it stops, or takes more and more memory once it is left alone. tools/play_test.sh does that.
//
// The page's own code runs here (runtime/orion_screen.js), on a card that does nothing. So the
// counts are the same on every computer, and they are what decides, also for the program's own work: its instructions are
// counted (tools/wasm_work.js), and not its time, which is another on each computer and each run.
// A page built with `orbit web --times` also tells what the program's time went to.
// What the card counts itself, as how much of a list is seen, is not known here.
const fs = require('fs'), path = require('path'), vm = require('vm');
const { countWork } = require('./wasm_work.js');

const ROOT = path.join(__dirname, '..'), SAVED = path.join(__dirname, 'speed.txt');
// A telephone held upright: 1080 x 1988 with 2.8 pixels to each of the page's.
let SCALE = 2.8, WIDE = 1080 / SCALE, HIGH = 1988 / SCALE;
// The other one that a game is played on. `render` gives it more to draw.
const onComputer = () => { SCALE = 1; WIDE = 1600; HIGH = 900; };
// Shadows, blocks of light and how fine it is drawn settle over some seconds, and then the light rests.
const WARM = 720, PICTURES = 60;
// A card that keeps up, and one that is late: it is not to be given more to do for that.
const RATES = [60, 26];

// What the page of each does on a telephone before one plays.
const GAMES = {
  apples: [],
  apples_middle: [['set_effort', 1n]],
  apples_full: [['set_effort', 2n]],
  // Opened with F1, which `measure` presses: every part of the editor's own look is laid out anew for each picture.
  showcase: [],
  showcase_editor: [['key', 'F1']],
  bramblewick: [],
  greenhouse: [],
  // What `orbit new` begins from.
  template2d: [],
  template3d: [],
  // Ten thousand things in a scene, half of them moving, the same in a list by hand, and a walk through a scene in pieces.
  things: [['set_way', 0n]],
  things_hand: [['set_way', 1n]],
  things_walk: [['set_way', 2n]],
  // One thing at a time, as many as a good telephone should manage: number of the thing, how many.
  stress_stones: [['hold', 1n, 16000n]],
  stress_blocks: [['hold', 2n, 4000n]],
  stress_grass: [['hold', 3n, 40000n]],
  stress_trees: [['hold', 4n, 1000n]],
  stress_people: [['hold', 5n, 1000n]],
  stress_falling: [['hold', 6n, 400n]],
  stress_water: [['hold', 7n, 16384n]],
  stress_lamps: [['hold', 8n, 64n]],
};

// A small game that asks for little is to go on doing so, and there little more is much.
const PLAIN = { draws: 2, triangles: 3000, runs: 0, turns: 0, passes: 1, bytes: 2000 };

const COUNTS = {
  draws: 'drawings', triangles: 'triangles that nothing culls', runs: 'computations', turns: 'turns of computing',
  passes: 'pictures drawn on', bytes: 'bytes sent to the card',
};
// What `engine` draws is as few drawings as a list written by hand, but for three: its material mirrors, and that asks for how
// deep it all is and for the picture before, made smaller.
const ALIKE = { things: 'things_hand' };
// What one is to add to the other, which would drown in the work of the game itself.
const ADDS = { showcase_editor: 'showcase' };
// Less than this more of something is never what makes a game lag.
const SMALL = { draws: 8, triangles: 20000, runs: 8, turns: 20000, passes: 5, bytes: 20000 };

const nothing = () => {};
// A thing that takes any call and answers with another of its kind.
const dull = (own = {}) => new Proxy(own, { get: (it, name) => (name in it ? it[name] : name === 'then' ? undefined : () => dull()) });

// The most turns of computing that lay in one sending. A telephone may stand still in too many,
// and then the card is lost.
const sent = { turns: 0, most: 0 }, TOO_MUCH = 5 << 20;
const counting = () => dull({ dispatchWorkgroups: (across, down = 1) => { sent.turns += across * down * 64; } });

// What the program has on the card, by what it asks of the card and not by what the page has written down.
const onCard = new Map(), PIXEL = { rgba16float: 8, rgba8unorm: 4, 'rgba8unorm-srgb': 4, depth32float: 4 };
// A browser takes a part of a list only where it begins a whole number of 256 bytes in, and else the whole picture is black on NVIDIA.
const mayBegin = ({ entries }) => {
  for (const { binding, resource } of entries) if (resource?.offset % 256) throw new Error(`a shader is given a part of a list that begins at byte ${resource.offset}, as its binding ${binding}`);
  return dull();
};
const bytesOf = ({ size, format }) => (size.length ? size.reduce((all, side) => all * side, PIXEL[format] || 1) : size);

function fakeDevice() {
  const made = (kind) => (plan) => {
    const bytes = bytesOf(plan), it = dull({ destroy: () => onCard.delete(it), size: plan.size, bytes });
    onCard.set(it, `${kind} of ${short(bytes)}`);
    return it;
  };
  return dull({
    limits: { maxTextureDimension2D: 8192 }, features: new Set(), lost: new Promise(nothing),
    createCommandEncoder: () => dull({ beginComputePass: counting }),
    createBuffer: made('buffer'), createTexture: made('texture'), createBindGroup: mayBegin,
    createRenderPipelineAsync: async () => dull(), createComputePipelineAsync: async () => dull(),
    queue: { writeBuffer: nothing, writeTexture: nothing, submit: () => { sent.most = Math.max(sent.most, sent.turns); sent.turns = 0; }, onSubmittedWorkDone: async () => {} },
  });
}

// A worker of a page: the same program again, in a room of its own. What is sent either way comes between two pictures, so that
// it is the same every time, and what it does is not the game's work.
function workersOf(page) {
  const sent = [];
  page.helpers = [];
  page.helped = async () => {
    while (sent.length) {
      const { to, data } = sent.shift();
      if (to.closed) continue;
      to.hears({ data });
      // It begins with a promise, and answers after it.
      if (to.inside) for (let i = 0; i < 1000 && !(to.done > to.before); i++) await new Promise(setImmediate);
    }
  };
  return class Worker {
    constructor(code) { this.code = code; this.closed = false; this.waits = []; page.helpers.push(this); }
    postMessage(data) { sent.push({ to: this.room ||= this.open(), data }); }
    terminate() { this.closed = this.room.closed = true; }
    open() {
      const mine = this, room = { inside: true, done: 0, before: 0 };
      const inside = {
        console, WebAssembly: { ...Object.fromEntries(['Module', 'Memory', 'Table', 'Global'].map((name) => [name, WebAssembly[name]])), instantiate: async (...given) => { const it = await WebAssembly.instantiate(...given); mine.exports = it.exports; return it; } },
        TextDecoder, TextEncoder, AbortController, URL, setTimeout, clearTimeout, performance: { now: () => page.now }, crypto: { getRandomValues: (bytes) => bytes.fill(7) },
        navigator: { language: 'en', userAgent: '' }, postMessage: (data) => { room.done++; sent.push({ to: { hears: (e) => mine.onmessage(e) }, data }); },
      };
      inside.globalThis = inside;
      vm.createContext(inside);
      vm.runInContext(this.code, inside, { filename: 'worker.js' });
      room.hears = (e) => { room.before = 'turn' in e.data ? room.done : -1; inside.onmessage(e); };
      return room;
    }
  };
}

// A page with one canvas, whose clock goes only when it is told to.
async function openPage(file, first, counts) {
  const hears = {}, next = [];
  const page = { now: 0, said: '' };
  const element = () => ({ style: {}, dataset: {}, addEventListener: nothing, append: nothing, remove: nothing, setAttribute: nothing, focus: nothing, blur: nothing, select: nothing, setSelectionRange: nothing, value: '' });
  const canvas = {
    ...element(), clientWidth: WIDE, clientHeight: HIGH, width: 0, height: 0, tabIndex: 0, dataset: { meter: '' }, setPointerCapture: nothing,
    addEventListener: (name, then) => { (hears[name] ||= []).push(then); },
    // What the page tells of a program that has stopped, and where in it that was.
    dispatchEvent: (e) => { if (e.type === 'orionstopped') page.stopped = e.detail.report; },
    getContext: () => dull({ getCurrentTexture: () => ({ width: canvas.width, height: canvas.height }) }),
  };
  const flags = new Proxy({}, { get: () => 0 });
  // As a browser where a program cannot stand and wait, whichever node this is: there is nothing to wait for here, and a program that was
  // left in the middle of a turn would go on by a clock that is not the page's. tests/screen/front.js has the other kind.
  const machine = Object.fromEntries(Object.getOwnPropertyNames(WebAssembly).filter((name) => name !== 'Suspending' && name !== 'promising').map((name) => [name, WebAssembly[name]]));
  class Clock extends Date { constructor(...given) { super(...(given.length ? given : [page.now])); } static now() { return Math.floor(page.now); } }
  const inside = {
    console, WebAssembly: machine, CustomEvent, TextDecoder, TextEncoder, AbortController, URL, setTimeout, clearTimeout, Date: Clock,
    performance: { now: () => page.now }, devicePixelRatio: SCALE, addEventListener: nothing, removeEventListener: nothing,
    // Everything is drawn by lot the same way each time.
    crypto: { getRandomValues: (bytes) => bytes.fill(7) },
    fetch: async (name) => { const at = path.join(path.dirname(file), name); return { ok: fs.existsSync(at), arrayBuffer: async () => new Uint8Array(fs.readFileSync(at)).buffer }; },
    navigator: { language: 'en', userAgent: '', gpu: { requestAdapter: async () => dull({ limits: {}, features: new Set(), info: {}, requestDevice: async () => fakeDevice() }) } },
    document: { ...element(), body: element(), documentElement: { lang: 'en' }, createElement: element, execCommand: () => true, hasFocus: () => true, activeElement: canvas },
    requestAnimationFrame: (then) => next.push(then),
    GPUBufferUsage: flags, GPUTextureUsage: flags, GPUShaderStage: flags, GPUMapMode: flags,
  };
  inside.Worker = workersOf(page);
  inside.File = File;
  inside.Blob = class extends Blob { constructor(parts, kind) { super(parts, kind); this.parts = parts; } };
  inside.URL = Object.assign(class extends URL {}, { createObjectURL: (blob) => blob.parts.join(''), revokeObjectURL: nothing });
  inside.globalThis = inside;
  vm.createContext(inside);
  const code = ['orion_host.js', 'orion_screen.js'].map((name) => fs.readFileSync(path.join(ROOT, 'runtime', name), 'utf8')).join('\n');
  inside.exact = () => performance.now();
  vm.runInContext(`${code}
    const hostOf = orionHost;
    orionHost = (...given) => { const host = hostOf(...given); host.env.host_exact_ms = exact; return host; };
    orionHost.toString = () => String(hostOf);
    globalThis.orionScreen = orionScreen; globalThis.orionMeter = orionMeter;`, inside, { filename: 'orion_screen.js' });
  const wrong = [];
  const opened = inside.orionScreen(canvas, counts ? countWork(fs.readFileSync(file)) : fs.readFileSync(file), (text, isError) => { page.said += text; if (isError) wrong.push(text); }, undefined, first);
  // What the page waits for is there at once, so a few rounds are enough for it to ask for the next.
  const asks = async () => { for (let i = 0; i < 50 && !next.length; i++) await new Promise(setImmediate); };
  page.turn = async (ms) => {
    page.now += ms;
    const turn = next.shift();
    if (!turn) throw new Error(`the game has stopped: ${wrong.join('') || page.said || 'it opened no window'}`);
    const from = process.hrtime.bigint();
    turn();
    const took = Number(process.hrtime.bigint() - from) / 1e6;
    await page.helped();
    await asks();
    return took;
  };
  page.touch = async (what, x, y) => {
    const e = { offsetX: x / SCALE, offsetY: y / SCALE, clientX: x / SCALE, clientY: y / SCALE, pointerId: 1, pointerType: 'touch', isPrimary: true, button: 0, preventDefault: nothing };
    for (const then of hears[what] || []) then(e);
    await page.turn(1000 / 60);
  };
  page.does = (what, given) => { for (const then of hears[what] || []) then({ preventDefault: nothing, ...given }); };
  // Whether it is over, and what it said: nothing from one that was closed.
  page.isOver = () => !next.length;
  page.wrong = () => (page.stopped ? `${page.stopped.why}${page.stopped.where ? ` at ${page.stopped.where}` : ''}` : wrong.join(''));
  page.size = (wide, high) => { canvas.clientWidth = WIDE * wide; canvas.clientHeight = HIGH * high; };
  while (!next.length) await Promise.race([opened.then(() => { if (!next.length) throw new Error(`it opened no window: ${wrong.join('') || page.said}`); }), new Promise(setImmediate)]);
  await page.turn(1000 / 60);
  const { exports } = await opened;
  page.exports = exports;
  page.resize = (part) => { canvas.clientWidth = WIDE * part; };
  // A text that the program answers with, or nothing from one that has no such function.
  page.text = (name) => {
    if (!exports[name]) return '';
    const all = new Uint8Array(exports.memory.buffer), from = exports[name]();
    return new TextDecoder().decode(all.slice(from, all.indexOf(0, from)));
  };
  // Instructions the program has carried out so far.
  page.work = () => Number(exports.orion_work?.value || 0n);
  page.aside = () => page.helpers.reduce((sum, one) => sum + Number(one.exports?.orion_work?.value || 0n), 0);
  page.memory = () => inside.orionMeter.card.memory().most / 1e6;
  // What is taken and not given back, now: by the program, on the card, and rows in the page's list of it.
  page.held = () => ({ program: Number(exports.orion_heap_held()), card: [...onCard.keys()].reduce((sum, it) => sum + it.bytes, 0), things: onCard.size, rows: inside.orionMeter.card.memory().rows });
  page.tally = () => inside.orionMeter.card?.tally;
  return page;
}

// Goes on until the game has been seen for so many pictures: one that makes itself ready behind its loading screen (orbs/loading) hears
// nothing yet, and what it does there is not what a picture costs. Its mark is drawn for as long as it is there.
const LOADS = 'mark pixel';
async function inSight(page, pictures, hz = 60) {
  await page.turn(1000 / hz);
  const tally = page.tally();
  if (!tally) throw new Error('the program draws nothing');
  tally.whole = true;
  for (let i = 1, gone = 0, marks = 0; i < 1500 && gone < pictures; i++) {
    await page.turn(1000 / hz);
    const now = tally.parts.get(LOADS)?.draws || 0;
    gone = now > marks ? 0 : gone + 1;
    marks = now;
  }
  return tally;
}

// What the page sets, before the first picture, and then the presses.
async function startGame(file, does, counts) {
  const page = await openPage(file, (exports) => {
    for (const [name, ...given] of does) {
      if (name === 'press' || name === 'key') continue;
      if (!exports[name]) throw new Error(`the program has no public \`${name}\``);
      exports[name](...given);
    }
  }, counts);
  for (const [name, ...given] of does) {
    if (name === 'key') {
      // Not before the game has begun: its first pictures are its own.
      await inSight(page, 30);
      for (const what of ['keydown', 'keyup']) { page.does(what, { code: given[0], key: given[0] }); await page.turn(1000 / 60); }
    }
    if (name !== 'press') continue;
    await page.touch('pointerdown', ...given);
    await page.touch('pointerup', ...given);
  }
  return page;
}

async function measure(file, does, hz, pictures = PICTURES, counts = false) {
  sent.most = 0;
  const page = await startGame(file, does, counts);
  const tally = await inSight(page, WARM, hz);
  tally.parts.clear();
  tally.sizes.clear();
  page.text('orion_times_text');   // what came before is not to be in it
  const sums = {}, took = [], before = page.work(), aside = page.aside();
  for (let i = 0; i < pictures; i++) {
    took.push(await page.turn(1000 / hz));
    for (const key in COUNTS) sums[key] = (sums[key] || 0) + tally.last[key];
  }
  const each = (it) => Object.fromEntries(Object.entries(it).map(([key, sum]) => [key, sum / pictures]));
  const rows = (map) => [...map].map(([name, it]) => [name, each(it)]);
  took.sort((a, b) => a - b);
  return { counts: each(sums), parts: rows(tally.parts), sizes: rows(tally.sizes), work: (page.work() - before) / pictures, aside: (page.aside() - aside) / pictures, ms: took[took.length >> 2], worst: took.at(-1), memory: page.memory(), heaviest: sent.most, times: page.text('orion_times_text') };
}

const short = (n) => (n >= 1e6 ? `${(n / 1e6).toFixed(2)} million` : n >= 1e4 ? `${Math.round(n / 1e3)} thousand` : String(Math.round(n * 10) / 10));

function dearest(found, key, many = 3) {
  return found.parts.filter(([, it]) => it[key] > 0).sort((a, b) => b[1][key] - a[1][key]).slice(0, many).map(([name, it]) => `${name} ${short(it[key])}`).join(', ');
}

// `game rate what number`, a line for each, so that a change in one is a change of one line.
function readSaved() {
  const saved = {};
  if (fs.existsSync(SAVED)) for (const line of fs.readFileSync(SAVED, 'utf8').split('\n')) {
    const [game, hz, what, number] = line.trim().split(/\s+/);
    if (number && game !== '#') (saved[`${game} ${hz}`] ||= {})[what] = Number(number);
  }
  return saved;
}

// A tenth more, and enough to matter.
const isWorse = (now, was, small, part = 0.1) => now > was * (1 + part) && now - was > small;
// What the program does itself is counted in instructions, of a quick build, and comes and goes more than what it draws.
const WORK = { part: 0.2, small: 3e5 };

function judge(name, hz, found, was) {
  const least = name === 'apples' ? PLAIN : SMALL;
  const where = `${name}, ${hz} pictures a second`, out = [];
  const hold = (what, now, before, small, more, part) => {
    if (before === undefined) out.push(`FAIL ${where}: ${what} are not in tools/speed.txt`);
    else if (isWorse(now, before, small, part)) out.push(`FAIL ${where}: ${short(now)} ${what} a picture, and it was ${short(before)}${more ? `\n       the most: ${more}` : ''}`);
    else if (isWorse(before, now, small, part)) out.push(`better ${where}: ${short(now)} ${what} a picture, and it was ${short(before)}`);
  };
  for (const key in COUNTS) hold(COUNTS[key], found.counts[key], was[key], least[key], dearest(found, key));
  if (hz === RATES[0]) hold('MB on the card at most', found.memory, was.memory, 20);
  if (found.heaviest > TOO_MUCH) out.push(`FAIL ${where}: ${short(found.heaviest)} turns of computing are sent at once, and a telephone may lose its card`);
  // The dearest on a telephone has been many small pictures, which the sum does not show.
  if (was.draws !== undefined) for (const [size, it] of found.sizes) hold(`drawings on ${size}`, it.draws, was[`on_${size}`] || 0, least.draws);
  if (found.adds !== undefined) hold('instructions more than without it', found.adds, was.adds, WORK.small, '', WORK.part);
  hold('instructions of the program', found.work, was.work, WORK.small, `node tools/speed.js on a page built with --times tells which functions`, WORK.part);
  return out;
}

// What has to be told is told, and nothing else is.
function provenSelf() {
  const parts = [['rocks', { draws: 9, triangles: 5e5 }], ['sea', { draws: 1, triangles: 10 }]], was = { draws: 10, triangles: 1e5, runs: 0, turns: 0, passes: 1, bytes: 0, memory: 100, work: 1e6 };
  const found = (triangles, small = 0) => ({ counts: { ...was, triangles }, memory: 100, heaviest: 0, sizes: [['64x64', { draws: small }]], parts, work: 1.1e6 });
  const said = (it) => judge('test', 60, it, was).join('\n');
  const holds = said(found(1e5)) === '' && said(found(1.05e5)) === '' && /^FAIL .*500 thousand triangles[^]*rocks 500 thousand, sea/.test(said(found(5e5))) &&
    /^FAIL .*pictures drawn on/.test(judge('apples', 60, { ...found(1e5), counts: { ...was, passes: 3 } }, was).join('')) && /^better/.test(said(found(1e4))) && /^FAIL .*MB on the card/.test(said({ ...found(1e5), memory: 300 })) && /^FAIL .*sent at once/.test(said({ ...found(1e5), heaviest: 3e8 })) && /^FAIL .*drawings on 64x64/.test(said(found(1e5, 30))) && /^FAIL .*4.00 million instructions/.test(said({ ...found(1e5), work: 4e6 }));
  if (!holds) throw new Error('speed.js does not tell a game that got worse from one that did not');
  if (!fs.readFileSync(path.join(__dirname, '../orbs/loading/lib.or'), 'utf8').includes(`define ${LOADS.replace(' ', '_')}(`)) throw new Error(`orbs/loading draws no \`${LOADS}\`, so nothing here waits for a game to be there: name in LOADS what it draws`);
}

async function games(folder, given, writes) {
  provenSelf();
  // `apples_full` is the game `apples` as it is asked for more.
  const names = given.flatMap((game) => Object.keys(GAMES).filter((name) => name === game || name.startsWith(`${game}_`)));
  const saved = readSaved();
  let wrong = 0, better = 0;
  const drawn = {}, worked = {};
  for (const name of names) {
    const game = name.split('_')[0];
    // How a late card is spared is seen in two of them; the others are drawn as fine however late it is, or cost the same to look at.
    for (const hz of game === 'apples' || name === 'showcase' ? RATES : [60]) {
      const found = await measure(path.join(folder, game, `${game}.wasm`), GAMES[name], hz, PICTURES, true);
      const { counts } = found;
      if (hz === RATES[0]) worked[name] = found.work;
      if (ADDS[name]) found.adds = found.work - worked[ADDS[name]];
      drawn[name] = counts.draws;
      console.log(`  ${name.padEnd(14)} ${hz}/s  ${Object.keys(COUNTS).map((key) => `${key} ${short(counts[key])}`).join('  ')}  memory ${short(found.memory)} MB  instructions ${short(found.work)}${found.aside ? ` and ${short(found.aside)} on other cores` : ''}${found.adds ? `, ${short(found.adds)} more than without it` : ''}`);
      if (writes) {
        const now = saved[`${name} ${hz}`] = {};
        for (const key in COUNTS) now[key] = Math.round(counts[key] * 10) / 10;
        for (const [size, it] of found.sizes.sort()) if (it.draws >= (name === 'apples' ? PLAIN : SMALL).draws) now[`on_${size}`] = Math.round(it.draws * 10) / 10;
        if (hz === RATES[0]) now.memory = Math.round(found.memory);
        now.work = Math.round(found.work / 1e3) * 1e3;
        if (found.adds) now.adds = Math.round(found.adds / 1e3) * 1e3;
        continue;
      }
      for (const line of judge(name, hz, found, saved[`${name} ${hz}`] || {})) {
        console.log(`  ${line}`);
        if (line.startsWith('FAIL')) wrong++;
        if (line.startsWith('better')) better++;
      }
    }
  }
  for (const [name, hand] of Object.entries(ALIKE)) if (drawn[name] > drawn[hand] + 3) {
    console.log(`  FAIL ${name}: ${short(drawn[name])} drawings a picture, and the same by hand is ${short(drawn[hand])}`);
    wrong++;
  }
  const how = 'bash tools/speed_test.sh --write';
  if (writes) {
    const lines = Object.entries(saved).sort().flatMap(([game, all]) => Object.entries(all).map(([what, number]) => `${game} ${what} ${number}`));
    fs.writeFileSync(SAVED, `# What a picture of some games asks of the card, written by \`${how}\`: game, pictures a second, what, how many.\n${lines.join('\n')}\n`);
  }
  if (better) console.log(`  something got better: ${how} keeps it so`);
  if (wrong) console.log(`  A picture has more to do than before, and pages lag on a telephone for that. Mend it, or if it is worth it: ${how}`);
  process.exitCode = wrong ? 1 : 0;
}

// What a game has after half an hour is to be what it had after a minute. It goes to and fro as `does` says, one after the
// other, in a window that changes its size, and the most it holds is not to grow. What was made anew may be taken out of a
// store that fills up, so it is the most in one half that is held against the most in the next.
async function heldFor(file, does, laps) {
  const page = await startGame(file, does.slice(0, 1)), most = [{}, {}], kinds = [new Map(), new Map()];
  const warm = Math.ceil(laps / 3), units = { program: 200e3, card: 6e6, things: 10, rows: 20 };
  for (let lap = 0; lap < laps; lap++) {
    const [name, ...given] = does[lap % does.length];
    page.exports[name](...given);
    page.resize(lap % 2 ? 0.8 : 1);
    const half = lap < warm + (laps - warm) / 2 ? 0 : 1;
    for (let i = 0; i < 60; i++) {
      await page.turn(1000 / 26);
      if (lap < warm || i % 5) continue;
      const now = page.held();
      for (const key in units) most[half][key] = Math.max(most[half][key] || 0, now[key]);
    }
    kinds[half].clear();
    for (const what of onCard.values()) kinds[half].set(what, (kinds[half].get(what) || 0) + 1);
  }
  const words = { program: 'bytes in the program', card: 'bytes on the card', things: 'lists and pictures on the card', rows: "rows in the page's list of them" }, out = [];
  for (const key in units) if (most[1][key] - most[0][key] > units[key]) out.push(`${short(most[1][key])} ${words[key]}, and it was ${short(most[0][key])}`);
  if (out.length) for (const [what, n] of kinds[1]) if (n > (kinds[0].get(what) || 0) + 1) out.push(`${n} times a ${what} bytes, and it was ${kinds[0].get(what) || 0}`);
  // One built with --live tells of it itself (runtime/record.c), after four minutes.
  const told = page.said.split('\n').filter((line) => line.includes('more and more'));
  return { most: most[1], out, told };
}

async function held(file, given) {
  const laps = given[0] === '--laps' ? Number(given.splice(0, 2)[1]) : 24;
  const { most, out, told } = await heldFor(file, given.map((word) => { const [name, ...with_] = word.split(','); return [name, ...with_.map(BigInt)]; }), laps);
  console.log(`  ${given.join(' ').padEnd(24)} program ${short(most.program / 1e6)} MB  card ${short(most.card / 1e6)} MB  things ${most.things}`);
  for (const line of told) console.log(`  it says ${line.trim()}`);
  for (const line of out) console.log(`  FAIL ${given.join(' ')} goes on taking memory: ${line}`);
  process.exitCode = out.length ? 1 : 0;
}

// Somebody who does this and that without a thought: the same for the same seed. What a hand can do is some pictures long.
// One who builds in the editor with a mouse and without a thought: presses, pulls, turns the view, rings, keys with Ctrl. The hand often
// lets go in the picture it moved in, as it does where a picture takes long.
function edited(page, state) {
  const lot = () => { state ^= state << 13; state ^= state >>> 17; state ^= state << 5; state >>>= 0; return state / 2 ** 32; };
  const among = (all) => all[Math.floor(lot() * all.length)], said = [], held = { ctrlKey: false, metaKey: false, altKey: false, shiftKey: false };
  const says = (text) => { said.push(text); if (said.length > 14) said.shift(); };
  // Half of all is done in the middle, where the things and the rings are.
  const spot = () => (lot() < 0.5 ? { x: WIDE * (0.35 + lot() * 0.3), y: HIGH * (0.35 + lot() * 0.3) } : { x: lot() * WIDE, y: lot() * HIGH });
  const pointer = (what, at, button) => page.does(what, { offsetX: at.x, offsetY: at.y, clientX: at.x, clientY: at.y, pointerId: 1, pointerType: 'mouse', isPrimary: true, button, movementX: 0, movementY: 0 });
  const key = (what, code) => page.does(what, { code, key: code.startsWith('Key') ? code.slice(3).toLowerCase() : code.startsWith('Digit') ? code.slice(5) : code === 'Space' ? ' ' : code, ...held });
  const place = ({ x, y }) => `${Math.round(x)},${Math.round(y)}`;
  const begun = [];
  let at = spot(), picture = 0;
  const pull = () => {
    const button = lot() < 0.8 ? 0 : 2, from = spot(), to = spot(), long = Math.floor(lot() * 20), quick = lot() < 0.4;
    says(`${button ? 'right ' : ''}${place(from)} to ${place(to)} in ${long}`);
    return (i) => {
      if (i === 0) { pointer('pointermove', from, button); pointer('pointerdown', from, button); return true; }
      const part = Math.min(1, i / Math.max(1, long));
      at = { x: from.x + (to.x - from.x) * part, y: from.y + (to.y - from.y) * part };
      if (i <= long || quick) pointer('pointermove', at, button);
      if (i < long || (i === long && !quick)) return true;
      pointer('pointerup', at, button);
      return false;
    };
  };
  const press = () => {
    const button = lot() < 0.75 ? 0 : 2, there = lot() < 0.3 ? at : spot();
    says(`${button ? 'right ' : ''}${place(there)}`);
    return (i) => { if (i === 0) { pointer('pointermove', there, button); pointer('pointerdown', there, button); return true; } pointer('pointerup', there, button); return false; };
  };
  const type = () => {
    const code = among(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Space', 'Space', 'Space', 'Escape', 'Tab', 'F1', 'F2', 'KeyE', 'KeyQ', 'KeyF', 'Digit1', 'Digit5', 'Minus', 'Enter', 'Delete', 'End', 'KeyC']), long = 1 + Math.floor(lot() * 25);
    says(`${code} for ${long}`);
    return (i) => { if (i === 0) key('keydown', code); if (i === long) key('keyup', code); return i < long; };
  };
  const command = () => {
    const code = among(['KeyZ', 'KeyZ', 'KeyZ', 'KeyY', 'KeyD', 'KeyA', 'KeyC', 'KeyV', 'KeyX', 'KeyG']);
    says(`Ctrl ${code}`);
    return (i) => {
      if (i === 0) { held.ctrlKey = true; key('keydown', 'ControlLeft'); key('keydown', code); return true; }
      key('keyup', code); held.ctrlKey = false; key('keyup', 'ControlLeft');
      return false;
    };
  };
  const other = () => {
    if (lot() < 0.8) { const deltaY = lot() < 0.5 ? 100 : -100; says(`wheel ${deltaY}`); return () => { page.does('wheel', { deltaX: 0, deltaY, deltaMode: 0, offsetX: at.x, offsetY: at.y, clientX: at.x, clientY: at.y }); return false; }; }
    const wide = 0.3 + lot(), high = 0.3 + lot();
    says(`window ${wide.toFixed(2)} x ${high.toFixed(2)}`);
    return () => { page.size(wide, high); return false; };
  };
  return {
    said,
    turn() {
      picture++;
      // The first picture a menu could be over, and then the editor.
      if (picture === 120) key('keydown', 'Enter');
      if (picture === 124) key('keyup', 'Enter');
      if (picture === 200) key('keydown', 'F1');
      if (picture === 204) key('keyup', 'F1');
      if (picture < 260) return 1000 / 60;
      // A key may be held while the hand does something else: one walks with the ring open.
      if (begun.length < 1 || (begun.length < 2 && lot() < 0.06)) {
        const what = lot(), is_free = !begun.some((b) => b.hand);
        const hand = is_free && what < 0.6;
        begun.push({ hand, i: 0, does: hand ? (what < 0.32 ? press() : pull()) : what < 0.8 ? type() : what < 0.93 ? command() : other() });
      }
      for (const b of [...begun]) if (!b.does(b.i++)) begun.splice(begun.indexOf(b), 1);
      return lot() < 0.05 ? 180 : 1000 / 60;
    },
  };
}

function hands(page, seed, edits) {
  let state = seed >>> 0 || 1;
  if (edits) return edited(page, state);
  const lot = () => { state ^= state << 13; state ^= state >>> 17; state ^= state << 5; state >>>= 0; return state / 2 ** 32; };
  const among = (all) => all[Math.floor(lot() * all.length)];
  const KEYS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Enter', 'Tab', 'Escape', 'F1', 'F2', 'KeyE', 'KeyZ', 'Digit1', 'Digit2', 'ShiftLeft', 'Delete'];
  const letter = (code) => (code.startsWith('Key') ? code.slice(3).toLowerCase() : code.startsWith('Digit') ? code.slice(5) : code === 'Space' ? ' ' : code);
  const spot = () => ({ x: lot() * WIDE, y: lot() * HIGH });
  const pointer = (what, at, id, type) => page.does(what, { offsetX: at.x, offsetY: at.y, clientX: at.x, clientY: at.y, pointerId: id, pointerType: type, isPrimary: id === 1, button: 0, movementX: 0, movementY: 0 });
  const said = [];
  let doing = null;
  const says = (text) => { said.push(text); if (said.length > 8) said.shift(); };
  const place = ({ x, y }) => `${Math.round(x)},${Math.round(y)}`;
  // Each answers with what it does in its picture number `i`, until that is false.
  const begin = () => {
    const what = lot(), long = 2 + Math.floor(lot() * 40), type = lot() < 0.7 ? 'touch' : 'mouse';
    if (what < 0.3) {
      const at = spot();
      says(`${type} ${place(at)}`);
      return (i) => (i === 0 ? (pointer('pointerdown', at, 1, type), true) : (pointer('pointerup', at, 1, type), false));
    }
    if (what < 0.6) {
      const fingers = type === 'touch' && lot() < 0.3 ? [1, 2] : [1], from = fingers.map(spot), to = fingers.map(spot);
      says(`${type} ${from.map((at, k) => `${place(at)} to ${place(to[k])}`).join(' and ')} in ${long}`);
      return (i) => {
        fingers.forEach((id, k) => {
          const part = Math.min(1, i / long), at = { x: from[k].x + (to[k].x - from[k].x) * part, y: from[k].y + (to[k].y - from[k].y) * part };
          pointer(i === 0 ? 'pointerdown' : i > long ? 'pointerup' : 'pointermove', at, id, type);
        });
        return i <= long;
      };
    }
    if (what < 0.85) {
      const code = among(KEYS), e = { code, key: letter(code), ctrlKey: false, metaKey: false, altKey: false };
      says(`${code} for ${long}`);
      return (i) => { if (i === 0) page.does('keydown', e); if (i === long) page.does('keyup', e); return i < long; };
    }
    if (what < 0.93) {
      const deltaY = lot() < 0.5 ? 100 : -100;
      says(`wheel ${deltaY}`);
      return () => { page.does('wheel', { deltaX: 0, deltaY, deltaMode: 0 }); return false; };
    }
    if (what < 0.95) {
      const wide = 0.3 + lot(), high = 0.3 + lot();
      says(`window ${wide.toFixed(2)} x ${high.toFixed(2)}`);
      return () => { page.size(wide, high); return false; };
    }
    says(`nothing for ${long}`);
    return (i) => i < long;
  };
  let i = 0;
  return {
    said,
    // One picture's worth, and how long the picture takes: mostly even, and now and then a stop.
    turn() {
      if (!doing) { doing = begin(); i = 0; }
      if (!doing(i++)) doing = null;
      const how = lot();
      return how < 0.9 ? 1000 / 60 : how < 0.99 ? 1000 / 25 : 400;
    },
  };
}

// The game is played without a thought and then left alone, and is not to stop, nor to take more and more memory while nobody
// does anything. One that is closed from its own menu is opened again.
async function played(file, given) {
  const option = (name, other) => { const at = given.indexOf(name); return at < 0 ? other : Number(given.splice(at, 2)[1]); };
  const edits = given.includes('--edits');
  if (edits || given.includes('--computer')) onComputer();
  const pictures = option('--pictures', 6000), seed = option('--seed', 1), rest = option('--rest', 1800), name = path.basename(file, '.wasm');
  let count = 0, opened = 0, page = null, hand = null, longest = 0, alone = 0, worst = 0;
  const stops = (why) => { throw new Error(`${name} stopped at picture ${alone} of the ${opened}. time it was opened, seed ${seed}: ${why}\n       before that: ${hand.said.join(', ')}`); };
  const step = async (ms) => {
    alone++;
    try { worst = Math.max(worst, await page.turn(ms)); } catch (e) { stops(page.wrong() || e.message); }
    if (page.wrong()) stops(page.wrong());
    longest = Math.max(longest, alone);
  };
  const open = async () => { page = await openPage(file); alone = 0; hand = hands(page, seed + opened++, edits); };
  await open();
  const floor = [];
  while (count++ < pictures) {
    await step(hand.turn());
    if (count % 100 === 0) floor.push(page.held());
    if (page.isOver()) await open();
  }
  const most = [{}, {}], units = { program: 200e3, card: 6e6, things: 10, rows: 20 }, out = [], end = page.held();
  // What was begun is let come to its end first.
  for (let i = 0; i < rest; i++) {
    await step(1000 / 30);
    if (page.isOver()) stops('it closed by itself');
    if (i % 100 === 0) floor.push(page.held());
    if (i < rest / 3 || i % 10) continue;
    const now = page.held(), half = i < rest * 2 / 3 ? 0 : 1;
    for (const key in units) most[half][key] = Math.max(most[half][key] || 0, now[key]);
  }
  for (const key in units) if (most[1][key] - most[0][key] > units[key]) out.push(`${key} ${short(most[1][key])}, and it was ${short(most[0][key])}`);
  if (process.env.FLOOR) console.log(floor.map((h) => `${(h.program / 1e6).toFixed(1)}/${(h.card / 1e6).toFixed(0)}/${h.things}`).join(' '));
  console.log(`  ${name.padEnd(14)} ${SCALE === 1 ? 'computer ' : 'telephone'} ${count - 1} pictures, ${longest} in a row, opened ${opened} times, program ${short(end.program / 1e6)} MB, card ${short(end.card / 1e6)} MB, slowest ${worst.toFixed(0)} ms`);
  for (const line of out) console.log(`  FAIL ${name}, seed ${seed}, goes on taking memory when nobody does anything: ${line}`);
  process.exitCode = out.length ? 1 : 0;
}

async function one(file, given) {
  const option = (name, other) => { const at = given.indexOf(name); return at < 0 ? other : Number(given.splice(at, 2)[1]); };
  const pictures = option('--pictures', PICTURES), hz = option('--hz', 60), does = [];
  for (let i = 0; i < given.length; i++) does.push(/^-?[\d.]/.test(given[i + 1] || '') ? [given[i], ...given[++i].split(',').map((n) => (n.endsWith('n') ? BigInt(n.slice(0, -1)) : Number(n)))] : [given[i]]);
  const found = await measure(file, does, hz, pictures), { work } = await measure(file, does, hz, pictures, true);
  console.log(`a picture on a telephone, ${hz} a second`);
  for (const key in COUNTS) console.log(`${short(found.counts[key]).padStart(14)}  ${COUNTS[key]}`);
  console.log(`${`${found.ms.toFixed(1)} ms`.padStart(14)}  the program, at most ${found.worst.toFixed(1)} ms\n${short(work).padStart(14)}  instructions of the program`);
  console.log(`${short(found.memory).padStart(14)}  MB on the card at most\n${short(found.heaviest).padStart(14)}  turns of computing sent at once, at most`);
  const table = (title, rows, keys) => {
    console.log(`\n${title}`);
    const by = (it) => it.triangles + it.turns + (it.draws + it.runs) * 1000;
    for (const [name, it] of rows.sort((a, b) => by(b[1]) - by(a[1])).slice(0, 20)) console.log(`  ${name.padEnd(26)}${keys.filter((key) => it[key]).map((key) => `  ${short(it[key])} ${key}`).join('')}`);
  };
  table('by shader', found.parts, ['draws', 'triangles', 'runs', 'turns']);
  table('by the size of what is drawn on', found.sizes, ['draws', 'triangles']);
  if (found.times) console.log(`\n${found.times}`);
}

const [, , at, ...rest] = process.argv;
// Node ends without a word when everything waits for something that never comes.
process.exitCode = 1;
const ends = (why) => { console.log(`  FAIL ${why.message}`); process.exit(1); };
if (at.endsWith('.wasm') && rest[0] === '--held') held(at, rest.slice(1)).then(() => process.exit(), ends);
else if (at.endsWith('.wasm') && rest[0] === '--play') played(at, rest.slice(1)).then(() => process.exit(), ends);
else if (at.endsWith('.wasm')) one(at, rest).then(() => process.exit(0), ends);
else {
  const picked = rest.filter((word) => word !== '--write');
  games(at, picked.length ? picked : [...new Set(Object.keys(GAMES).map((key) => key.split('_')[0]))], rest.includes('--write')).then(() => process.exit(), ends);
}
