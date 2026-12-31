# arches

A course in the plane of light stone and moss, among old arches, round trees and hills in the mist, with the Orion figure
running through it. `orbit new <name> 2d` begins with it. Everything is made of parts, so a new course is a new text.

```
# scenes/start.scene
thing land:
    rows = ["..........##..",
            "######....##..",
            "######....##.."]        # half a metre a sign: # has moss, % is bare
thing hero:
    at = (1, 1)
    runs = true
    player = 1
part:
    at = (2, 1)
    stands = "tree"
    large = -0.8                      # below 0 it is turned the other way round
part:
    at = (3, 1)
    stands = "arch"
    far = 0.2                         # behind the course, and goes by slower
```

The game says `use flat` and `use arches`. Edges, corners, the slab of moss, niches in high walls, flowers and bushes come by themselves, and so do
the hills, the clouds and the dark plants in the front.

**The parts**: `house` `arch` `column` `ruins` `tree` `bush` `agave` `flowers` `sprout` `plinth` `ring` `star` `crate` `niche` `cloud`. Each is a drawing in
[`art`](art), 100 to a metre, whose 0, 0 is where it stands. Change one there and it is changed everywhere.

All that a runner of [`tiles`](../../orbs/flat) `can` has its move here, with dust under it and light after a dash. From high up it rolls.

Its steps are heard as its feet come down, moss under `#` and stone under `%`: `steps.loud`, `steps.moss` and `steps.stone` of `WalkSteps` say how
loud and on what, by the names of [`thuds`](../../orbs/sound).

`crate = true` is a crate to push. `hero.runs.says = "celebrate"` with `for_long` in seconds makes who runs do one of the moves of
[`cutout`](../../orbs/flat).

**In the editor**, F1: Space, *Parts* has every part to put out, and the ring on one has *Large*, *Mirror* and *Far behind*. All of it is seen in
the game while it is pointed at.

**The figure is posed in the game**: *Pose* in the ring round it. Pull a hand and the arm follows, and there is a key in the move. `moves` and `mixes` on
its thing in the scene hold what was done, see [`poser`](../../orbs/editor/docs/poser.md).

The ground is `rows` of text in the scene: `#` is stone with moss on it, `%` bare stone and `.` air. *Ground* in the ring on Space paints them by hand, see
[`tile_brush`](../../orbs/editor/docs/tile_brush.md).

## By hand

| | |
|---|---|
| the drawings | `arches_art` `new_arches_art` `ArchesArt` `has_drawing` `stand` |
| the ground, from a map of [`tiles`](../../orbs/flat) | `arches_kinds` `goes_deeper` `moss_on` `niches_on` `grown_on` `grown_before` with `nearest` |
| far away | `far_land` `far_land_layers` `FarLand` `arches_air` `still` |
| who runs | `Runs` `new_runs` `runs_on` `who_runs` `shade_under` |
