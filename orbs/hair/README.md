# hair

Hair, manes and fur of many strands, that hang, blow in the wind and follow what they grow on.

```orion
use hair

guides = hair_roots(head, 180, long_there, brown)
edit h = new_hair(guides, 14, combed_back, 0.2, [hard_ball(vec3(0, 0, 0), 0.2)])
strands = wig(h, hair_roots(head, 13000, long_there, brown), wavy_hair)
edit hairs: Column<Hair> = new_column()
put(edit hairs, who, id, h)
look = hair_look()

# A step
edit mine = hairs.items[id.slot]
carry_hair(edit mine, head_at, head_turned)
mine.near = went(head_and_shoulders, mine.near, dt)
hairs.items[id.slot] = mine
move_hairs(edit hairs, who, wind, [], dt)

# A picture
draw_scene(edit r, v, [..., drawn_hair(strands, hairs.items[id.slot], v, look)])
```

- **Some hundred strands are moved, tens of thousands are drawn.** The moved ones are a `Hair`: rows of points
  on the processor, so a game may go by them, and the answer is the same everywhere. A `Wig` is all that are
  seen: the card puts each between the three moved ones that grow nearest to it, and does not
  mix those from both sides of a parting.
- **`hair_roots(mesh, many, long, paint)`** spreads them evenly over any mesh. `long` says how
  many metres the hair is at a place, and 0 is where none grows, so it is the hairline too.
- **`new_hair`** wants the head with its middle at 0. `comb` says which way it lies at a place. Then it falls over
  what it lies against, `near`, and stays like that. `holds` is how much it wants to go back to
  how it lay: 0.1 is long and loose, 0.6 is stiff.
- **`near`** is made of `Hard`, as for [`cloth`](../cloth/README.md), and `wind` is the same function.
- **A `HairStyle`** is how the strands go between the moved ones: how much they gather in locks (`clump`),
  stray (`frizz`) and wind (`curl`, `curls`). It costs nothing to change, but a new `wig` must be made.
- **`hair_at`, `grab_hair`, `pull_hair`, `drop_hair`**: a hand that takes hold of a lock.

## Fur

`fur(roots, comb, style)` grows on bones and is not moved strand by strand: `sway_fur` keeps one
lean for each bone, which is left behind when the bone goes and follows the wind, and the
card bends every strand by it. `droop` in `drawn_fur` is how much it hangs. `part` in `hair_roots`
is the number of the bone, and `bones` the `Copy` of each.

## How it is lit

A strand throws light back in a ring round itself, once in the colour of the light and once in its
own, and glows against the light. How dark it is farther in is read from the shadow
pictures by `sun_into` in [`render`](../render/README.md), so one that is looked at from close by should have a
small `Daylight.reach`: 1 metre for a face, 9 for a cow.

## What it takes

`examples/mane` moves 190 strands on a face and 114 in a cow's fringe and tail, 3,965 points in all: 1.2 ms a step natively
and 1.7 in a page, the walking cow included. What the card does goes by how many strands are drawn: `share` in `drawn_hair`
and `drawn_fur` is a part of them, each as much wider, and 0.3 is right for a phone. Farther
away than two metres fewer are drawn by themselves.

Set `render.bounce` to 0 where hair is most of the picture: light that bounces draws all
strands some more times, though they are no walls to it.

No strand is drawn thinner than a pixel, or it would be a row of dots. Where fewer pixels are drawn
than are seen, say so in `fine`: `now.render.height / s.height`.

## What it does not do

- Strands against each other: hair has no thickness of its own but that of `near`.
- Strands between the moved ones do not know what is hard, so give `near` a little room.
- Shadows from lamps, as all in `render`.
- Plaits and what is tied up: hold them with a `cloth` or a mesh.
