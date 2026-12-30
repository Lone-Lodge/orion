# bulwark

The wall round a town, from its corners: a stretch of hewn stone between each two, a round tower in each corner, and a
gatehouse in the middle of the first stretch.

```orion
edit m = new_materials(1024, fair_materials() + vale_materials() + bulwark_materials())
load_materials(edit m)
ring = Bulwark{corners: [vec3(14, 0, -36), vec3(-14, 0, -36), vec3(-30, 0, 0), vec3(0, 0, 30), vec3(30, 0, 0)], gate_at: vec3(1, 0, -36), high: 7}
draw_scene(edit r, v, [bulwark(ring, m)])
```

- **The corners go round with the outside to the right**, and the gate is on the way from the first to the second.
- **`bulwark_feet` is what one can not go through**: from where to where, how thick and how high.
- `gate_torches` is where fires hang on both sides of the gate. Their light is the game's.

It stands round the town in `games/darkwood`.
