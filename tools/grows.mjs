// node tools/grows.mjs: does twice as much take twice as long? tools/learn_test.sh asks it of the compiler and of what every program does.
//
// Counted in instructions (tools/wasm_work.js), so a busy computer answers the same, and one number is held to the other: a list that is
// copied for each thing put in it, or a pass that goes through all functions for each function, shows on every machine and with every clang.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { newOrion } from '../docs/learn/run.js';

const require = createRequire(import.meta.url), { countWork } = require('./wasm_work.js'), { orionHost, OrionExit } = require('../runtime/orion_host.js');
const OUT = path.resolve(import.meta.dirname, '../dist/learn');
const counted = (name) => new WebAssembly.Module(countWork(fs.readFileSync(path.join(OUT, name)), { copies: true }));
// What an instance counted is among what it exports.
let work = [];
const Instance = WebAssembly.Instance;
WebAssembly.Instance = class extends Instance { constructor(...given) { super(...given); if (this.exports.orion_work) work.push(this.exports.orion_work); } };
const done = () => { const all = work.reduce((sum, it) => sum + Number(it.value), 0); work = []; return all; };

// `most` times as much for twice as many. A little more than two is what sorting and tables that grow take.
const MOST = 2.4;
const programs = {
  'a list that grows': ['xs = append(xs, i)', 'edit xs: list of number = []', 'print_line("{length(xs)}")'],
  'a list in a record that grows': ['b.xs = append(b.xs, i)', 'edit b = Box{}'],
  'a list in a record, two at a time': ['b.xs = append(append(b.xs, i), i + 1)', 'edit b = Box{}'],
  'a list in a record, by +=': ['b.xs += [i, i + 1]', 'edit b = Box{}'],
  'a list in an item': ['all[1].xs = append(all[1].xs, i)', 'edit all = [Box{}, Box{}]'],
  'a list in a table': ['by["a"] = append(by["a"], i)', 'edit by: table of list of number = {"a": []}'],
  'an item of a list in a record': ['b.xs[i % 9] += i', 'edit b = Box{xs: loop i in 0 until n: collect i}'],
  'a table that grows': ['t["{i}"] = i', 'edit t: table of number = {}'],
  'a table that is asked': ['s += t["{i}"]', 'edit s = 0\n    edit t: table of number = {}\n    loop i in 0 until n: t["{i}"] = i'],
  'a list changed by a function': ['put(edit xs, i)', 'edit xs: list of number = []'],
  'a record changed by a function': ['grow(edit b, i)', 'edit b = Box{}'],
  'what the file keeps': ['kept.xs[i % 9] += 1', 'loop i in 0 until n: kept.xs = append(kept.xs, i)'],
  'a text of many parts': ['parts = append(parts, "{i},")', 'edit parts: list of text = []', 'print_line("{length(join(parts, ""))}")'],
};
const HEAD = 'type Box: xs: list of number = [], name: text = ""\nedit kept = Box{}\ndefine put(edit xs: list of number, i: number): xs = append(xs, i)\ndefine grow(edit b: Box, i: number): b.xs = append(b.xs, i)\n';
const program = ([turn, before, after = ''], n) => `${HEAD}define main():\n    n = ${n}\n    ${before}\n    loop i in 0 until n: ${turn}\n    ${after}\n`;

// Functions as people write them, each with names of its own.
const large = (n) => Array.from({ length: n }, (_, i) => `type Hero${i}: name: text, hp: number = 10, bag: list of text = []
define heal${i}(edit h: Hero${i}, by: number) -> number:
    if by < 0: return h.hp
    h.hp += by
    loop thing in h.bag: if thing is "oil": h.hp += 1
    h.hp
define told${i}(all: list of Hero${i}) -> text:
    names = loop h in all where h.hp > 0: collect "{h.name} {h.hp}"
    "${i}: {length(names)} {if length(names) > 0 then names[0] else ""}"
define turn${i}() -> number:
    edit all = [Hero${i}{name: "Ask"}, Hero${i}{name: "Embla", bag: ["oil"]}]
    print_line(told${i}(all))
    heal${i}(edit all[1], ${i})
`).join('') + `define main() -> number: ${Array.from({ length: n }, (_, i) => `turn${i}()`).join(' + ')}\n`;

export function grows(orbs) {
  const wrong = [], orion = newOrion({ base: counted('base.wasm'), compiler: counted('compiler.wasm'), orbs, orionHost, OrionExit });
  const compiled = (source) => { const it = orion.compile(source); if (!it.ll) throw new Error(it.said); return [it.ll, done()]; };
  const held = (what, one, two) => {
    if (process.env.TELLS) console.log(`  ${(two / one).toFixed(2)}  ${what} (${one} instructions)`);
    if (two > one * MOST) wrong.push(`${what}: twice as much takes ${(two / one).toFixed(1)} times as long`);
  };
  held('the compiler', ...[40, 80].map((n) => compiled(large(n))[1]));
  for (const [what, it] of Object.entries(programs)) {
    held(what, ...[4000, 8000].map((n) => {
      const made = orion.make(compiled(program(it, n))[0]);
      const code = orion.run(made, () => {});
      if (code !== 0) throw new Error(`${what} ends with ${code}`);
      return done();
    }));
  }
  return wrong;
}
if (process.argv[1] === import.meta.filename) {
  const { orbSource } = await import('./orb_source.mjs');
  const wrong = grows(Object.fromEntries(['core', 'iter', 'text'].map((orb) => [orb, orbSource(path.resolve(import.meta.dirname, '../orbs', orb))])));
  for (const it of wrong) console.log(`  FAIL ${it}`);
  process.exit(wrong.length ? 1 : 0);
}
