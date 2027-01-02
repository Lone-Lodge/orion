---
name: write-orion
description: Write or fix Orion (.or) code - programs, orbs, demos, smoke and negative tests. Use when adding or editing any .or file, or when the user says "write an orb", "add a test", "skriv ett orion-program", "ny orb", "lägg till ett test", "fixa .or-filen".
---

Orion looks like Python. Writing it from memory gives retired words, most
of which the compiler rejects, so look the form up: `docs/SYNTAX.sv.md` is one page, and
`dist/orbit.exe map <orb>` lists what an orb offers.

## Words that go wrong
| write | not |
|---|---|
| `define`, `public define` | `fn`, `def`, `pub` |
| `edit x = 0` for anything reassigned | `mut`, `let`, plain `x = 0` |
| `edit gold = 5` at the top of a file, for what it remembers; `town.gold = 7` from another file | `slot_set("gold", 5)`, `global` |
| `loop i in 0 until n by 2:`, `loop while a > 0:`, `loop (k, v) in pairs:`, `loop c in word:` | `for`, `while`, `range` |
| `choose x:` with `pattern then body`; `[first, ..rest] then` takes a list apart | `match`, `->`, `case` |
| `is`, `is not` | `==`, `!=` |
| `number`, `text`, `truth`, `table of T`, `list of T` | `int`, `float`, `str`, `bool`, `Map` |
| `some` / `none`, `ok` / `error` | `Some`, `None`, `Ok`, `Err` |
| `length(xs)`, `xs = append(xs, v)`, `part(s, a, b)` | `len`, `xs.push(v)`, `s[a:b]` |
| `if let some(v) = find(x): ..` | a `choose` with `none then _ = 0` |
| `1 to 9 then`, `(some(x), none) then`, `ball(r) \| box(r) then` | nested `if` |
| `type Hero: name: text, hp: number = 100`, `Hero{name}` | a function that fills in |
| `sorted(xs)`, `sort_by(xs, (a, b): a.hp < b.hp)` | `xs.sort()`, `key=` |
| `x as text`, `"{x}"` | `to_text(x)`, `str(x)` |

`/` is real division, `//` floors. The last expression is the return value.

## Steps
1. Find the nearest example: `tests/suite/tests/` has one program per feature.
2. `dist/orbit.exe map <words>` before writing a helper: there may be one. `use` is only needed when
   two orbs export the same name; `scene.Thing` says which at one place, when a file needs both.
3. Run it: `dist/orbit.exe run file.or; echo $?`.
4. Prove it:
   - **Smoke test**: `tests/suite/tests/test_<exit code>_<name>.or`, where `main`
     returns that code. `bash tools/test.sh <name>`
   - **Must not compile**: `tests/suite/negative/<name>.or`, line 1
     `# expect: <text the compiler prints>`. `bash tools/gates.sh negative`
   - **Function**: an `example f(2) is 4` line under its signature, and `define test_*` in the
     same file, with `require`, for what one line cannot show. Rather a rule than ten cases:
     `define test_pay(h: Hero, price: number): require pay(h, price).gold >= 0` is called with a hundred
     values that are made up, and the simplest that it falls for is told. `if` lets out what does not count.
     Run them: `orbit test`, or here `ONLY="<orb>" bash tools/orb_test.sh`
5. Docs are the remark above a function and its `example`: `orbit learn` and `orbit map` read them out of
   the code. Write no list of functions by hand, in a README or in a file's first lines.
6. Once, when it is done: `bash tools/gates.sh --touched`. Not the whole suite.

## A game
No `main`: components, events and systems (`docs/ENGINE.md`), the world in `scenes/*.scene`, and what is on the screen in `ui/*.ui`
(`orbs/ui/docs/ui.md` has every part and what it can have). No system `-> list of Part` for what a `.ui` file can say.

## Gotchas
- A parameter is written to only as `define f(edit xs: ...)`, called `f(edit xs)`.
- A function that takes an `edit` is a value: `f: function(edit World)`, called `f(edit w)`; written on the spot, `(edit w: World): w.n += 1`.
- `c.last = grow(edit c)` keeps what `grow` changed in `c`. `n = f(edit n)` and
  `g(n, f(edit n))` are refused: take the answer in a name first.
- Refused as forgotten: an answer nobody takes (`_ = f(x)` when it does not matter),
  a name or parameter never read (call it `_name`), a line that is only a value.
- `p.x = v`, `xs[i].x = v`, `m[a][b] += v` and `p.xs[i].at.x = v` write in place, at any
  depth, and need an `edit` name: `xs[0] = 3` on `xs = [1, 2]` is refused.
- A lambda's parameter gets its type from what it is handed to: `keep(words, (w): w is not "")`.
  Say the type where nothing tells it, as in `f = (w: text): w`.
- A sum past 64 bits stops the program. Hashes say `wrapped(h * 31 + c)`.
- What is sure to stop when it runs is refused when it is built: an item or key that
  is not there, a call that breaks a `require`. A test of the stop itself hands the
  value over as an argument.
- `u8`, `u32` … beside a `number` gives a `number`; beside a number written out it goes
  round at its own width. `edit d = b` for a `u8` `b` takes only what a `u8` holds: write
  `edit d: number = b`.
- `+` takes two numbers, two texts or two lists: `"{x}{y}"` for a mix. `"{x:.2}"` is two decimals,
  `"{x:>8}"` eight letters wide (`<` left, `^` middle), `"{m:02}"` zeros before.
- `is`, `"{x}"` and `has(xs, v)` work on lists, tables and your own types, by what is
  inside. A generic function is made anew for each type it is given.
- `proven define` is refused until the compiler sees that nothing in it can stop. The
  error names the fact that is missing: ask it with `if`, or `require` it first in the
  function and the caller must see to it.
- `ensure` is checked when its block is left, not where it stands. One the
  compiler can prove costs nothing when the program runs; one that is surely broken on a
  way out is refused.
- What comes out of `slot_get` or an untyped `table` is read as what you use it as, and
  the program stops, with the line, when it is something else. Items of a list out of one are believed.
- For a web page: `orbit web file.or`. A whole number reaches JavaScript as a BigInt.
- An exit code is a byte: keep the number in a test name under 256.
- A library orb may not `print_line`; use `log` (gate: `orb_console`).
- `bytes_of` copies each byte into eight. Read text with `byte_at` / `bytes_count`.
- A bare `table` refuses `t[k]`. Declare `table of T`; its keys are texts. Other keys are said: `table of Hero by HeroId`, `table of T by number`.
