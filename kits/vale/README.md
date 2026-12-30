# vale

A wooded valley: a path that winds 600 metres down a slope, an opening from where one sees the town, meadows with an old
fence, and level ground at the foot where a town stands.

```orion
edit m = new_materials(1024, fair_materials() + vale_materials())
load_materials(edit m)
square = fair(m, 7, 0)
draw_scene(edit r, v, [vale_ground(m), vale_fence(m)] + lying(w, vale_strewn(), high_at) + square.copies + wood_round(edit w, eye, time, high_at, wood_open))
```

- **`land_at` is how high the ground is**, and 0 where the town stands. `path_at` and `path_way` say where the path goes,
  by how far along z: from `far_end` past `look_out` to `gate`.
- **`wood_open` is how open the wood is**, as [`oldwood`](../oldwood) asks for it. `wood_places` are trees for far off, from [`tree`](../../orbs/tree).
- **`way_lanterns` is where lanterns hang** on the posts of `vale_fence`. Their light is the game's.
- **`vale_solids` is what one can not go through** in `physics`, and `floor_walls` makes the same of the floor of a town.
- **`vale_strewn` is what lies there**: rocks, fallen trunks, stumps, and roots along the path, drawn by `lying` of `oldwood`.
- `vale_hearth` is wood laid for a fire in a ring of stones.

In `games/darkwood` one rides there.
