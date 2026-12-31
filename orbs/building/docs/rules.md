# rules

Draw a line, and rules of your own build what stands along it. Also while the game runs.

```orion
define fence(p: BuildPart) -> list of BuildPart:
    loop b in bays(p, "post", 1.5):
        collect shown(cut(b, "post", vec3(0, 0, 0), vec3(0.15, b.size.y, 0.15)), Form.block, vec3(0.4, 0.3, 0.2))

define my_rules(_site: Site) -> list of Rule: [Rule{kind: "fence", makes: fence}]

edit lines = [drawn(1, "fence", [vec3(-20, 0, 0), vec3(20, 0, 0)], 1.2, 0.2)]
edit built = build(lines, ground, my_rules)
posts = pieces(built, Form.block)

lines[0] = pull(lines[0], vec3(20, 0, 0), vec3(25, 0, 6), 8)
_ = rebuild(edit built, lines, ground, my_rules)
```

`ground` is a function that answers how high the ground is. The kit [`town`](../../../kits/town) has rules
for walls, houses and roads.

## A rule of your own

Everything is a `BuildPart`: a box with a kind. A rule takes a part of one kind and says which
parts it becomes. A part whose kind has no rule is finished and is seen.

- **The rule works as if the line were straight.** x is along it, y up and z across; what
  is finished is bent to the line and follows it.
- **`cut` counts from the lowest, leftmost, hindmost corner** of the part, in lengths of
  the world. `bays` divides along x and `floors` upwards, in as many as fit.
- **`dice(p, n)` is chance that is the same every time.** Give parts made in a loop their
  own with `numbered(q, k)`; `bays` and `floors` have done so. A wall that is pulled
  longer keeps every stone it had, since a stone goes by its number and not its place.
- `with_rule` with a kind that is there puts yours in its place: other windows, another roof.

## What belongs to one line only

Two lines of the same kind need not look the same. Each `Line` carries what somebody has chosen for it, and a rule asks:

- **`bare(line)`** is only walls and roof: its rules leave windows, doors and chimneys to `fit`. A rule asks `is_bare(line)`.
- **`styled(line, "roof", "slate")`** gives a part of it a look of its own, and `line_look(line, "roof", "red")` reads it.
  `in_style_of(line, other)` copies all of them from another line.
- **`line_shaped(line, "roof", 1.2)`** says how much there is of something, and `shape_of(line, "roof", 0.6)` reads it. A `Handle`
  is a sign for a hand to pull that with: where it is, which way it goes, and how much a metre gives (`by_handle`).
- **`fit(line, "window", at, wide, ground)`** puts something on it by hand, and `unfit` takes away what is there. It is kept
  where it was put when the line is pulled or moved: `fitting_place` says where that is now.
- **A fitting of the kind `"gone"` is a bite.** What was built there is left out, whatever the rules are, and so is what
  would have hung in the air above it. What is left is a ruin.
- **`carry_line(line, Carry{..})`** moves and turns a line with all that is on it. `copied(lines, ids, ..)` gives copies of
  several, which keep their chance and so look just like those they came from.
- **`lift`** holds a line above what it stands on, or under it, and `seed` is where its chance begins.

## What there is to build on

| | |
|---|---|
| lines | `drawn` `tidy_draw` `pull` `carry_line` `carried` `copied` `line_near` |
| one line's own | `styled` `line_look` `bare` `is_bare` `line_shaped` `shape_of` `Handle` `handle_on` `by_handle` `in_style_of` `fit` `unfit` `fitting_place` |
| build | `build` `rebuild` `rebuild_held` `rebuild_some` `rebuild_near` `pieces` `swung` `form_mesh` `why` |
| build on another core | `to_rebuild` `built_of` `with_built` |
| rules | `with_rule` `grow_rules` |
| pens | `Pen` `PenWay` `pen` `pen_on` `line_with` |
| for a rule | `new_part` `cut` `bays` `floors` `shown` `dice` `tint` `numbered` `fitted` `bend` |
| what a `Site` knows | `site_of` `level_at` `corners_of` `spline_of` `bounds_of` |

- **Only the lines are worth saving.** The same lines give the same stones, bit for bit,
  on every machine and in a page. Keep the lists of lines there have been, and time can
  be turned back.
- **`rebuild` builds what has changed and what is near it**, and leaves the rest.
- **`rebuild_held` is for what a hand pulls**: that is built in every picture, and what stands near it a line at a time.
- **`rebuild_some` does the same a few lines at a time**, so that no step of a game takes
  long, however many a new wall crosses.
- **`to_rebuild`, `built_of` and `with_built` are the three parts of `rebuild`**: what is to be built again, the building
  itself, and putting it in. `built_of` takes nearly all the time, so let another core do it (`aside(..)`) while a hand pulls.
- **`rebuild_near` is for more than one can see all of**: what is near the eye is made finely, a few
  lines at a time, and the rest by plainer rules of yours. `minds` says whom a plain line cares about.
- **A `ShownPart` is thirteen numbers of 32 bits** (place, turn, size, colour): draw each form
  once with all its pieces. It is also the box that something heavy would hit.
- **Ask why something is there**: `why(built[0], i)` says
  `post < fence < line 1`.
- **A `stiff` line is straight between its corners** and is pulled in one piece; others are soft.
