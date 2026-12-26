# brawn

A person of bone and muscle, 46 muscles a side, that stands in any pose of [`motion`](../../orbs/motion/README.md).

```orion
use brawn

body = brawn_body()
build = brawn_build(body, 1.82)
it = brawns_on_card(body)
edit a = new_athlete(body, build, pose)

# A step: the pose, and what is lifted
move_athlete(edit a, body, build, pose, Lifts{..no_lift, hand_left: 0.7, grip: 1}, 1 / 60)

# A picture
draw_scene(edit r, v, scene + drawn_athletes(it, [living_athlete(a)]))
```

- **Any pose will do**: one of `motion`, a recording of `mimic`, or one you make. The bones are those of
  [`mannequin`](../../orbs/mannequin/README.md).
- **The muscles find out by themselves what they have to do**: from how each limb is held against what pulls it down,
  which foot stands, how fast a leg swings, and `Lifts`: how heavy it is in each hand and on the back, where 1 is as much
  as it can. `tense` makes all of them work.
- **`hands_of`** is where what it holds should be drawn.
- **It wears shorts**, and they are painted on. The eyes do not look, and the fingers close all together.
  Faces are in [`face`](../../orbs/face/README.md).

## Where it comes from

`ask.flesh` and `ask.manne` are made by [`tools/brawn`](../../tools/brawn/README.md). The skin is MakeHuman's base mesh, CC0 1.0.
The muscles are Orion's own.
