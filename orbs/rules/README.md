# rules

Draw a line, and rules build the rest: a wall with towers, teeth and gates, a house with
wings, windows, a door and a roof of tiles, a cobbled road. Also while the game runs.

```orion
edit lines = [
    drawn(1, "wall", [vec3(-20, 0, 0), vec3(20, 0, 0)]),
    drawn(2, "road", [vec3(0, 0, -10), vec3(0, 0, 10)])
]
edit town = build(lines, ground, town_rules)
stones = pieces(town, Form.stone)

lines[0] = pull(lines[0], vec3(20, 0, 0), vec3(25, 0, 6), 8)
_ = rebuild(edit town, lines, ground, town_rules)
```

`ground` is a function that answers how high the ground is. `examples/town` is an island
to draw on, on its own and in a page.

## What the lines know about each other

- A wall has a tower in each end, in sharp corners and where it meets another wall, and
  two walls share the one where they meet.
- A road through a wall gets a gate, and the wall is raised if the gate needs it.
- A house gets a wing for each straight stretch. Its only door is where a road is
  nearest, and no window looks into a wall or another house.
- A wall that goes into a house stops there.
- A square has a well in the middle, and stalls where no road goes over it.
- Courses of stone are level however the ground slopes, and walls go down to it.

## A rule of your own

Everything is a `Part`: a box with a kind. A rule takes a part of one kind and says which
parts it becomes. A part whose kind has no rule is finished and is seen.

```orion
define fence(p: Part) -> list of Part:
    loop b in bays(p, "post", 1.5):
        collect shown(cut(b, "post", vec3(0, 0, 0), vec3(0.15, b.size.y, 0.15)), Form.block, vec3(0.4, 0.3, 0.2))

define my_rules(site: Site) -> list of Rule:
    with_rule(town_rules(site), "fence", fence)

town = build([drawn(3, "fence", line)], ground, my_rules)
```

- **The rule works as if the line were straight.** x is along it, y up and z across; what
  is finished is bent to the line and follows it.
- **`cut` counts from the lowest, leftmost, hindmost corner** of the part, in lengths of
  the world. `bays` divides along x and `floors` upwards, in as many as fit.
- **`dice(p, n)` is chance that is the same every time.** Give parts made in a loop their
  own with `numbered(q, k)`; `bays` and `floors` have done so. A wall that is pulled
  longer keeps every stone it had, since a stone goes by its number and not its place.
- `with_rule` with a kind that is there puts yours in its place: other windows, another roof.

## What there is to build on

| | |
|---|---|
| lines | `drawn` `tidy_draw` `pull` `line_near` |
| build | `build` `rebuild` `rebuild_some` `rebuild_near` `pieces` `form_mesh` `why` |
| rules | `town_rules` `plain_rules` `with_rule` `grow` |
| for a rule | `new_part` `cut` `bays` `floors` `shown` `dice` `tint` `numbered` |

- **Only the lines are worth saving.** The same lines give the same stones, bit for bit,
  on every machine and in a page. Keep the lists of lines there have been, and time can
  be turned back.
- **`rebuild` builds what has changed and what is near it**, and leaves the rest.
- **`rebuild_some` does the same a few lines at a time**, so that no step of a game takes
  long, however many a new wall crosses.
- **`rebuild_near` is for a whole town**: what is near the eye is made stone by stone, a few
  lines at a time, and the rest by `plain_rules` in a handful of parts each.
- **A `Shown` is thirteen numbers of 32 bits** (place, turn, size, colour): draw each form
  once with all its pieces. It is also the box that something heavy would hit.
- **Ask why something is there**: `why(town[0], i)` says
  `stone < tower ring < tower < wall < line 1`.
- Beside `"wall"`, `"house"` and `"road"` there are `"square"`, `"keep"`, a round tower by
  itself, and `"lantern"`. [`plan`](../plan) puts them together to a town.
- A house is not aware of a slope other than by its foundation, and roofs of wings go
  through one another rather than being joined.
