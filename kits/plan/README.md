# plan

One line becomes a whole town or a whole forest. Drag a ring and there is a town with a
wall, gates, streets, a square with a well and a church; drag it straight and it is a village
along its road. Also while the game runs.

```orion
edit p = new_plan(new_terrain(7, usual_nature(), plan_biomes()))
p = planned(p, [
    draw_plan(1, "river", [vec3(-72, 0, -128), vec3(4, 0, -18), vec3(62, 0, 28)]),
    draw_plan(2, "town", ring),
    draw_plan(3, "forest", [vec3(-190, 0, 0), vec3(-90, 0, 40)])
])
town = build(lines_to_build(p.land), ground_of(p.land), plan_rules(p))
```

- **A large line becomes many small ones** of the kinds that [`terrain`](../../orbs/terrain) and
  [`town`](../town) know: `p.small` has them all. So a street gets its bridge, a wall its
  gate and a house its door without anybody asking for it.
- **Only the large lines are worth saving.** The same ones give the same town, on every
  machine and in a page.
- **A town that grows keeps its houses.** What there is in a place goes by where it is in
  the world, not by how far the pen has come. The square may move.
- **What somebody has drawn comes first.** Houses stay off roads, rivers and other houses
  that are there, and a forest goes round a town.

| kind | |
|---|---|
| `"town"` | a ring is a town with a wall, a line a village along that road |
| `"forest"` | old trees, a path that winds through, and glades with a hut, a ring of stones or a pond |
| `"cave"` | is left alone: [`cave`](../../orbs/cave) digs it |
| any other | as in `draw_land` |

`castle_lines` is for a ring on any ground, also a rock of [`clay`](../../orbs/clay): a wall with towers and a gate, a
keep with turrets and houses in between, that keep to where there is something to stand on. A dot is a tower. Build
them with `castle_rules` `plain_castle_rules`.

`town_lines` and `forest_lines` answer with the small lines alone, for somebody who wants
to change them before they are built.

## All of it at once

Stone by stone a town is a hundred thousand pieces. `rebuild_near` in `rules` makes what is
near finely and the rest plainly:

```orion
_ = rebuild_near(edit built, lines_to_build(p.land), ground_of(p.land), plan_rules(p), plain_plan_rules(p), eye, 70, 3, town_minds)
```

| | |
|---|---|
| plan | `new_plan` `planned` `plan_biomes` |
| lines | `draw_plan` `town_lines` `forest_lines` `castle_lines` `field_lines` |
| rules | `plan_rules` `plain_plan_rules` `castle_rules` |

## What it does not do

- Streets do not follow the slope of a hill, and where it is too steep there are no houses.
- A wall goes straight through a river, without a grating.
- A path ends at a river: draw a road if there is to be a bridge.

Five lines with a town, a forest and a river take about 15 ms to plan. `examples/realm` is
a country to draw on. To draw it all, use [`country`](../country).
