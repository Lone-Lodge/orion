// Names that several orbs share, each as every kind of thing: what a file writes is its own, or what it sees.
// Every pair of kinds has a name of its own, so that one program tries them all.
import { mkdirSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { join } from 'node:path'

const [root, work] = process.argv.slice(2)
const orbs = join(work, 'orbs')

// What a file makes of a name `N` of its own; `run_N` answers 5. `N` alone is the name, `_N` ends all others.
const own = {
  value: 'N = 5\npublic define run_N() -> number: N\n',
  'value of a value': 'N = 5\ntwice_N = N * 2\npublic define run_N() -> number: twice_N - N\n',
  'text value': 'N = "abcde"\npublic define run_N() -> number: length(N)\n',
  'list value': 'N = [5, 6]\npublic define run_N() -> number: N[0]\n',
  'remembered value': 'edit N = 4\npublic define run_N() -> number:\n    N += 1\n    N\n',
  parameter: 'define f_N(N: number) -> number: N + 1\npublic define run_N() -> number: f_N(4)\n',
  'parameter said by name': 'define f_N(a: number, N = 4) -> number: a + N\npublic define run_N() -> number: f_N(1, N: 4)\n',
  local: 'public define run_N() -> number:\n    edit N = 4\n    N += 1\n    N\n',
  'local function': 'public define run_N() -> number:\n    N = (n: number) -> number: n + 1\n    N(4)\n',
  'function handed in': 'define f_N(N: function(number) -> number) -> number: N(4)\npublic define run_N() -> number: f_N((n: number) -> number: n + 1)\n',
  'name in a loop': 'public define run_N() -> number:\n    edit s = 0\n    loop N in [2, 3]: s += N\n    s\n',
  'number of a turn': 'public define run_N() -> number:\n    edit s = 0\n    loop N, v in [2, 2]: s += N + v\n    s\n',
  'lambda parameter': 'public define run_N() -> number:\n    f = (N: number) -> number: N + 2\n    f(3)\n',
  'seen in a lambda': 'public define run_N() -> number:\n    N = 3\n    f = (n: number) -> number: n + N\n    f(2)\n',
  field: 'type Box_N: N: number\npublic define run_N() -> number:\n    edit b = Box_N{N: 4}\n    b.N += 1\n    b.N\n',
  'field by its name alone': 'type Box_N: N: number\npublic define run_N() -> number:\n    N = 5\n    b = Box_N{N}\n    b.N\n',
  'field with a function': 'type Box_N: N: function(number) -> number\npublic define run_N() -> number:\n    b = Box_N{N: (n: number) -> number: n + 1}\n    b.N(4)\n',
  choice: 'type Kind_N: N, other_N\ndefine w_N(k: Kind_N) -> number:\n    choose k:\n        N then 5\n        other_N then 6\npublic define run_N() -> number: w_N(N)\n',
  'choice that holds': 'type Kind_N: N(n: number), other_N\ndefine w_N(k: Kind_N) -> number:\n    choose k:\n        N(n) then n\n        other_N then 6\npublic define run_N() -> number: w_N(N(5))\n',
  'what a choice holds': 'type Kind_N: one_N(n: number), other_N\ndefine w_N(k: Kind_N) -> number:\n    choose k:\n        one_N(N) then N\n        other_N then 6\npublic define run_N() -> number: w_N(one_N(5))\n',
  function: 'define N(n: number) -> number: n + 1\npublic define run_N() -> number: N(4)\n',
  'function handed on': 'define N(n: number) -> number: n + 1\ndefine f_N(g: function(number) -> number) -> number: g(4)\npublic define run_N() -> number: f_N(N)\n',
  type: 'type N: n: number\npublic define run_N() -> number:\n    p = N{n: 5}\n    p.n\n',
}

// What an orb gives, and how one that uses it writes that. `O` is the orb.
const given = {
  value: ['public N = 5\n', 'N'],
  'text value': ['public N = "abcde"\n', 'length(N)'],
  'value with its orb': ['public N = 5\n', 'O.N'],
  function: ['public define N(n: number) -> number: n + 1\n', 'N(4)'],
  'function with its orb': ['public define N(n: number) -> number: n + 1\n', 'O.N(4)'],
  'function handed on': ['public define N(n: number) -> number: n + 1\npublic define f_N(g: function(number) -> number) -> number: g(4)\n', 'f_N(N)'],
  type: ['public type N: n: number\npublic define w_N(p: N) -> number: p.n\n', 'w_N(N{n: 5})'],
  choice: ['public type Kind_N: N, other_N\npublic define w_N(k: Kind_N) -> number:\n    choose k:\n        N then 5\n        other_N then 6\n', 'w_N(N)'],
  'choice that holds': ['public type Kind_N: N(n: number), other_N\npublic define w_N(k: Kind_N) -> number:\n    choose k:\n        N(n) then n\n        other_N then 6\n', 'w_N(N(5))'],
}

// What others have by the same name.
const others = {
  'a function': 'public define N() -> number: 90\n',
  'a function of one': 'public define N(n: number) -> number: n + 90\n',
  'a value': 'public N = 90\n',
  'a type': 'public type N: n: number, m: number\n',
  'a choice': 'public type Sort_N: N, not_N\n',
  'a choice that holds': 'public type Sort_N: not_N, N(n: number)\n',
  'a field': 'public type Crate_N: q: number, N: text\n',
}

const files = {}
const write = (orb, text) => { files[orb] = (files[orb] ?? '') + text }
const put = (text, name, orb = '') => text.replaceAll(/\bN\b/g, name).replaceAll(/_N\b/g, `_${name}`).replaceAll(/\bO\b/g, orb)
const asks = []
let main = ''
for (const [orb, uses] of [['mine', 'near'], ['user', 'giver'], ['go_between', 'far_one'], ['go_between', 'far_two']]) write(orb, `use ${uses}\n`)
for (const orb of ['near', 'third', 'giver', 'stranger_one', 'stranger_two', 'far_one', 'far_two', 'giver_two']) write(orb, `public define seen_${orb}() -> number: 0\n`)

for (const [there, theirs] of Object.entries(others)) {
  for (const twice of [true, false]) {
    for (const [here, text] of Object.entries(own)) {
      const name = `n${asks.length}`
      write('mine', put(text, name))
      write('near', put(theirs, name))
      if (twice) write('third', put(theirs, name))
      asks.push([`run_${name}()`, `${here} of its own, ${there} in ${twice ? 'two orbs, one of them' : 'an orb'} that it uses`])
    }
    for (const [here, [text, read]] of Object.entries(given)) {
      for (const [who, orb, one, two] of [['an orb', 'giver', 'stranger_one', 'stranger_two'], ['the program', 'giver_two', 'far_one', 'far_two']]) {
        const name = `n${asks.length}`
        write(orb, put(text, name))
        write(one, put(theirs, name))
        if (twice) write(two, put(theirs, name))
        const reads = `define run_${name}() -> number: ${put(read, name, orb)}\n`
        if (who === 'an orb') write('user', `public ${reads}`)
        else main += reads
        asks.push([`run_${name}()`, `${here} of an orb that ${who} uses, ${there} in ${twice ? 'two others' : 'another'}`])
      }
    }
  }
}
write('go_between', 'public define far() -> number: seen_far_one() + seen_far_two()\n')
write('mine', 'public define near_too() -> number: seen_near()\n')

for (const [orb, text] of Object.entries(files)) {
  mkdirSync(join(orbs, orb), { recursive: true })
  writeFileSync(join(orbs, orb, 'lib.or'), text)
}
const uses = ['mine', 'third', 'user', 'giver_two', 'stranger_one', 'stranger_two', 'go_between'].map(orb => `use ${orb}\n`).join('')
const says = asks.map(([ask], at) => `    print_line("${at} {${ask}}")\n`).join('')
writeFileSync(join(work, 'main.or'), `${uses}${main}define main():\n    _ = far() + near_too() + seen_third() + seen_stranger_one() + seen_stranger_two()\n${says}`)

writeFileSync(join(work, 'Orbit.toml'), `[package]\nname = "same_name"\nversion = "0.0.1"\n\n[orbs]\n${Object.keys(files).map(orb => `${orb} = "path:orbs/${orb}"\n`).join('')}`)

const said = spawnSync(join(root, 'dist/orbit.exe'), ['run', 'main.or'], { cwd: work, encoding: 'utf8', maxBuffer: 1 << 28 })
const out = said.stdout + said.stderr
const wrong = []
for (const line of out.split('\n').filter(line => line.includes(' ERROR at '))) {
  const at = /\bn(\d+)\b/.exec(line)
  wrong.push(`${at ? asks[at[1]][1] : 'refused'}\n        ${line.trim()}`)
}
const answers = new Map([...out.matchAll(/^(\d+) (-?\d+)\r?$/gm)].map(([, at, answer]) => [Number(at), answer]))
if (wrong.length === 0 && answers.size === 0) wrong.push(out.slice(-2000))
else if (wrong.length === 0) asks.forEach(([, what], at) => { if (answers.get(at) !== '5') wrong.push(`${what}: ${answers.get(at) ?? 'nothing'} and not 5`) })
for (const line of wrong.slice(0, 12)) console.log(`  FAIL  ${line.slice(0, 400)}`)
console.log(wrong.length ? `same name: ${wrong.length} of ${asks.length} are wrong` : `same name: ${asks.length} of ${asks.length} mean what is written`)
process.exit(wrong.length ? 1 : 0)
