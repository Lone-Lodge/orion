# sculpt

Forms that melt together: say where the lumps are, and get one smooth mesh. For heads, bodies, stones,
puppets and whatever else has no edges.

```orion
use sculpt

lumps = [
    lump_ball(vec3(0, 0, 0), vec3(0.2, 0.2, 0.3), 0.05),
    lump_rod(vec3(0.1, 0, 0.1), vec3(0.1, -0.4, 0.1), 0.04, 0.03, 0.04, twice: true),
    hollow(lump_ball(vec3(0, 0.1, 0.3), vec3(0.05, 0.05, 0.05), 0.01))]
mesh = skin_of(lumps, vec3(-0.3, -0.5, -0.4), vec3(0.3, 0.3, 0.4), 0.01)
```

- **`lump_ball(at, size, soft)`** is a ball or an egg, and **`lump_rod(a, b, wide_a, wide_b, soft)`** goes from one
  place to another, thicker at one end if you like. `soft` is within how many metres it melts into the others.
- **`twice: true`** puts one on each side, mirrored in x: an ear, an arm, a leg.
- **`hollow(lump)`** is cut out of what stands before it in the list. The order counts for these only.
- **`skin_of(lumps, low, high, cell)`** makes the mesh inside the box from `low` to `high`, with corners `cell` metres
  apart and normals from the form itself. The box should hold all of it, or it is open where it leaves.
- **`skin_where(outside, low, high, cell)`** makes the mesh of any form that a function describes, by saying how many metres
  outside of it a place is. The car in `examples/opal` is made so.
- **`outside_of(lumps, x, y, z)`** is about how many metres outside a place is, and below 0 inside.

Only the blocks that the surface goes through are worked out, and only by the lumps near them: a head of 56,000
corners and some fifty lumps takes 0.9 s, and 7,000 corners 0.1 s. The answer is the same on every machine.

For a form that breaks and moves, see [`fracture`](../fracture). For ground, see [`terrain`](../terrain).
