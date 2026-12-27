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
// The page's own code runs here (runtime/orion_screen.js), on a card that does nothing. So the
// counts are the same on every computer, and they are what decides. Time is not, and only warns.
// A page built with `orbit web --times` also tells what the program's time went to.
// What the card counts itself, as how much of a list is seen, is not known here.
const fs = require('fs'), path = require('path'), vm = require('vm');

const ROOT = path.join(__dirname, '..'), SAVED = path.join(__dirname, 'speed.txt');
// A telephone held upright: 1080 x 1988 with 2.8 pixels to each of the page's.
const SCALE = 2.8, WIDE = 1080 / SCALE, HIGH = 1988 / SCALE;
// Shadows, blocks of light and how fine it is drawn settle over some seconds.
const WARM = 300, PICTURES = 60;
// A card that keeps up, and one that is late: it is not to be given more to do for that.
const RATES = [60, 26];

// What the page of each does on a telephone before one plays.
const GAMES = {
  apples: [],
  apples_middle: [['set_effort', 1n]],
  apples_full: [['set_effort', 2n]],
  showcase: [],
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
// What `engine` draws is as few drawings as a list written by hand, but for one or two.
const ALIKE = { things: 'things_hand' };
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
    createBuffer: made('buffer'), createTexture: made('texture'),
    createRenderPipelineAsync: async () => dull(), createComputePipelineAsync: async () => dull(),
    queue: { writeBuffer: nothing, writeTexture: nothing, submit: () => { sent.most = Math.max(sent.most, sent.turns); sent.turns = 0; }, onSubmittedWorkDone: async () => {} },
  });
}

// A page with one canvas, whose clock goes only when it is told to.
async function openPage(file, first) {
  const hears = {}, next = [];
  const page = { now: 0, said: '' };
  const element = () => ({ style: {}, dataset: {}, addEventListener: nothing, append: nothing, remove: nothing, setAttribute: nothing, focus: nothing });
  const canvas = {
    ...element(), clientWidth: WIDE, clientHeight: HIGH, width: 0, height: 0, tabIndex: 0, dataset: { meter: '' }, setPointerCapture: nothing,
    addEventListener: (name, then) => { (hears[name] ||= []).push(then); },
    getContext: () => dull({ getCurrentTexture: () => ({ width: canvas.width, height: canvas.height }) }),
  };
  const flags = new Proxy({}, { get: () => 0 });
  class Clock extends Date { constructor(...given) { super(...(given.length ? given : [page.now])); } static now() { return Math.floor(page.now); } }
  const inside = {
    console, WebAssembly, TextDecoder, TextEncoder, AbortController, URL, setTimeout, clearTimeout, Date: Clock,
    performance: { now: () => page.now }, devicePixelRatio: SCALE, addEventListener: nothing, removeEventListener: nothing,
    // Everything is drawn by lot the same way each time.
    crypto: { getRandomValues: (bytes) => bytes.fill(7) },
    fetch: async (name) => { const at = path.join(path.dirname(file), name); return { ok: fs.existsSync(at), arrayBuffer: async () => new Uint8Array(fs.readFileSync(at)).buffer }; },
    navigator: { language: 'en', userAgent: '', gpu: { requestAdapter: async () => dull({ limits: {}, features: new Set(), info: {}, requestDevice: async () => fakeDevice() }) } },
    document: { ...element(), body: element(), documentElement: { lang: 'en' }, createElement: element, hasFocus: () => true, activeElement: canvas },
    requestAnimationFrame: (then) => next.push(then),
    GPUBufferUsage: flags, GPUTextureUsage: flags, GPUShaderStage: flags, GPUMapMode: flags,
  };
  inside.globalThis = inside;
  vm.createContext(inside);
  // The browser can wait for the card in the middle of a turn, and there is nothing to wait for here.
  const code = ['orion_host.js', 'orion_screen.js'].map((name) => fs.readFileSync(path.join(ROOT, 'runtime', name), 'utf8')).join('\n');
  inside.exact = () => performance.now();
  vm.runInContext(`${code}
    const hostOf = orionHost;
    orionHost = (...given) => { const host = hostOf(...given); host.env.host_exact_ms = exact; return host; };
    globalThis.orionScreen = orionScreen; globalThis.orionMeter = orionMeter;`, inside, { filename: 'orion_screen.js' });
  const wrong = [];
  const opened = inside.orionScreen(canvas, fs.readFileSync(file), (text, isError) => { page.said += text; if (isError) wrong.push(text); }, undefined, first);
  // What the page waits for is there at once, so a few rounds are enough for it to ask for the next.
  const asks = async () => { for (let i = 0; i < 50 && !next.length; i++) await new Promise(setImmediate); };
  page.turn = async (ms) => {
    page.now += ms;
    const turn = next.shift();
    if (!turn) throw new Error(`the game has stopped: ${wrong.join('') || page.said || 'it opened no window'}`);
    const from = process.hrtime.bigint();
    turn();
    const took = Number(process.hrtime.bigint() - from) / 1e6;
    await asks();
    return took;
  };
  page.touch = async (what, x, y) => {
    const e = { offsetX: x / SCALE, offsetY: y / SCALE, clientX: x / SCALE, clientY: y / SCALE, pointerId: 1, pointerType: 'touch', isPrimary: true, button: 0, preventDefault: nothing };
    for (const then of hears[what] || []) then(e);
    await page.turn(1000 / 60);
  };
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
  page.memory = () => inside.orionMeter.card.memory().most / 1e6;
  // What is taken and not given back, now: by the program, on the card, and rows in the page's list of it.
  page.held = () => ({ program: Number(exports.orion_heap_held()), card: [...onCard.keys()].reduce((sum, it) => sum + it.bytes, 0), things: onCard.size, rows: inside.orionMeter.card.memory().rows });
  page.tally = () => inside.orionMeter.card?.tally;
  return page;
}

// What the page sets, before the first picture, and then the presses.
async function startGame(file, does) {
  const page = await openPage(file, (exports) => {
    for (const [name, ...given] of does) {
      if (name === 'press') continue;
      if (!exports[name]) throw new Error(`the program has no public \`${name}\``);
      exports[name](...given);
    }
  });
  for (const [name, ...given] of does) {
    if (name !== 'press') continue;
    await page.touch('pointerdown', ...given);
    await page.touch('pointerup', ...given);
  }
  return page;
}

// How long this computer takes for a fixed piece of work, to tell a slow game from a slow computer.
function yardstick() {
  const all = new Float64Array(1 << 16);
  let best = Infinity;
  for (let turn = 0; turn < 20; turn++) {
    const from = process.hrtime.bigint();
    for (let k = 0; k < 8; k++) for (let i = 0; i < all.length; i++) all[i] = all[(i * 7 + k) & 65535] * 0.5 + Math.sqrt(i + k);
    best = Math.min(best, Number(process.hrtime.bigint() - from) / 1e6);
  }
  return best;
}

async function measure(file, does, hz, pictures = PICTURES) {
  sent.most = 0;
  const page = await startGame(file, does);
  for (let i = 0; i < WARM; i++) await page.turn(1000 / hz);
  const tally = page.tally();
  if (!tally) throw new Error('the program draws nothing');
  tally.whole = true;
  page.text('orion_times_text');   // what came before is not to be in it
  const sums = {}, took = [];
  for (let i = 0; i < pictures; i++) {
    took.push(await page.turn(1000 / hz));
    for (const key in COUNTS) sums[key] = (sums[key] || 0) + tally.last[key];
  }
  const each = (it) => Object.fromEntries(Object.entries(it).map(([key, sum]) => [key, sum / pictures]));
  const rows = (map) => [...map].map(([name, it]) => [name, each(it)]);
  took.sort((a, b) => a - b);
  return { counts: each(sums), parts: rows(tally.parts), sizes: rows(tally.sizes), ms: took[took.length >> 2], worst: took.at(-1), memory: page.memory(), heaviest: sent.most, times: page.text('orion_times_text') };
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
const isWorse = (now, was, small) => now > was * 1.1 && now - was > small;

function judge(name, hz, found, was, stick) {
  const least = name === 'apples' ? PLAIN : SMALL;
  const where = `${name}, ${hz} pictures a second`, out = [];
  const hold = (what, now, before, small, more) => {
    if (before === undefined) out.push(`FAIL ${where}: ${what} are not in tools/speed.txt`);
    else if (isWorse(now, before, small)) out.push(`FAIL ${where}: ${short(now)} ${what} a picture, and it was ${short(before)}${more ? `\n       the most: ${more}` : ''}`);
    else if (isWorse(before, now, small)) out.push(`better ${where}: ${short(now)} ${what} a picture, and it was ${short(before)}`);
  };
  for (const key in COUNTS) hold(COUNTS[key], found.counts[key], was[key], least[key], dearest(found, key));
  if (hz === RATES[0]) hold('MB on the card at most', found.memory, was.memory, 20);
  if (found.heaviest > TOO_MUCH) out.push(`FAIL ${where}: ${short(found.heaviest)} turns of computing are sent at once, and a telephone may lose its card`);
  // The dearest on a telephone has been many small pictures, which the sum does not show.
  if (was.draws !== undefined) for (const [size, it] of found.sizes) hold(`drawings on ${size}`, it.draws, was[`on_${size}`] || 0, least.draws);
  const slow = was.ms && found.ms / stick > was.ms * 2 && found.ms > was.ms * stick + 2;
  if (slow) out.push(`slower? ${where}: its own work takes ${(found.ms / stick / was.ms).toFixed(1)} times as long as it did, next to a fixed piece of work. Time is uneven, so this only warns`);
  return out;
}

// What has to be told is told, and nothing else is.
function provenSelf() {
  const parts = [['rocks', { draws: 9, triangles: 5e5 }], ['sea', { draws: 1, triangles: 10 }]], was = { draws: 10, triangles: 1e5, runs: 0, turns: 0, passes: 1, bytes: 0, memory: 100, ms: 1 };
  const found = (triangles, small = 0) => ({ counts: { ...was, triangles }, memory: 100, heaviest: 0, sizes: [['64x64', { draws: small }]], parts, ms: 1 });
  const said = (it) => judge('test', 60, it, was, 1).join('\n');
  const holds = said(found(1e5)) === '' && said(found(1.05e5)) === '' && /^FAIL .*500 thousand triangles[^]*rocks 500 thousand, sea/.test(said(found(5e5))) &&
    /^FAIL .*pictures drawn on/.test(judge('apples', 60, { ...found(1e5), counts: { ...was, passes: 3 } }, was, 1).join('')) && /^better/.test(said(found(1e4))) && /^FAIL .*MB on the card/.test(said({ ...found(1e5), memory: 300 })) && /^FAIL .*sent at once/.test(said({ ...found(1e5), heaviest: 3e8 })) && /^FAIL .*drawings on 64x64/.test(said(found(1e5, 30))) && /^slower\?/.test(said({ ...found(1e5), ms: 9 }));
  if (!holds) throw new Error('speed.js does not tell a game that got worse from one that did not');
}

async function games(folder, given, writes) {
  provenSelf();
  // `apples_full` is the game `apples` as it is asked for more.
  const names = given.flatMap((game) => Object.keys(GAMES).filter((name) => name === game || name.startsWith(`${game}_`)));
  const saved = readSaved(), stick = yardstick();
  let wrong = 0, better = 0;
  const drawn = {};
  for (const name of names) {
    const game = name.split('_')[0];
    // A scene is drawn as fine however late the card is.
    for (const hz of game === 'stress' || game === 'things' ? [60] : RATES) {
      const found = await measure(path.join(folder, game, `${game}.wasm`), GAMES[name], hz);
      const { counts } = found;
      drawn[name] = counts.draws;
      console.log(`  ${name.padEnd(14)} ${hz}/s  ${Object.keys(COUNTS).map((key) => `${key} ${short(counts[key])}`).join('  ')}  memory ${short(found.memory)} MB  program ${found.ms.toFixed(1)} ms`);
      if (writes) {
        const now = saved[`${name} ${hz}`] = {};
        for (const key in COUNTS) now[key] = Math.round(counts[key] * 10) / 10;
        for (const [size, it] of found.sizes.sort()) if (it.draws >= (name === 'apples' ? PLAIN : SMALL).draws) now[`on_${size}`] = Math.round(it.draws * 10) / 10;
        if (hz === RATES[0]) now.memory = Math.round(found.memory);
        now.ms = Math.round(found.ms / stick * 100) / 100;
        continue;
      }
      for (const line of judge(name, hz, found, saved[`${name} ${hz}`] || {}, stick)) {
        console.log(`  ${line}`);
        if (line.startsWith('FAIL')) wrong++;
        if (line.startsWith('better')) better++;
      }
    }
  }
  for (const [name, hand] of Object.entries(ALIKE)) if (drawn[name] > drawn[hand] + 2) {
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
  return { most: most[1], out };
}

async function held(file, given) {
  const laps = given[0] === '--laps' ? Number(given.splice(0, 2)[1]) : 24;
  const { most, out } = await heldFor(file, given.map((word) => { const [name, ...with_] = word.split(','); return [name, ...with_.map(BigInt)]; }), laps);
  console.log(`  ${given.join(' ').padEnd(24)} program ${short(most.program / 1e6)} MB  card ${short(most.card / 1e6)} MB  things ${most.things}`);
  for (const line of out) console.log(`  FAIL ${given.join(' ')} goes on taking memory: ${line}`);
  process.exitCode = out.length ? 1 : 0;
}

async function one(file, given) {
  const option = (name, other) => { const at = given.indexOf(name); return at < 0 ? other : Number(given.splice(at, 2)[1]); };
  const pictures = option('--pictures', PICTURES), hz = option('--hz', 60), does = [];
  for (let i = 0; i < given.length; i++) does.push(/^-?[\d.]/.test(given[i + 1] || '') ? [given[i], ...given[++i].split(',').map((n) => (n.endsWith('n') ? BigInt(n.slice(0, -1)) : Number(n)))] : [given[i]]);
  const found = await measure(file, does, hz, pictures);
  console.log(`a picture on a telephone, ${hz} a second`);
  for (const key in COUNTS) console.log(`${short(found.counts[key]).padStart(14)}  ${COUNTS[key]}`);
  console.log(`${`${found.ms.toFixed(1)} ms`.padStart(14)}  the program, at most ${found.worst.toFixed(1)} ms`);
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
else if (at.endsWith('.wasm')) one(at, rest).then(() => process.exit(0), ends);
else {
  const picked = rest.filter((word) => word !== '--write');
  games(at, picked.length ? picked : [...new Set(Object.keys(GAMES).map((key) => key.split('_')[0]))], rest.includes('--write')).then(() => process.exit(), ends);
}
