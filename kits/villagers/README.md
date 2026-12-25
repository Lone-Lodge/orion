# villagers

Men and women of a medieval town, no two alike, who do what there is to do. On top of
[`extras`](../../orbs/extras), which draws them, and [`throng`](../../orbs/throng), where they walk.

```orion
v = villagers()                                # `coarse: true` for a telephone
edit t = new_throng(floor)                     # where one can walk
edit w = works_of(edit t, spots)               # where there is something to do
move_in(edit v, edit t, edit w, 300)

stroll(edit t, dt)                             # each step
at_work(edit t, edit w, dt)
go_about(edit v, t, w, dt, eye.from)

draw_scene(edit r, view, houses + dressed(v, eye.from))
```

- **A `Spot` says what can be done there**, and they find one that is free, go there and do it: `sell` `buy` `watch`
  `sit` `talk` `play` `carry` `dance`. [`fair`](../fair) has both `floor` and `spots`.
- **Sixteen faces, twenty-nine clothes, eight colours each.** `look_of(v, n, man)` is always the same for the same `n`.
- **Whoever plays is a `Guest`**: `w.guests = [Guest{at: .., ahead: .., wide: 0.4}]`. They look at it and step out of its way.
- **To have one do something**: `told_to(edit v, nearest_one(t, at, 3), "point")`. They can `stand` `look` `talk` `arms` `no`
  `nod` `point` `pick` `call` `lean` `drink` `dance` `clap` `cheer` `offer` `harvest` `lute` `flute` `drum`, and `sit` and what goes with it.
- **`scare`** of `throng` makes them run.

## Where they are from

`male.glb` and `female.glb` are made by [`tools/villagers`](../../tools/villagers). Everything in them is free to use for anything (CC0):

- Bodies, faces, skin and hair: MakeHuman's own, which its makers give under CC0 (`base.obj`, the targets and the system assets).
- Movements: Quaternius' Universal Animation Library 1 and 2, CC0, moved over to these bodies, and some made here from them.
- Clothes, hats, instruments and baskets: made here. The cloth was let fall in Blender.
