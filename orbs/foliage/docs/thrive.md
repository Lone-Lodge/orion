# thrive

What a place is like for what grows, and what comes up there by itself. Ground, water, walls and plants know nothing of
each other: they meet here. A river makes the wall beside it damp, a house has a shady side, and moss, ivy and flowers
each have a taste.

```orion
use building
use shape (SurfaceHit)
use foliage

# Ground to stand on, and nothing else.
define look(from: Vec3, way: Vec3) -> maybe SurfaceHit:
    if way.y > -0.001: return none
    far = from.y / (0 - way.y)
    some(SurfaceHit{at: add(from, scale(way, far)), facing: vec3(0, 1, 0), far: far, path: "ground"})

# Water runs along x.
define damp(at: Vec3) -> f32: max(0, 1 - abs(at.z) / 6)

define main():
    likes = (hit: SurfaceHit) -> f32: thrives(moss_taste(), nook_at(hit, look, damp(hit.at)))
    moss_there = come_up(vec3(-8, -1, -8), vec3(8, 3, 8), 0.5, 1, look, likes)
    print_line("{length(moss_there)} tufts, none further off than {far_off(moss_there)} m")

define far_off(all: list of Dab) -> f32:
    edit out: f32 = 0
    loop d in all: out = max(out, abs(d.at.z))
    out
```

- **`Nook`** is what a place is like, in four numbers from 0 to 1: `damp`, `shade`, `foot` (in a corner, or at the foot of
  something) and `flat`. `nook_at` finds the last three itself, by looking towards the sun through a day and round about.
  How damp it is the game says: `ground_at(land, at).damp` in [`terrain`](../../terrain/docs/terrain.md) knows the rivers and lakes.
- **`Taste`** is what something likes, in the same words. `thrives(taste, nook)` is how well it does there. There are
  `moss_taste`, `ivy_taste`, `sun_taste` and `stone_taste` to begin from; mushrooms are `Taste{..moss_taste(), flat: 1}`.
- **`come_up`** goes over all that lies between two corners, from above and from eight sides, and answers with a `Dab` for
  each place where something thrives. That is what a brush lays too (`dabs` in [`craft`](../../building/docs/craft.md)), so what is painted by
  hand and what comes by itself are drawn by the same lines of a game: a mark, a tuft, a stone.
- **Rock sticks out where it is steep.** `stone_taste` likes only ground that is too steep for earth, and `stones_of` makes
  the places into beds of rock, half in the bank, that stand up to a wall of large rocks where it is steepest. Draw them
  with `rock_mesh` in `shape`. Pull a hill steeper, and it becomes a cliff.
- **A brush of flowers** is `blooms_of(dabs, seed, damp)`: some round each dab, in drifts of one colour, taller and of other
  kinds by water, and thicker each time it goes over the same place.
- **It is the same each time**, and the same whatever the corners are. So go through a few metres in each step, and only
  those where something has changed: nothing else moves.
- For ivy hand `thrives` on: `grow_vine(ivy(), root, up, 1, look, likes)` in [`vine`](vine.md).

| | |
|---|---|
| what a place is like | `Nook` `nook_at` `usual_suns` |
| what likes it | `Taste` `thrives` `moss_taste` `ivy_taste` `sun_taste` `stone_taste` |
| what comes there | `come_up` `stones_of` `blooms_of` `edge_of` |

## What it costs

Nearly all is in `met`: some ten looks for each place that is met. Five metres by five round a house of the kit `town`
takes 15 ms, and 50 at worst. A look along the ground need not ask the ground: say so in `met`, for a long look over hills is dear.
