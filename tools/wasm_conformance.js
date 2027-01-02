// Run the smoke suite as web programs. tests/test_<N>_*.or must answer N
// natively; here `orbit web` builds it, node runs it, and the answer has to be
// the same. A program that needs what a page does not have (sockets, tasks,
// processes) must be refused, and only those named below may be.
// Every one is built to end with 71 if a value is left behind.
// After them come the pages, each in a process and a folder of its own.
// Args: <root> [comma,separated,filter substrings of tests and pages] | <root> --page <name>
// SLICE=2/3 takes the second third of it all.
const fs = require('fs'), path = require('path');
const { execFile } = require('child_process');
const ROOT = path.resolve(process.argv[2] || '.');
const TESTS = path.join(ROOT, 'tests/suite/tests');
const ORBIT = path.join(ROOT, 'dist/orbit.exe');
const RUNNER = path.join(__dirname, 'wasm_run.js');
const PAGE = process.argv[3] === '--page' ? process.argv[4] : '';
const TMP = path.join(ROOT, 'dist/.wasmconf', PAGE);
const AT_ONCE = 4;
const BUILD = 600000;   // the longest a build may take, for one that hangs
fs.mkdirSync(TMP, { recursive: true });

const NATIVE_ONLY = [
  'test_35_tasks_leave_nothing.or',
  'test_5_deep_recursion_in_a_task.or',
  'test_5_udp_any_bytes.or',
  'test_42_async_interleave.or',
  'test_42_a_command_is_fed.or',
  'test_42_net_sleeper_wakes.or',
  'test_42_async_native.or',
  'test_42_capture_all_of_it.or',
  'test_42_delimited_resume.or',
  'test_42_effects_in_tasks.or',
  'test_42_general_floor.or',
  'test_42_net_concurrent.or',
  'test_42_net_loopback.or',
  'test_42_net_scoped.or',
  'test_42_net_timeout.or',
  'test_42_par_turns_meet.or',
  'test_43_par_turns_meet_again.or',
  'test_42_proc_parallel.or',
  'test_42_scheduler.or',
  'test_42_scheduler_tasks.or',
  'test_42_task_awaits_task.or',
  'test_42_udp_loopback.or',
  'test_42_watch_core.or',
  'test_44_async_sleep.or',
  'test_42_a_choice_out_of_a_task.or',
  'test_42_lists_handed_to_functions.or',
  'test_42_types_with_two_kinds.or',
  'test_42_tasks_of_any_kind.or',
  'test_49_timers_are_tasks.or',
  'test_70_a_task_awaited_twice.or',
  'test_70_tasks_wait_in_a_ring.or',
  'test_70_too_deep_in_a_task.or',
];

const filter = process.argv[3] && !PAGE ? process.argv[3].split(',') : null;
const files = fs.readdirSync(TESTS).filter((f) => /^test_\d+.*\.or$/.test(f)
  && (!filter || filter.some((s) => f.includes(s)))).sort();

// What a test embeds lies beside it.
if (!PAGE) for (const f of fs.readdirSync(TESTS)) if (!/\.or$/.test(f)) fs.copyFileSync(path.join(TESTS, f), path.join(TMP, f));

const checked = { ...process.env, ORION_LEAKS: '1' };
// In a folder of its own, for two `orbit run` in one would write over each other.
const run = (exe, args, timeout, env = checked) => new Promise((done) => {
  execFile(exe, args, { timeout, encoding: 'utf8', env, cwd: TMP }, (err, out, errText) => done({ err, out, log: out + errText }));
});

async function check(f) {
  const source = path.join(TMP, f), wasm = source.replace(/\.or$/, '.wasm');
  fs.copyFileSync(path.join(TESTS, f), source);
  fs.rmSync(wasm, { force: true });
  const built = await run(ORBIT, ['web', source], BUILD);
  if (!fs.existsSync(wasm)) {
    const missing = [...built.log.matchAll(/a web page has no `([^`]+)`/g)].map((m) => m[1]);
    return missing.length ? { refused: missing.join(' ') } : { wrong: `not built: ${built.log.trim().split('\n').pop().slice(0, 120)}` };
  }
  const ran = await run('node', [RUNNER, wasm], 30000);
  if (ran.err) return { wrong: ran.err.killed ? 'never ended' : 'the runner failed' };
  const { actual, trap } = JSON.parse(ran.out);
  const expected = Number(/^test_(\d+)/.exec(f)[1]);
  if (trap) return { wrong: `trap: ${trap}` };
  return actual === expected ? {} : { wrong: `expected ${expected}, got ${actual}` };
}

// The page calls a public function, which calls the page's own back.
async function demo() {
  const source = path.join(TMP, 'demo.or');
  fs.copyFileSync(path.join(ROOT, 'tests/page/wasm_demo/demo.or'), source);
  // As a page builds it, for a page that offers only what it draws with.
  await run(ORBIT, ['web', source], BUILD, { ...process.env, ORION_LEAKS: '' });
  const colors = [];
  const env = { clear() {}, fill_circle(x, y, r, color) { colors.push(Number(color)); }, host_sin: Math.sin, host_cos: Math.cos };
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'demo.wasm')), { env });
  instance.exports.render(1.5);
  if (colors.join() !== '0,1,2,3,4,5,6,7') throw new Error(`drew ${colors.join()}`);
}

// 100,000 objects end up in the same places on all cores and on the page's only one,
// which never runs `main`, with nothing left of those that were used up.
async function swarm() {
  const source = path.join(TMP, 'swarm.or');
  fs.copyFileSync(path.join(ROOT, 'tests/page/swarm/swarm.or'), source);
  await run(ORBIT, ['web', source], BUILD);
  const native = /sum (\d+)/.exec((await run(ORBIT, ['run', source], BUILD)).out);
  const { orionHost } = require('../runtime/orion_host.js');
  const host = orionHost(() => {});
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'swarm.wasm')), { env: host.env });
  const program = host.start(instance);
  program.start(100000n);
  program.step();
  const before = host.memory.buffer.byteLength;
  for (let i = 1; i < 600; i++) program.step();
  if (!native || String(program.sum()) !== native[1]) throw new Error(`${program.sum()} on the page, ${native && native[1]} on its own`);
  if (host.memory.buffer.byteLength > before + 4000000) throw new Error('grows for each that is used up');
}

// A page may ask for a text as often as it likes: each answer is given back at
// the next call.
async function answers() {
  const source = path.join(TMP, 'answers.or');
  fs.writeFileSync(source, 'public define name(i: number) -> text:\n    "name {i}"\n\ndefine main() -> number:\n    0\n');
  await run(ORBIT, ['web', source], BUILD);
  const { orionHost } = require('../runtime/orion_host.js');
  const host = orionHost(() => {});
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'answers.wasm')), { env: host.env });
  const { memory, name } = instance.exports;
  name(1n);
  const before = memory.buffer.byteLength;
  let at;
  for (let i = 0n; i < 200000n; i++) at = Number(name(i));
  const said = Buffer.from(memory.buffer, at, 11).toString();
  if (said !== 'name 199999') throw new Error(`answered ${said}`);
  if (memory.buffer.byteLength > before + 1000000) throw new Error('kept every answer');
}

// A large game goes past 2 GB, and a place there comes to the page as a number below 0.
async function highUp() {
  const { orionHost } = require('../runtime/orion_host.js');
  let said = '';
  const host = orionHost((text) => { said += text; });
  const memory = new WebAssembly.Memory({ initial: 33000 }), at = 2 ** 31 + 100;
  host.start({ exports: { memory } });
  Buffer.from(memory.buffer, at, 9).write('high up\0\0');
  host.env.host_write(0, at | 0, 7);
  if (said !== 'high up') throw new Error(`said ${said}`);
}

// A scene is built into a page, and a file that the page fetches comes on a later
// call. One there is none of is told as missing.
async function filesInPage() {
  const { orionHost } = require('../runtime/orion_host.js');
  const start = async (name) => {
    const built = await run(ORBIT, ['web', path.join(TMP, `${name}.or`)], BUILD);
    if (built.err) throw new Error(`${name}.or was not built: ${built.log.trim().slice(0, 300)}`);
    const host = orionHost(() => {});
    return host.start((await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, `${name}.wasm`)), { env: host.env })).instance);
  };
  for (const f of fs.readdirSync(path.join(ROOT, 'tests/scene'))) fs.copyFileSync(path.join(ROOT, 'tests/scene', f), path.join(TMP, f));
  const code = (await start('scene')).main();
  if (Number(code) !== 0) throw new Error(`tests/scene answered ${code}`);
  fs.writeFileSync(path.join(TMP, 'files.or'), `type Player: speed: f32
public define look(first: truth) -> number:
    edit files: Assets = if first then new_assets() else slot_get("files")
    if first:
        want(edit files, "player.config")
        want(edit files, "none")
    came = arrivals(edit files)
    slot_set("files", files)
    if length(came) is 0 or not is_missing(files, "none"): return 0
    choose asset_or(files, "player.config", "") as result Player:
        ok(player) then to_whole(player.speed)
        error(_why) then -1
define main() -> number: 0
`);
  const real = global.fetch;
  global.fetch = async (name) => (name === 'player.config' ? new Response('speed = 7') : new Response('', { status: 404 }));
  const program = await start('files');
  const before = program.look(1n);
  await new Promise((done) => setTimeout(done, 50));
  const after = program.look(0n);
  global.fetch = real;
  if (Number(before) !== 0 || Number(after) !== 7) throw new Error(`answered ${before} and then ${after}`);
}

// The browser keeps a saved game until the next visit, and a page that may keep nothing is told.
async function savesInPage() {
  fs.writeFileSync(path.join(TMP, 'saves.or'), `public define keep(day: number) -> number:
    choose save_game("Orion test/räv", [day, 0, 255, -1]):
        ok(_done) then length(saved_games("Orion test"))
        error(_why) then -1
public define open() -> number:
    choose load_game("Orion test/räv", [0], []):
        ok(kept) then
            require kept is [kept[0], 0, 255, -1] and has(saved_games("Orion test"), "Orion test/räv")
            kept[0]
        error(_why) then -1
public define keep_large(n: number) -> number:
    choose save_game("Orion test/varg", loop i in 0 until 200000: collect n + i):
        ok(_done) then 1
        error(_why) then -1
public define large() -> number:
    choose load_game("Orion test/varg", [0], []):
        ok(kept) then
            require length(kept) is 200000 and kept[199999] is kept[0] + 199999
            kept[0]
        error(_why) then -1
public define clear():
    remove_saved_game("Orion test/räv")
    remove_saved_game("Orion test/varg")
define main() -> number: 0
`);
  const built = await run(ORBIT, ['web', path.join(TMP, 'saves.or')], BUILD);
  if (built.err) throw new Error(`not built: ${built.log.trim().slice(0, 300)}`);
  const { orionHost } = require('../runtime/orion_host.js');
  const visit = async (what, ...given) => {
    const host = orionHost(() => {});
    const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'saves.wasm')), { env: host.env });
    return Number(host.start(instance)[what](...given) ?? 0);
  };
  // Only what is set can be listed, as in a browser.
  const Store = class {
    getItem(key) { return Object.hasOwn(this, key) ? this[key] : null; }
    setItem(key, text) { this[key] = String(text); }
    removeItem(key) { delete this[key]; }
  };
  const real = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');
  const put = (value) => Object.defineProperty(globalThis, 'localStorage', { value, configurable: true, writable: true });
  put(new Store());
  const said = [await visit('open'), await visit('keep', 41n), await visit('keep', 42n), await visit('open')];
  await visit('clear');
  said.push(await visit('open'));
  put(undefined);
  said.push(await visit('keep', 1n));
  // A large game goes in the database, and is there for the next page.
  put(new Store());
  const base = new Map();
  const soon = (it) => { queueMicrotask(() => it.onsuccess && it.onsuccess({ target: it })); return it; };
  const cursor = () => {
    const all = [...base], it = {};
    const next = () => { it.result = all.length ? { key: all[0][0], value: all.shift()[1], continue: next } : null; soon(it); };
    next();
    return it;
  };
  const shelf = { put: (value, name) => base.set(name, value), delete: (name) => base.delete(name), openCursor: cursor };
  globalThis.indexedDB = { open: () => soon({ result: { transaction: () => ({ objectStore: () => shelf }) } }) };
  said.push(await visit('keep_large', 7n), base.size, await visit('large'), await visit('keep', 5n), await visit('open'));
  await visit('clear');
  said.push(await visit('large'), base.size);
  delete globalThis.indexedDB;
  if (real) Object.defineProperty(globalThis, 'localStorage', real); else delete globalThis.localStorage;
  if (said.join() !== '-1,1,1,42,-1,-1,1,1,7,2,5,-1,0') throw new Error(`answered ${said}`);
}

// A page asks its own program through the bridge, and only if it was built with `--live`.
async function bridgeInPage() {
  const source = path.join(TMP, 'bridged.or');
  const lines = fs.readFileSync(path.join(ROOT, 'tests/bridge/harbour.or'), 'utf8');
  fs.copyFileSync(path.join(ROOT, 'tests/bridge/harbour.scene'), path.join(TMP, 'harbour.scene'));
  fs.writeFileSync(source, `${lines.slice(0, lines.indexOf('define main'))}
public define start():
    slot_set("game", new_game())
    edit live: Bridge<Game, Parts> = open_bridge("", 0)
    give_text(edit live, "thing gull:\\n    at = (3, 0, 4)\\n    sails = (speed: 60, far: 90)\\n")
    slot_set("live", live)
public define turn() -> number:
    edit g: Game = slot_get("game")
    edit live: Bridge<Game, Parts> = slot_get("live")
    ask_game(edit live, "see gull")
    if meet(edit live, edit g, stand, parts_now): step(edit g)
    slot_set("game", g)
    slot_set("live", live)
    if contains(last_answer(live), "at = (5, 0, 4)") then 1 else 0
define main() -> number: 0
`);
  const { orionHost } = require('../runtime/orion_host.js');
  for (const [more, wanted] of [[['--live'], 1], [[], 0]]) {
    const built = await run(ORBIT, ['web', source, ...more], BUILD);
    if (built.err) throw new Error(`not built: ${built.log.trim().slice(0, 300)}`);
    const host = orionHost(() => {});
    const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'bridged.wasm')), { env: host.env });
    const program = host.start(instance);
    program.start();
    program.turn();
    program.turn();
    const said = Number(program.turn());
    if (said !== wanted) throw new Error(`${more.join('') || 'handed over'}: ${said}`);
  }
}

// The browser's own stack ends too deep recursion. The page is told in Orion's
// words, and can go on calling the same program.
async function deep() {
  const source = path.join(TMP, 'deep.or');
  fs.writeFileSync(source, 'public define down(n: number, step: number) -> number:\n    if n is 0 then 0 else 1 + down(n - step, step) % 7\n\ndefine main() -> number:\n    0\n');
  await run(ORBIT, ['web', source], BUILD);
  const { orionHost, OrionExit } = require('../runtime/orion_host.js');
  let said = '';
  const host = orionHost((text) => { said += text; });
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(TMP, 'deep.wasm')), { env: host.env });
  const program = host.start(instance);
  let code;
  try { program.down(1000000000n, 1n); } catch (e) { code = e instanceof OrionExit ? e.code : e.message; }
  if (code !== 70 || !/too deep recursion in `down` at .*deep\.or:1:/.test(said)) throw new Error(`${code} ${said}`);
  if (Number(program.down(5n, 1n)) !== 5) throw new Error('cannot be called again');
}

// Two exports of one name make a file no browser opens.
async function clash() {
  const source = path.join(TMP, 'clash.or');
  fs.writeFileSync(source, 'public define memory() -> number:\n    1\npublic define main() -> number:\n    memory()\n');
  await run(ORBIT, ['web', source], BUILD);
  if (fs.existsSync(path.join(TMP, 'clash.wasm'))) throw new Error('a public `memory` was let through');
}

// The compiler alone writes LLVM text: a .wasm it named would be no such thing.
async function alone() {
  const source = path.join(TMP, 'clash.or'), wasm = path.join(TMP, 'alone.wasm');
  const said = await run(path.join(ROOT, 'dist/orion.exe'), [source, wasm, path.join(ROOT, 'orbs')], BUILD);
  if (fs.existsSync(wasm) || !said.err || !said.log.includes('orbit web')) throw new Error('`orion prog.or prog.wasm` does not point to `orbit web`');
}

// What is asked of each page.
// What Orion Showcase does on its stands comes out the same on all cores and on the page's only one: physics, walls that
// break, cloth, jelly, water, those who find their way, and figures.
async function stands() {
  const folder = path.join(TMP, 'stands');
  fs.cpSync(path.join(ROOT, 'examples/showcase'), folder, { recursive: true });
  fs.copyFileSync(path.join(ROOT, 'tests/page/stands.or'), path.join(folder, 'stands_test.or'));
  await same_sum(path.join(folder, 'stands_test.or'));
}

// So do a land, a town, a hero, a brain that learns and villagers who live by rules, that the page hands over a letter
// at a time. Done over and over it leaves nothing behind.
async function village() {
  for (const name of ['village.or', 'village.rules']) fs.copyFileSync(path.join(ROOT, 'tests/page', name), path.join(TMP, name));
  const { program, host, sum } = await same_sum(path.join(TMP, 'village.or'), (program) => {
    for (const byte of fs.readFileSync(path.join(TMP, 'village.rules'))) program.type_in(BigInt(byte));
  });
  const again = () => { if (String(program.do_all()) !== sum) throw new Error('another time it went another way'); };
  // The second time may need a little more: what the first one keeps lies in the way of its largest lists.
  again();
  const before = host.memory.buffer.byteLength;
  for (let i = 0; i < 2; i++) again();
  if (host.memory.buffer.byteLength > before) throw new Error('grows each time');
}

async function same_sum(source, first = () => {}) {
  await run(ORBIT, ['web', source], BUILD);
  const { out, log } = await run(ORBIT, ['run', source], BUILD);
  const native = /^sum (\d+)/m.exec(out);
  if (!native) throw new Error(`says no sum on its own: ${log.slice(-2000)}`);
  const { orionHost } = require('../runtime/orion_host.js');
  let said = '';
  const host = orionHost((text) => { said += text; });
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(source.replace(/\.or$/, '.wasm')), { env: host.env, screen: new Proxy({}, { get: () => () => 0 }) });
  const program = host.start(instance);
  first(program);
  const sum = String(program.do_all());
  if (sum !== native[1]) throw new Error(`${sum} on the page, ${native[1]} on its own\n${said}\n${out}`);
  return { program, host, sum };
}

const PAGES = {
  'the stands of the showcase': stands,
  'a village': village,
  'numbers and circles': demo,
  'a swarm': swarm,
  'files in a page': filesInPage,
  'saved games in a page': savesInPage,
  'the bridge in a page': bridgeInPage,
  'a page\'s answers': answers,
  'places past 2 GB': highUp,
  'too deep recursion': deep,
  'export names': async () => { await clash(); await alone(); },
};

async function pageAlone(name) {
  const said = await run('node', [__filename, ROOT, '--page', name], 3600000, process.env);
  return said.err ? { wrong: said.log.trim() || 'the page ended without a word' } : {};
}

(async () => {
  if (PAGE) {
    await PAGES[PAGE]().catch((e) => { console.log(e.message); process.exitCode = 1; });
    return;
  }
  const [at, of] = (process.env.SLICE || '1/1').split('/').map(Number);
  const mine = (_, i) => i % of === at - 1;
  const pages = Object.keys(PAGES).filter((name) => !filter || filter.some((s) => name.includes(s))).filter(mine);
  const tests = files.filter(mine);
  const wrong = [], refused = [], right = [];
  const settle = async (f) => {
    const said = await check(f);
    if (said.wrong) wrong.push(`${f}  ${said.wrong}`);
    else if (said.refused) {
      refused.push(`${f}  ${said.refused}`);
      if (!NATIVE_ONLY.includes(f)) wrong.push(`${f}  refused, and not listed as native only: ${said.refused}`);
    } else {
      right.push(f);
      if (NATIVE_ONLY.includes(f)) wrong.push(`${f}  runs on the web now: take it off the native only list`);
    }
  };
  // The first alone: it builds the runtime object the others link.
  if (tests.length) await settle(tests[0]);
  const left = [...pages.map((name) => async () => {
    const said = await pageAlone(name);
    if (said.wrong) wrong.push(`${name}  ${said.wrong}`);
  }), ...tests.slice(1).map((f) => () => settle(f))];
  await Promise.all(Array.from({ length: AT_ONCE }, async () => {
    while (left.length) await left.shift()();
  }));
  console.log(`wasm conformance: ${tests.length} test(s) and ${pages.length} page(s), ${right.length} right, ${refused.length} native only, ${wrong.length} wrong`);
  wrong.sort().forEach((x) => console.log(`  ${x}`));
  if (filter) refused.sort().forEach((x) => console.log(`  native only: ${x}`));
  if (wrong.length) process.exit(1);
})();
