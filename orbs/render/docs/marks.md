# marks

What is left on surfaces: bullet holes, blood, paint, mud, moss, soot and cracks. A mark is a place, a way and how it
looks. [`render`](render.md) puts it on all that is there, ground, walls, trees and houses, without any of them
knowing.

```orion
use render

choose ray(bodies, space, world, from, way, 100):
    some(hit) then leave(edit r.marks, bullet_hole(hit.at, hit.normal))
    none then _ = 0
r.marks = append(r.marks, moss(corner, vec3(0, 1, 0), 0.6, much: how_old))
```

- **Ready to use**: `bullet_hole`, `splash_mark` (blood, or any paint), `water`, `dust`, `mud`, `moss`, `soot` and `cracks`. Each is a `SurfaceMark` like
  any other, so change what you like: `SurfaceMark{..mud(at, facing), paint: vec3(0.8, 0.85, 0.9), rough: 0.4}` is slush.
- **Nothing is painted beforehand.** The shape is reckoned out for each pixel, so it is as sharp close by as you go,
  no two are alike, and one weighs 84 bytes on the card.
- **They have height.** Light falls into a crack and on the rim of a hole, and wet blood shines where the wall does not.
- **One sees through them.** `clear` says how much light goes through: thin blood stains the stone, thick blood hides it,
  and steel under it is red steel. What is wet shines on its own above what is under, and stone that drinks it goes darker.
- **They wash off.** `wash_marks(edit marks, at, 0.4, 0.05)` takes a little of all that lies near, for a hose or for rain.
- **They grow.** `much` goes from 0 to 1 and the mark spreads from its middle. Only its looks are sent to the card
  then, so hundreds may grow at once.
- **They can go with what moves.** `as_held` turns a mark into one of the car's own, and `mark_carried` puts it where the
  car is now: `r.marks = lying + (loop m in on_car: collect mark_carried(m, car.at, car.turned))`.
- **The last one lies on top.** `leave` keeps the newest 600 unless told otherwise.
- **They are in the light too**: a wall full of moss throws green light on the floor.

| | |
|---|---|
| a mark | `SurfaceMark` `mark` `splash_mark` `water` `dust` `mud` `moss` `soot` `cracks` `bullet_hole`, or by name `mark_named` `mark_names` |
| the list of them | `leave` `wash_marks` `marks_within` `as_held` `mark_carried` |
| on the card | `lay_marks` `mark_records` `same_marks` `lie_as_before` |
| in a shader | `Trace` `worn_at` `marks_from`; most looks only need `with_marks` in `render` |

## What it does not do

- Follow something that bends, as a body or a flag. What moves without bending takes its marks along with `mark_carried`.
- Stay off somebody who walks through it. It reaches only as far out as `deep`, so a shoe may be coloured by the mud it
  stands in, and nothing above it. Faces and other skin made with `lit_skin` never take marks.
- Change the outline of a thing: a hole is a hole in the light, and not in the wall. For that there is
  [`fracture`](../../physics/docs/fracture.md).
