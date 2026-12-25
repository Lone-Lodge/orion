# cave

Draw a line on the ground, and there is a cave under it: a mouth between boulders, tunnels,
halls with dripstone and crystals that shine, pools, and small tunnels aside. A line right
through a mountain comes out on the other side.

```orion
ground = ground_of(land)
caves = [new_cave(tunnel_from(1, line), ground)]
edit d = new_dug()

# In each picture: at most eight new cubes, and true when there are others to draw.
if dig(edit d, caves, ground, colour, eye, 8): show_walls(d.tiles)
```

`ground` answers how high the ground is, and `colour` what it looks like, for the rim of the
mouth. Any function will do; with [`terrain`](../terrain) they are `ground_of(land)` and
`(p: Vec3) -> Vec3: paint_of(land, p, 1)`.

- **Only the line is worth saving.** The same line in the same ground gives the same cave,
  on every machine and in a page.
- **It finds its own way down**, never steeper than one can walk, until there is rock enough
  over it. In a hillside it goes straight in.
- **Only cubes that have changed are dug again**, and `tiles` are not changed until all of
  the next ones are ready, so there is never a hole.

## Drawing it

- A tile's `walls` are a mesh with a colour for each corner in `paints`. A corner's `on.x`
  is how much daylight gets there, from 0 to 1: no light from the sky gets in by itself.
- The ground has to be open at the mouth. `open_ground(caves, tile.ground, tile.step)` is the
  faces that are left, and `grown_over(caves, foot)` says whether a plant may stand there.
- `cave.things` are what stands and hangs there, each to be drawn with `spike_mesh`,
  `crystal_mesh`, `shroom_mesh` or `boulder_mesh`. `cave.lights` shine, and `cave.pools` are
  round surfaces of water: x, y and z of the middle, and how far out.

## Walking in it

```orion
at = keep_off(caves, ground, add(at, step), 0.9)      # out of the walls
y = floor_under(caves, ground, at)                    # on the floor, or on the ground
```

`rock_at` is more than 0 in the rock and less in the air, so it can also tell whether there
is room for a head, or stop somebody's look.

| | |
|---|---|
| cave | `new_cave` `tunnel_from` |
| to see | `new_dug` `dig` `open_ground` `grown_over` `spike_mesh` `crystal_mesh` `shroom_mesh` `boulder_mesh` |
| to walk | `rock_at` `floor_under` `keep_off` |

## What it does not do

- `physics` is not told of the walls by itself. Give it `open_ground` and the `walls` of all tiles as `land`, as examples/island does; else what rolls in goes through the floor.
- Caves on top of one another from one line, and tunnels that go straight down.
- The hole in the ground is only cut in ground with a step of at most two metres: from far
  away one sees the rim of the mouth, but the ground lies over what is inside it.

A cave of 120 metres is some 45,000 faces and takes about 110 ms to dig on four cores.
