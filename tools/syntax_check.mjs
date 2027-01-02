// The pieces of code in docs/SYNTAX.sv.md, each read by the compiler: what stands there is what it takes.
//
//     node tools/syntax_check.mjs <root> <work>
//
// A piece is a part of a program. What it says at the edge that is no declaration is put in a `main`, and what it speaks
// of without saying what that is stands in GIVEN, under a few words of the piece.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { join } from 'node:path'

const [root, work] = process.argv.slice(2)
const GIVEN = {
  'define spawn(at: point': ['type point: x: number, y: number\ntype enemy: position: point, hp: number\norigin = point{x: 0, y: 0}\n', ''],
  'type BuyError': ['type Bag: gold: number\ndefine price(what: text) -> result number or BuyError: if what is "sword" then ok(5) else error(sold_out)\n', 'edit b = Bag{gold: 7}\n'],
  'letter = """': ['', 'name = "Ada"\nn = 3\n', 'print_line(letter)'],
  'type Game: who: World': ['use world\nuse math\n', 'dt: f32 = 0.1\nedit g = Game{who: new_world(), at: new_column(), speed: new_column()}\n'],
  'embed "lamp.config"': ['use math\ndefine hang(lamp: Lamp): print_line(lamp.model)\n', '', 'hang(lamp)'],
}
writeFileSync(join(work, 'lamp.config'), 'at = (0, 1, 2)\nmodel = "lamp"\nreach = 4\n')
const DECLARES = /^(define|public|type|use|external|effect|handle|proven|deterministic|component|system|event|singleton|rule) /

const page = readFileSync(join(root, 'docs/SYNTAX.sv.md'), 'utf8')
const pieces = [...page.matchAll(/```python\r?\n([\s\S]*?)```/g)]
let bad = 0
pieces.forEach((piece, at) => {
  const line = page.slice(0, piece.index).split('\n').length + 1
  const code = piece[1]
  const [before, first, last = ''] = Object.entries(GIVEN).find(([words]) => code.includes(words))?.[1] ?? ['', '']
  const parts = code.replaceAll('\r', '').split(/\n(?=\S)/).filter(part => part.trim())
  const said = parts.filter(part => DECLARES.test(part))
  const loose = parts.filter(part => !DECLARES.test(part))
  const main = (first + loose.join('\n') + '\n' + last).split('\n').map(row => row ? '    ' + row : row).join('\n')
  const whole = code.includes('define main(') ? '' : `\ndefine main():\n${main.trim() ? main : '    print_line("")'}\n`
  const file = join(work, `piece_${at}.or`)
  writeFileSync(file, before + said.join('\n') + '\n' + whole)
  const told = spawnSync(join(root, 'dist/orion.exe'), [file, join(work, 'piece.ll'), join(root, 'orbs'), '--quiet'], { encoding: 'utf8' })
  if (told.status === 0) return
  bad += 1
  console.log(`  FAIL  docs/SYNTAX.sv.md:${line}`)
  console.log((told.stdout + told.stderr).split('\n').filter(row => row.includes('ERROR')).slice(0, 4).map(row => '        ' + row.slice(0, 200)).join('\n'))
})
if (pieces.length < 10) { bad += 1; console.log(`  FAIL  only ${pieces.length} pieces found in docs/SYNTAX.sv.md`) }
console.log(bad ? `syntax: ${bad} of ${pieces.length} pieces are not taken` : `syntax: ${pieces.length} pieces, all taken`)
process.exit(bad ? 1 : 0)
