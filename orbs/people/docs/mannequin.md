# mannequin

The figure that everybody in a game can be, and that looks good
as it is: a light, matt shell with dark joints, thin lines and an amber star at the side of the head.

```orion
type Game: crowd: Crowd, who: World, bodies: Column<Body>, render: Render, mannes: Mannes

# once
mannes = mannes_on_card(orion_body())
put(edit crowd.figures, who, id, figure(manne_build(mannes.manne, 1.8), at, ahead, paint))

# each picture
all = skeletons(g.crowd, g.bodies, g.who)
draw_scene(edit g.render, v, scene + dressed_crowd(g.mannes, g.crowd, g.who, all))
```

It is held by a `Pose` of [`motion`](../../motion/docs/motion.md), wherever that comes from: walking, falling and
getting up in `motion`, climbing and carrying in [`hero`](../../character/docs/hero.md), riding in [`ride`](../../character/docs/ride.md), recordings in
[`mimic`](../../motion/docs/mimic.md). [`adventure`](../../character/docs/adventure.md) draws its figures so already.

## Yours to change

- **Colours**: `crowd_stands` answers a list of `Stand`, one for each. Change `paint`, `suit`, `band`, `lit`
  or `grip` (how closed the hands are) and give them to `drawn_mannes`.
- **Different bodies in one crowd**: put a `Stand` in the list of the body it is to have, and call
  `drawn_mannes` once for each body. `place` says who it is.
- **Any build**: a child of a metre, long legs or `stout: 1.4`. The body is drawn out to the bones it is given.
- **A look of your own**: `mannes_with` draws a body with it.
- **A face of its own**: [`folk`](folk.md) puts a head of [`face`](face.md) on it. A `Stand` with `collar: true` has a collar
  where the mask was, and one with `head: false` nothing at all above its shoulders. `manne_bones` says where bone 3, the
  neck, and 4, the head, are.
- **Through its eyes**: `dressed_crowd(.., some(id))` leaves out the head of who one looks through.

## What it costs

The body is 9,200 triangles close by, 2,800 from 9 metres and 800 from 30: `whole_until` and `plain_from`
in `Mannes`. The card bends them. Its lines and joints lie in one picture of 2048 by 2048, so they cost no triangles, and smaller
versions of that are read far away. It makes a program 2.3 megabytes larger.

## What it does not do

- Cloth, hair and dents: it is hard.
- Bend a finger by itself: all of them close as one, but for the thumb.
- Animals. Crowds of thousands have a lighter figure in [`throng`](../../ai/docs/throng.md).

The body is made by [`tools/mannequin/orion`](../../../tools/mannequin), out of the CC0 base mesh of MakeHuman.
