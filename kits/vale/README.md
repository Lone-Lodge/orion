# vale

A wooded valley: a path that winds 600 metres down a slope, an opening from where one sees the town, meadows with an old
fence, and at the foot room for the town of [`fair`](../fair), `burgh`.

```orion
edit m = new_materials(1024, fair_materials() + vale_materials() + town_materials())
load_materials(edit m)
town = burgh(m, 7)
draw_scene(edit r, v, [wood_floor(w, vale_ground()), vale_fence(m)] + lying(w, vale_strewn(), high_at) + town.copies + wood_round(edit w, eye, time, high_at, wood_open))
```

- **`land_at` is how high the ground is**, and in the town it is that of its streets. `path_at` and `path_way` say where the path goes,
  by how far along z: from `far_end` past `look_out` to `gate`.
- **`wood_open` is how open the wood is**, as [`oldwood`](../oldwood) asks for it. `wood_places` are trees for far off, from [`tree`](../../orbs/tree).
- **`way_lanterns` is where lanterns hang** on the posts of `vale_fence`. Their light is the game's.
- **`vale_bars` is what one can not go through**: rocks, posts, fences, stumps and fallen trunks. `bar_near` asks whether one is close.
- **`vale_ground` is the land** as one model, and `wood_floor` of `oldwood` paints it.
- **`vale_strewn` is what lies there**: a sunken boulder here and there, stones at crags and brook, fallen trunks, stumps, and roots along the path, drawn by `lying` of `oldwood`.
- **`kings_hall` is where the ruin of [`kings`](../kings) stands**: the land is cut for it, and the wood opens so that one sees it from the path.
- **`brook` is a brook over the path** at `brook_at`, with stones in it. `brook_over` is how deep it is at a place: who treads there splashes.
- **`cave_rock` is the rock that the path goes in under** just before the look-out, painted by `wood_crag` of `oldwood`. `under_rock` says where it is.
- `vale_hearth` is wood laid for a fire in a ring of stones.

In `games/tech_demo` one rides there.
