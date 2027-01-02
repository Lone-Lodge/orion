// node tools/learn_test.mjs [quick]: see tools/learn_test.sh.
import fs from 'node:fs';
import os from 'node:os';
import { grows } from './grows.mjs';
import { orbSource } from './orb_source.mjs';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { createRequire } from 'node:module';
import { atStart, isDone, numbersIn, numbersOf, seenAt, shapeOf, tunable, withNumber, wrongPoints } from '../docs/learn/numbers.js';
import { hasPicture, newOrion } from '../docs/learn/run.js';

const ROOT = path.resolve(import.meta.dirname, '..'), OUT = path.join(ROOT, 'dist/learn'), quick = process.argv[2] === 'quick';
const { orionHost, OrionExit } = createRequire(import.meta.url)('../runtime/orion_host.js');
const module = (name) => new WebAssembly.Module(fs.readFileSync(path.join(OUT, name)));
const read = (file) => fs.readFileSync(path.join(ROOT, file), 'utf8');
const orion = newOrion({ base: module('base.wasm'), orbs: {}, orionHost, OrionExit });
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'learn_'));
const run = (exe, args) => new Promise((done) => {
  execFile(path.join(ROOT, 'dist', exe), args, { cwd: ROOT, encoding: 'utf8', timeout: 600000, maxBuffer: 1 << 26 }, (why, out, err) => done({ code: why ? why.code : 0, out: out.replaceAll('\r', ''), all: out + err + (why?.killed ? `${exe} was stopped after ten minutes` : "") }));
});
const wrong = [], refused = [], count = { programs: 0, tests: 0 };

async function made(file, lib) {
  const ll = path.join(work, `${file.replaceAll('/', '_')}.ll`), said = await run('orion.exe', [file, ll, '--web', '--quiet', `--lib=${lib}`, lib]);
  if (said.code !== 0) throw new Error(said.all);
  const text = fs.readFileSync(ll, 'utf8');
  fs.rmSync(ll);
  return orion.make(text);
}
function ran(it) {
  let out = '';
  return { code: orion.run(it, (text) => { out += text; }), get out() { return out; } };
}

async function program(file) {
  const it = await made(file, 'orbs');
  count.programs++;
  if (hasPicture(it)) return;
  const here = ran(it), natively = await run('orbit.exe', ['run', file]);
  // First it says that it builds.
  natively.out = natively.out.split(/^ +ok  .*\n/m).at(-1);
  if (here.code !== natively.code || here.out !== natively.out) throw new Error(`a page says\n${here.out}(${here.code}) and natively it is\n${natively.out}(${natively.code})`);
}

// What a page cannot do is listed by the gate that runs the same tests as pages of their own.
const conformance = read('tools/wasm_conformance.js');
const nativeOnly = /const NATIVE_ONLY = \[([^\]]*)\]/.exec(conformance)[1];
const onAPage = /const ON_A_PAGE = \{([^}]*)\}/.exec(conformance)[1];
async function test(file) {
  const other = new RegExp(`'${path.basename(file)}': (\\d+)`).exec(onAPage);
  const want = Number((other || /test_(\d+)/.exec(file))[1]);
  try {
    const { code } = ran(await made(file, 'orbs'));
    count.tests++;
    if ((code & 255) !== (want & 255)) wrong.push(`${file}  answers ${code}`);
  } catch (why) {
    const listed = nativeOnly.includes(`'${path.basename(file)}'`);
    if (listed && /a page has no/.test(why.message)) refused.push(file); else throw why;
  }
}

// The numbers that are pulled in the page.
const small = 'define begin(s: Screen) -> f32: 0.6\n\ndefine frame(x: f32, s: Screen) -> f32:\n    x + dial("a", 0.5, -6, 6) + f(-2, x / 3)\n\ndefine main(): show("T", 9, 9, begin, frame)\n', numbers = numbersOf(small), begins = atStart(small);
const said = JSON.stringify([
  numbers.slice(0, 6).map((it) => it.word), numbers[1].dial, begins(0), begins(1), withNumber(small, 1, -1.25).includes('dial("a", -1.3, -6, 6)'), shapeOf(withNumber(small, 0, 3)) === shapeOf(small),
  tunable(small).live, tunable(small).source.includes('f(dial("number 4", -2, -1000000000, 1000000000), x / 3)'), tunable(small, [4]).live, seenAt([0, 3, 0], [0, 3, 0, 1, 0.5, 9], 2).map((n) => Math.round(n * 1000) / 1000), seenAt([0, 0, 20], [0, 0, 0, 0, 0, 9], 2),
]);
if (said !== '[["0.6","0.5","-6","6","-2","3"],"a",true,false,true,true,[0,1,4],true,[0,1],[0.5,0.5],null]') wrong.push(`numbers.js answers ${said}`);

// A page with a picture begins the runtime by itself, and gives it what orion_host.js has.
for (const { module: from, name } of WebAssembly.Module.imports(module('base.wasm'))) if (from === 'env' && !orionHost(() => {}).env[name]) wrong.push(`base.wasm wants ${name}, and no page has it`);

const examples = fs.readdirSync(path.join(ROOT, 'orbs')).map((orb) => `orbs/${orb}/examples`).filter((dir) => fs.existsSync(path.join(ROOT, dir)))
  .flatMap((dir) => fs.readdirSync(path.join(ROOT, dir)).filter((name) => name.endsWith('.or')).map((name) => `${dir}/${name}`));
const tests = fs.readdirSync(path.join(ROOT, 'tests/suite/tests')).filter((name) => /^test_\d+.*\.or$/.test(name)).sort().filter((_, i) => !quick || i % 8 === 0).map((name) => `tests/suite/tests/${name}`);
const left = [...examples.map((file) => [program, file]), ...tests.map((file) => [test, file])];
await Promise.all(Array.from({ length: os.availableParallelism() }, async () => {
  while (left.length) {
    const [does, file] = left.shift();
    await does(file).catch((why) => wrong.push(`${file}  ${String(why.message).slice(0, 600)}`));
  }
}));

if (!quick || process.env.COMPILER) {
  const orbs = Object.fromEntries(['core'].map((orb) => [orb, orbSource(path.join(ROOT, 'orbs', orb))]));
  const whole = newOrion({ base: module('base.wasm'), compiler: module('compiler.wasm'), orbs, orionHost, OrionExit });
  const good = whole.compile('use core\n\ndefine main():\n    print_line(trim("  hi  "))\n');
  let out = '';
  if (good.ll) whole.run(whole.make(good.ll), (text) => { out += text; });
  if (out !== 'hi\n') wrong.push(`the compiler in a page: ${good.said || out}`);
  const bad = whole.compile('define main():\n    print_line(nobody)\n');
  if (!/page\.or:2.*nobody/s.test(bad.said)) wrong.push(`the compiler in a page says of a fault: ${bad.said}`);
  wrong.push(...grows(orbs));
  // What is on the screen lies in `ui/` beside the program, and is found there.
  const shown = whole.compile('event Bought\nsingleton Purse: coins: number = 0\n\ndefine main():\n    print_line("hi")\n', { 'ui/shop.ui': new TextEncoder().encode('title shop:\n    sais = purse.coins\n') });
  if (!/ui\/shop\.ui:2.*sais/s.test(shown.said)) wrong.push(`the compiler in a page did not read ui/shop.ui: ${shown.said}`);
}
// What an example's page points at is there still, or `orbit learn` stops.
for (const orb of fs.readdirSync(path.join(ROOT, 'orbs'))) {
  const dir = `orbs/${orb}/examples`;
  if (!fs.existsSync(path.join(ROOT, dir))) continue;
  for (const json of fs.readdirSync(path.join(ROOT, dir)).filter((it) => it.endsWith('.json'))) {
    const name = json.slice(0, -5), text = read(`${dir}/${name}.or`), ui = `ui/${name}.ui`;
    const beside = [...text.matchAll(/\bembed "([^"]+)"/g)].map((it) => it[1]).concat(fs.existsSync(path.join(ROOT, dir, ui)) ? [ui] : []);
    const lost = wrongPoints(text, JSON.parse(read(`${dir}/${json}`)), Object.fromEntries(beside.map((it) => [it, read(`${dir}/${it}`)])));
    for (const it of lost) wrong.push(`${dir}/${json}: ${it}`);
  }
}
// What there is to try can be done, and is seen to be.
for (const file of examples) {
  const beside = path.join(ROOT, file.replace(/\.or$/, '.json'));
  if (!fs.existsSync(beside)) continue;
  for (const one of JSON.parse(fs.readFileSync(beside, 'utf8')).tries || []) {
    const name = one.file || 'first', text = read(one.file ? path.join(path.dirname(file), one.file) : file);
    const which = one.dial ? numbersOf(text).findIndex((it) => it.dial === one.dial) : numbersIn(text, one.row)[0].which;
    if (isDone(one, { [name]: text }, 'first') || !isDone(one, { [name]: withNumber(text, which, one.least ?? one.most) }, 'first')) wrong.push(`${file}: ${one.does}`);
  }
}
fs.rmSync(work, { recursive: true });
for (const it of wrong) console.log(`  FAIL ${it}`);
console.log(`  learn: ${count.programs} programs of orbs, ${count.tests} of the language's tests, ${refused.length} native only, ${wrong.length} wrong`);
process.exit(wrong.length ? 1 : 0);
