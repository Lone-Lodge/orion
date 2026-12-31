# lockbox

Code that somebody else has written, run inside a game without being able to harm it: rules in a mod. It is written in a small Orion and read
as text while the game runs, so nothing is built.

```orion
lent = [Lent{name: "height_at", takes: 2}, Lent{name: "plant", takes: 3, tells: true}]
choose open_box(source, lent):
    error(why) then log_warn(why)                     # "line 3: nothing here is called `towre`"
    ok(read) then:
        edit box = read
        choose run_box(edit box, "when_built", [words("tower"), num(12), num(30)], answer):
            error(why) then log_warn(why)
            ok(run) then: loop wish in run.tells: do_it(wish)
```

```python
# in the mod: ivy round every third tower
edit towers = 0

define when_built(what, x, z):
    if what is not "tower": return none
    towers += 1
    if towers % 3 is 0:
        loop i in 0 until 8: plant("ivy", x + 4 * cos(i * 0.785), z + 4 * sin(i * 0.785))
```

- **It reaches only what the game lends.** There is no word in it for a file, the net, the clock, another program or the rest of the game. `Lent`
  says a name and how many values it takes, and nothing else can be called.
- **A question is answered at once, a wish waits.** What is lent with `tells: true` changes something. It is written down and comes in `run.tells`
  when all of the code has gone well, and the game does it or not. Look at each value there as at any from a stranger: `as_number` gives 0 for what
  is no number or without end.
- **It always comes to an end.** A run has `Fuel`: 20,000 steps, some ten milliseconds. A long text or list costs by its length, so memory has the
  same limit.
- **When something is wrong it has not been.** What it kept is as before, no wish is told, and the error says the line. A box that fails each time
  still costs its fuel each time: stop asking it after a few, and tell the player which mod it was.

## In a mod

```orion
rule_mods(edit mods, ModRules{version: 1, oldest: 1, opens: [open_folder("code", "Rules of your own", (t: text) -> text: err_msg(open_box(t, lent)))]})
loop f in good_files(edit mods, "code/"): choose open_box(f.bytes, lent): ...
```

Each mod gets boxes of its own, and one cannot see what another holds. [`mods`](mods.md) tells the player what is wrong with a file and leaves it out.

## What can be written

| | |
|---|---|
| `define f(a, b):` | a function; its last line is what it answers. Types may be written and are not read |
| `edit count = 0` outside a function | what is held from one run to the next |
| `x = 1`, `edit x = 1`, `x += 1`, `t.name = 1`, `xs[2] = 1` | names, and what is inside |
| `if` `else if` `else`, `if a then b else c` | |
| `loop:` `loop while a:` `loop i in 0 until 9 by 2:` `loop i in 1 to 9:` `loop v in xs:` `loop i, v in xs:` `loop k, v in t:` | with `break` and `continue` |
| `+ - * / // %`, `is`, `is not`, `< > <= >=`, `and or not` | `+` also puts texts and lists after each other |
| `1.5` `"{x} high"` `true` `none` `[1, 2]` `{"a": 1}` `x as text` `x as number` | |
| `length append part has map_keys get_or join split contains starts_with ends_with lower upper trim replace` | |
| `round floor ceil abs sqrt sin cos min max clamp` | |

All numbers are of one kind, whole up to 9,007,199,254,740,992. There are no types, choices, lambdas or `use`.

## What there is

| | |
|---|---|
| `open_box` `Lockbox` `Lent` | reads the code |
| `run_box` `BoxRun` `BoxTell` `Fuel` | runs one of its functions |
| `box_has` | does it have one with that name |
| `BoxValue` `as_number` `box_words` `as_truth` `as_list` `in_table` | what goes in and out |
