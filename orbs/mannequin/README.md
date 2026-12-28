# mannequin

The figure that everybody in a game can be, and that looks good
as it is: shells of blown metal with lists of rubber between, over a knitted suit, a band of dark glass
for eyes, and the stars of Orion on the chest. Three bodies: `ask_body()`, `embla_body()` and `bjorn_body()`.

`orion_body()` is another kind: a light, matt shell with dark joints and an amber star at the side of the head. Its lines and
joints lie in a picture, so it takes a sixth of the triangles. `paint` is its shell, `suit` its joints and `band` its star.

```orion
type Game: crowd: Crowd, who: World, bodies: Column<Body>, render: Render, mannes: Mannes

# once
mannes = mannes_on_card(ask_body())
put(edit crowd.figures, who, id, figure(manne_build(mannes.manne, 1.8), at, ahead, paint))

# each picture
all = skeletons(g.crowd, g.bodies, g.who)
draw_scene(edit g.render, v, scene + dressed_crowd(g.mannes, g.crowd, g.who, all))
```

It is held by a `Pose` of [`motion`](../motion), wherever that comes from: walking, falling and
getting up in `motion`, climbing and carrying in [`hero`](../hero), riding in [`ride`](../ride), recordings in
[`mimic`](../mimic). [`adventure`](../adventure) draws its figures so already.

## Yours to change

- **Colours**: `crowd_stands` answers a list of `Stand`, one for each. Change `paint`, `suit`, `band`, `lit`
  or `grip` (how closed the hands are) and give them to `drawn_mannes`.
- **Different bodies in one crowd**: put a `Stand` in the list of the body it is to have, and call
  `drawn_mannes` once for each body. `place` says who it is.
- **Any build**: a child of a metre, long legs or `stout: 1.4`. The body is drawn out to the bones it is given.
- **A look of your own**: `mannes_with` draws a body with it.
- **A face of its own**: [`folk`](../folk) puts a head of [`face`](../face) on it. A `Stand` with `collar: true` has a collar
  where the mask was, and one with `head: false` nothing at all above its shoulders. `manne_bones` says where bone 3, the
  neck, and 4, the head, are.
- **Through its eyes**: `dressed_crowd(.., some(id))` leaves out the head of who one looks through.

## What it costs

A body is 53,000 triangles close by, 15,000 from 5 metres and 1,600 from 22: `whole_until` and `plain_from`
in `Mannes`. `orion_body()` is 9,200, 2,800 from 9 metres and 800 from 30, and 2.3 megabytes. The card bends them. Each of the others makes a program 1.3 megabytes larger, and only those that are used.

## What it does not do

- Cloth, hair and dents: it is hard, but for the suit.
- Bend a finger by itself: all of them close as one, but for the thumb.
- Animals. Crowds of thousands have a lighter figure in [`throng`](../throng).

The bodies are made by [`tools/mannequin`](../../tools/mannequin), out of the CC0 base mesh of MakeHuman.
