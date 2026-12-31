# pile

Things that stand on one another and beside one another: what carries what, which sides are free, what hangs in the air.
It knows nothing of houses. A `Bulk` is only a place that somebody takes up, a storey, a crate, a rock or a shelf, and what
it looks like you say yourself by what is told here.

```orion
use physics

define flat_ground(_at: Vec3) -> f32: 0

define main():
    # Two crates, the upper one a little to the side.
    all = piled([bulk(1, vec3(0, 0, 0), vec3(4, 3, 4)), bulk(2, vec3(1.5, 0, 0), vec3(4, 2, 4))])
    print_line("the upper stands at {all[1].at.y}")
    loop s in stilts(all, 1, flat_ground): print_line("a post of {s.long} m under {s.at}")
    # Where somebody could fall from the lower: along its front edge, up to the upper crate.
    loop free in free_along(all, 0, vec3(-2, 3.5, 1.9), vec3(2, 3.5, 1.9)): print_line("a rail from {free.x} to {free.y}")
```

- **`piled`** lets each stand on the highest of those before it that is under its middle, or else where it says itself. Take
  away the lowest and the rest come down; lift the ground under it and they come up.
- **`free_along`** says what of a line no other holds. It gives rails along an edge, tiles along a roof, or a wall that needs
  a window.
- **`stilts`** says where something hangs out over nothing, and how far down it is.
- **`riders`** are all that come along when one is moved.
- **`places_beside`** are places to snap to, for `points` of a `Snap` in [`craft`](../../building/docs/craft.md).
- **`bulk_met`** is where a look meets it, roof and all.

| | |
|---|---|
| one | `Bulk` `bulk` `bulk_top` `bulk_top_at` `is_over` `is_within` `lies_over` `bulk_met` |
| together | `piled` `bulk_carried_by` `riders` `free_along` `places_beside` |
| in the air | `Stilt` `stilts` |

The kit [`town`](../../../kits/town) puts houses on houses with it.

- Each stands level. For things that lean, fall and slide there is [`physics`](physics.md).
- It goes through all of them for each question: made for the hundred that are near, not for a whole town at once.
