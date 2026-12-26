# sketch

A place as a short text that anybody can read, change and check: a person, an AI, or both
by turns. On top of [`plan`](../plan), [`terrain`](../../orbs/terrain) and [`rules`](../../orbs/rules).

```
seed = 3
hour = 17.7
wishes = [can_walk("village", "castle"), can_see("castle", "village")]

thing mountain:
    kind = "mountain"
    along = [(-150, 95), (-70, 120), (20, 105)]

thing village:
    kind = "village"
    at = (0, 20)

thing castle:
    kind = "castle"
    on = "mountain"

thing castle_road:
    kind = "road"
    between = ["village", "castle"]
```

```orion
s = try read_sketch(source)          # or the line and column of what is wrong
it = sketched(s)                     # where everything came to be
p = planned(new_plan(it.land), it.lines)
loop a in answers_of(it, p): print_line(in_a_sentence(a))
```

- **What is meant and not what is measured.** `at` is about there: a house looks for the
  nearest place that is dry, level and free. `near` and `on` place a thing by another, and a
  road between two finds its own way round lakes and up slopes, with a bridge where it has to.
- **The text says what is to be true.** Every wish is tried on what was built: ways are walked,
  looks are followed, and houses counted. A `NO` says where and why, so whoever wrote the
  text, an AI too, knows what to mend.
- **It can be built while it is written.** `so_far(source)` is what is finished of a text.
- **The text is the one truth.** `move_thing` moves a thing by changing its line, and leaves
  every other line and comment as it was.
- **The same text gives the same place**, on every machine and in a page, and a thing that is
  moved keeps the houses and stones it had.

| wish | |
|---|---|
| `can_walk("a", "b")` | dry-shod, not too steep, and through gates and not walls |
| `can_see("a", "b")` | from beside it, or from its tower, to the highest there is of the other |
| `is_above("a", "b")` | by more than two metres |
| `is_dry("a")` | none of it stands in water |
| `has_houses("a", 8)` | at least so many |

`sketch_guide()` is the whole language in one text, with every kind and field. Give it to an AI
together with what somebody asked for. `examples/told` does so, in a page.

| | |
|---|---|
| the text | `read_sketch` `so_far` `sketch_guide` `move_thing` |
| the place | `sketched` `land_of` |
| is it so | `answers_of` `in_a_sentence` |

## What it does not do

- Ways are found on a net of two metres: a crack that is narrower is shut. Doors are not
  opened, and one does not walk in caves or on the walls.
- Only forests and woods hide a view, not single trees.
- It keeps to 320 metres from the middle. Whatever says that it is more than 1000 metres off,
  or larger than that, is told in `faults` and drawn that far off.
- Things that are not of these kinds: draw them with rules of your own, as in `rules`.

A place of ten things takes about 80 ms to lay out and 50 ms to check on one core.
