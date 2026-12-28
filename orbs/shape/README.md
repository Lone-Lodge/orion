# shape

What a drawn line can become: something to walk along, to fill, to raise or to sweep a
profile along.

```orion
s = spline(tidy_line(drawn, 0.3), 0.5)
here = spline_at(s, 12)
road = sweep([vec2(1.2, 0), vec2(-1.2, 0)], s)
tower = lathe([vec2(2, 0), vec2(1.7, 6), vec2(0, 9)], 24)
```

| | |
|---|---|
| lines | `tidy_line` `is_ring` |
| splines | `spline` `straight` `spline_length` `spline_at` `spline_near` `crossings` |
| outlines, seen from above | `area_above` `is_inside` `fill` |
| meshes | `new_mesh` `box_mesh` `wedge_mesh` `stone_mesh` `rock_mesh` `flag_mesh` `lathe` `raise` `sweep` `place_mesh` `join_mesh` `mesh_met` `SurfaceHit` |
| turns | `round_at` `part_turn` `facing` |

- **A line is a list of `Vec3`**, and a ring when it ends where it began. There is
  nothing more to it: a hand, a file or a program can make one.
- **`tidy_line` first, `spline` then.** The first takes away the trembling and leaves the
  few places that matter, the second is soft through every one of them, without loops
  however unevenly they lie.
- **A mesh goes to a graphics card as it is**: a `Corner` is 32 bytes (place, facing,
  place in a picture) and a `Face` three whole numbers of 32 bits, counter-clockwise from
  the front. Edges are sharp; `lathe` is soft around and `sweep` soft along.
- **The same answer everywhere.** Turns come from `round_at`, which counts in parts of a
  whole turn and never asks the machine for a sine, so a page and a server agree on
  every bit.
- **An outline may bend inwards but not cross itself**, and has no holes.
