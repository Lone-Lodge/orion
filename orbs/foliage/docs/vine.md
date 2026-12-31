# vine

A plant that finds its own way over whatever is there: up a wall, round its corner, over the top and down on the other
side, in under the eaves and out on the roof. It only asks what a look from a place along a way meets, so it climbs a rock,
a tree or a whole village alike.

```orion
use shape (SurfaceHit)
use foliage

define wall(from: Vec3, way: Vec3) -> maybe SurfaceHit:
    far = from.z / (0 - way.z)
    if way.z > -0.001 or far < 0: return none
    some(SurfaceHit{at: add(from, scale(way, far)), facing: vec3(0, 0, 1), far: far, path: "wall"})

define likes(hit: SurfaceHit) -> f32: if hit.path is "window" then 0 else 1

define main():
    v = grow_vine(ivy(), vec3(0, 0, 0), vec3(0, 0, 1), 7, wall, likes)
    print_line("{length(v.stems)} stems, {length(leaf_spots(v))} leaves")
    young = vine_so_far(v, 1.5)
    print_line("{length(leaf_spots(young))} of them when it was a metre and a half")
```

- **`met`** answers what a look meets: a `SurfaceHit` with the place, the way it faces and how far off, or none. `ray` of
  [`physics`](../../physics/docs/physics.md) and `seen_ground` of [`terrain`](../../terrain/docs/terrain.md) are what a game has already. Let it look a metre and
  a half, so that a root on the ground finds the wall beside it.
- **`likes`** is how well it likes a place, from 0 to 1, and that is where the rules go: 0 on glass and doors, a little on
  the ground, most in the shade or by water. Where it likes it less there are fewer stems, fewer leaves and shorter ones.
- **The same again**: the same root, seed and surroundings give the same plant. When a wall is moved, grow it anew.
- **It grows while one looks**: `vine_so_far(v, gone)` is the plant when it had come so far from its root.
- **It keeps its stems apart**, so that it covers a wall and does not lie in heaps.

To draw it: `stems_mesh` is one mesh for all the stems. `leaf_spots` says where each leaf is, how it is turned and how
large, for the copies of one model: `ivy_leaf`, or any leaf that is one metre long, has its tip along x and its front along y.

`Habit` is how a kind of plant grows; `ivy` and `creeper` are two to begin from: `Habit{..ivy(), long: 12, leaf: 0.18}`.

| | |
|---|---|
| how it grows | `Habit` `ivy` `creeper` |
| the plant | `grow_vine` `vine_so_far` `Vine` `VineHold` |
| to draw | `stems_mesh` `leaf_spots` `LeafSpot` `ivy_leaf` |

## What it costs

A plant of eight metres on a wall of 2,700 stones has about 1,600 places on its stems and 7,500 leaves, and takes some
20 ms to grow on one core, nearly all of it in `met`. Do it when something has changed, and not in each picture.

## What it does not do

- Hang free in the air, or climb what moves. It lies on what was there when it grew.
- Have leaves for afar. Give the copies an `until`, or draw a patch in their place.
