# villagers

Men and women of a medieval town, no two alike, who do what there is to do. On top of
[`extras`](../../orbs/people), which draws them, and [`throng`](../../orbs/ai), where they walk.

```orion
v = villagers()                                # `coarse: true` for a telephone
edit t = new_throng(floor)                     # where one can walk
edit w = works_of(edit t, spots)               # where there is something to do
move_in(edit v, edit t, edit w, 300)

stroll(edit t, dt)                             # each step
at_work(edit t, edit w, dt)
go_about(edit v, t, w, dt, eye.from)

draw_scene(edit r, view, houses + all_dressed(v, eye.from))
```

- **A `Spot` says what can be done there**, and they find one that is free, go there and do it: `sell` `buy` `watch`
  `sit` `talk` `play` `carry` `dance`. [`fair`](../fair) has both `floor` and `spots`.
- **Sixteen faces, twenty-nine clothes with woven edges and fur, beards, eight colours each.** `one_dressed(v, n, man)` is always the same for the same `n`.
- **Whoever plays is a `Guest`**: `w.guests = [Guest{at: .., ahead: .., wide: 0.4}]`. They look at it and step out of its way.
- **They do things with each other** when a [`company`](../../orbs/ai) is told of them: `take_trades(v, edit c)`, and each step
  `keep_company(edit c, t, edit w, dt, hour)` before `go_about(.., some(c))`. Those within twelve metres turn their heads, reach, and hold a fish, a coin, a loaf
  or a pair of scales.
- **To have one do something**: `told_to(edit v, nearest_one(t, at, 3), "point")`. They can `stand` `wait_1` (to 4)
  `clasped` `akimbo` `behind` `belt` `at_hip` `folded` (what one does with one's hands) `talk_1` (to 4) `listen_1` `listen_2` `offer_1` `offer_2` `take` `knead` `arms` `no`
  `nod` `point` `pick` `call` `drink` `dance` `clap` `cheer` `offer` `lute` `flute` `drum`, and `sit` and what goes with it.
- **Whoever plays can be one of them**: `held_as(v, traveller(v), pose, build, eye.from)` draws a man in a cloak held as a `Pose` of
  [`motion`](../../orbs/motion) says, walking or on a horse.
- **`scare`** of `throng` makes them run.

## Where they are from

`male.glb` and `female.glb` are made by [`tools/villagers`](../../tools/villagers). Everything in them is free to use for anything, and all but the recordings is CC0:

- Bodies, faces, skin and hair: MakeHuman's own, which its makers give under CC0 (`base.obj`, the targets and the system assets).
- Movements: Quaternius' Universal Animation Library 1 and 2, CC0, moved over to these bodies, and some made here from them.
- How they talk, listen, wait, offer, sit and walk: recordings of real people. The data used in this project was obtained from
  mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. It is free for all use, and is to be named so.
- Clothes, hats, instruments and baskets: made here. The cloth was let fall in Blender, and its weave is Rough Linen from Poly Haven (CC0), laid on by [`tools/wilds/folk.py`](../../tools/wilds/README.md),
  with the edges, fur, beards, weathered skin and ways to stand of `dress.py`.
