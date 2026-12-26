# clay

Rock to shape by hand: pull it out, dig in it, smooth it, and build on it. With overhangs, arches
and cliffs that float in the air, and only what is touched is made again.

```orion
edit c = new_clay(0.9)
knead(edit c, stroke(ClayAct.cliff, [vec3(0, 0, 0)], 30))
knead(edit c, stroke(ClayAct.pull, [vec3(20, -4, 0), vec3(34, 6, 0)], 6))

edit s = new_skin()
if skin_over(edit s, c): show(s.tiles, s.new, s.gone)
```

| stroke | |
|---|---|
| `cliff` | a floating cliff with its flat top in the first place, `wide` to each side |
| `pull` | rock drawn out along the stroke, thinner towards its end; bent down again it is an arch |
| `heap` | rock laid along the stroke |
| `dig` | rock taken away |
| `smooth` | worn down towards what is usual around it |
| `level` | flat, at the height of the first place |

- **Only the strokes are worth saving.** `c.strokes` is all of it, and `kneaded(strokes, cell)` gives the
  same rock again, on every machine and in a page.
- **Strokes are in metres and not in cells**, so the same ones can be laid in a coarser net for somebody
  who is far away. From one cliff to a whole land it is the same strokes.
- **A `Clay` is a value.** Keep the one from before, and that is undo; the cubes that are the same are shared. A
  hand that is still pulling starts from it over and over, and `go_on` adds to a dig, a heap or a smoothing.
- **It is rough by itself** on the sides and below, and nearly even on top, where somebody is to build.

## To see it

`skin_over` makes a mesh for each cube of the net that has changed, with a colour for each corner:
grass on what is flat and layers of rock under it. `new` are the tiles to draw anew, and `gone` those
in the list before that are not there any more: [`patchwork`](../patchwork) sews and rips them.
`grows` are places on top where a tree or a flower may stand, each with a chance of its own that stays the same.

## To build on it

```orion
floor = new_floor(c, vec3(0, 0, 0), 30)
lines = castle_lines(ring, (p: Vec3) -> truth: is_floor(floor, p))
castle = build(lines, on_floor(floor), castle_rules)
```

A rock may have many storeys over each other. `new_floor` follows one of them outwards from a place on it, and
[`rules`](../rules) and [`plan`](../../kits/plan) build there as on any ground.

| | |
|---|---|
| shape | `new_clay` `stroke` `knead` `go_on` `kneaded` |
| to see | `new_skin` `skin_over` |
| to use | `rock_in` `top_under` `touched` `new_floor` `on_floor` `is_floor` |

## What it does not do

- A coarser net has the same large form, but its small lumps are not the same.
- Rock that is cut off from the rest stays where it is in the air.
- [`terrain`](../terrain) is not made of it: ground for a whole land is still one height in each place.
- `physics` is not told of it by itself. Give it the `walls` of the tiles as `land`.

`examples/cliff` is a place to shape. Its first cliffs are 480 cubes and 63,000 faces and take some 60 ms on
four cores; a pull follows the hand in about 7 ms there, and in some 45 ms with drawing in a page, that has one core.
