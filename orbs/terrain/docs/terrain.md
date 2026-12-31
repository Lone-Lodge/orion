# terrain

Ground and biomes made from rules, as far as anybody walks. Drag a line and the ground
follows it: a river digs its bed and turns a desert green, a ridge comes up with snow on
top, a road crosses the river on a bridge. Also while the game runs.

```orion
edit land = with_lines(new_terrain(7), [
    draw_land(1, "ridge", [vec3(-150, 0, -150), vec3(40, 0, -200)]),
    draw_land(2, "river", spring_line(new_terrain(7), vec3(-70, 0, -130))),
    draw_land(3, "road", [vec3(-40, 0, 70), vec3(30, 0, -50)])
])
edit near = new_around(1000)

# In each picture: at most four new tiles, and true when there are others to draw.
if follow(edit near, land, eye, 4): show_tiles(near.tiles)
```

- **A number and the lines are all there is to save.** The same ones give the same
  ground, tree for tree, on every machine and in a page. Keep the lists of lines there
  have been, and time can be turned back.
- **Only what is near is made.** `near.tiles` cover all there is within so many metres,
  finely by the eye and coarsely far away. They are changed all at once when the next ones
  are ready, so there is never a hole, and only tiles that a changed line touches are made
  again.
- **The sea is at 0**, up is y, and one is a metre.

## Lines

`draw_land(id, kind, points)` gives a line the height and width its kind usually has. It
is a `Line` as in [`rules`](../../building/docs/rules.md), so one list holds the ground and what is built on it.

| kind | |
|---|---|
| `"river"` | runs from its higher end to its lower, never uphill, falls over cliffs and in steps down steep slopes, and ends in the water it meets |
| `"ridge"` | a mountain range; out at sea, an island |
| `"lift"` | a stroke of a hand: the ground comes up `high` metres, or goes down when that is less than 0 |
| `"even"` | a stroke that levels the ground to what it was where the stroke began |
| `"lake"` | water inside the line, held in where the ground falls away |
| `"shore"` | land on the left of the one who draws, sea on the right; a ring is an island |
| `"island"` | a ring with open sea `wide` metres out from it, and the land inside left as it was |
| `"sea"` | all inside the line is sea, so go along the coast and round out of sight |
| a biome's name | that is what grows inside the line |
| `"road"` `"house"` `"square"` | level ground under them, and a bridge where a road meets water. A path, narrower than 1.7 m, goes over shallow water on stones. A road and a square are paved in the ground itself: `ground_at(..).paved` is how far inside the edge a place is, less than 0 outside, `vista` draws the stones, and `land_rules` leaves out the parts "cobble". `styled(line, "paving", "dirt")` is a road of earth. Let grass end there: `high: clamp(0.03 - g.paved * 0.7, 0, 0.34)` |
| `"wall"` and any other | nothing grows there |

A river keeps its way when somebody draws a ridge across it: it cuts through.
`spring_line` finds the way water would take from a place to the nearest other water.

## Shaped by hand

`with_relief(land, r)` takes what a hand has drawn with [`relief`](relief.md) instead of the land it
had of its own, and fills in all that is too small to draw. Rivers find their way over it again.

## Walls, houses and bridges

```orion
town = build(lines_to_build(land), ground_of(land), land_rules(land, town_rules))
```

`rebuild` with the same three follows a change, also when it was the ground that changed.

## Something to stand on

A tile's heights are what `hills` in [`physics`](../../physics/docs/physics.md) takes:

```orion
tile = make_tile(land, LandPlace{coarse: 0, i: 0, k: 0})
shape = hills(edit g.space, tile.heights, tile.across, tile.step)
put(edit g.bodies, g.who, id, fixed(shape, tile.middle))
```

A space never lets go of ground it has been given, so make a new one with the same bodies
now and then.

## Drawing it

- `tile.ground` is a mesh with a colour for each corner in `tile.paints`. `tile.water` is
  the surface: `on` is which way it runs and how fast, and `tile.deep` how deep it is there.
- `sprouts(near.tiles, Sprout.fir)` is where they all stand, as a graphics card takes it,
  each to be drawn with `sprout_mesh(Sprout.fir)`.

## Biomes of your own

A `Biome` says in what climate it lies, what the ground looks like and what grows there.
Which one a place gets comes out of how warm and wet it is, colder high up and wetter by
fresh water, and they go over into one another.

```orion
moor = Biome{name: "moor", warm: 0.3, wet: 0.9, ground: vec3(0.3, 0.33, 0.2), patch: vec3(0.4, 0.3, 0.2), hilly: 0.3, grows: [BiomePlant{sprout: Sprout.tuft, often: 0.5, tall: 0.8, paint: vec3(0.5, 0.5, 0.25)}]}
land = new_terrain(7, Nature{..usual_nature(), high: 160, sea: 0.3}, append(usual_biomes(), moor))
```

| | |
|---|---|
| ground | `new_terrain` `usual_nature` `with_lines` `changed_places` `with_relief` `terrain_in` `ground_at` `high_at` `footing_at` `water_at` `seen_ground` `ground_of` `paint_of` |
| lines | `draw_land` `spring_line` `land_pens` |
| biomes | `usual_biomes` `biome_at` |
| near | `new_around` `follow` `make_tile` `tile_strip` `plants_on` `trees_over` `grove_over` `sprouts` `sprout_mesh` `crowns_of` `boughs_of` |
| building | `lines_to_build` `land_rules` `is_in_ground` `in_ground` `lines_seen` |

## What it does not do

- Caves and overhangs: there is one height in each place. [`cave`](cave.md) digs under it.
- Rivers of its own. It makes seas and mountains; rivers come from lines.
- Rain that wears the mountains down.
- From far away a narrow river is drawn wider than it is, and a wood with fewer trees.

A tile takes 2 to 4 ms on one core, and all there is within 900 metres about 140 ms on
four.
