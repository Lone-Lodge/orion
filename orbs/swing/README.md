# swing

What hangs, waves and sways in the plane: capes, scarves, hair, tails, flags, branches. It is a line of eight points that is held at one end.

```orion
edit cape = new_swing(vec2(0, 2), vec2(0, 1))

# for each step: where it is held, and where its other end would be if nothing moved it
swing_on(edit cape, neck, below, Swinging{stiff: 0.04, heavy: 1, light: 0.8}, plane_breeze(neck, clock), 1 / 60)
```

[`flat`](../flat/README.md) draws a picture along it: `bent_along(sprite, cape.points, at_top)`. In a game of components it is only `bends = (held: at_top)` on a
thing in the scene.

| | |
|---|---|
| `stiff` | how much it keeps its shape: 0 is cloth, 0.3 a branch, 1 a board |
| `heavy` | how much of the weight it feels |
| `light` | how much of the wind |

- **It keeps its length**, and the first piece of it is held as well, so the rod of a flag does not turn.
- **What is somewhere else at once is not thrown there**: a thing that is moved by hand in the editor begins anew.
- `plane_breeze` is a wind that comes and goes, not at the same time everywhere.
