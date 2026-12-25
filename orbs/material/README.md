# material

Any material a game needs, put together out of small parts and written as text: noise, patterns, weave, wear
and height become colour, bumps and gloss on the card when the game starts. No picture files.

```orion
use material

define brick(at: Vec2) -> Grain:
    b = bricks(at, 4, 12, 0.5)
    joint = grain(vec3(0.7, 0.66, 0.6), 0, 0.9)
    clay = shades(b.chance, vec3(0.33, 0.2, 0.17), vec3(0.54, 0.32, 0.25), vec3(0.65, 0.46, 0.36))
    over(joint, grain(clay, 0.008 + 0.002 * clouds(at, 24), 0.8), soft_step(0.004, 0.01, b.edge))

define make_brick(i: number, edit out: list of Grain, sheet: Swatch): out[i] = brick(spot_of(i, sheet))

edit m = new_materials(1024, [recipe("brick", shader_of(make_brick), 1)])
load_materials(edit m)
wall = model(covered(box_mesh(vec3(4, 3, 0.3)), m, "brick"))

# A picture
draw_scene(edit r, v, [wearing(copies(wall, items, matte), m)])
```

`examples/materials` has ten of them, from bark to rusty iron.

## A recipe

A recipe is an ordinary function from a place on a square sheet, 0 to 1 to the right and down, to a **`Grain`**:
its colour as on a screen, how high it is in metres, how rough, and how much of a metal. The bumps
come from the height, and what lies deep gets less light, so nobody draws a normal map. The
second function runs it on the card, and may ask for lists of its own: `recipe("old brick", shader_of(make_brick), 1, [keep_data([Wear{age: 1}])])`
is another material by the same recipe.

| part | what it gives |
| --- | --- |
| `grit` `clouds` `ridges` | noise from 0 to 1: one size, five on each other, sharp ridges. `clouds(at, 2, 40)` is drawn out: wood |
| `bent` | the place pushed a little to and fro, so that what is drawn there gets uneven |
| `bricks` `stones` | the `Piece` at a place: how far to its `edge`, where `on` it, and a `chance` of its own |
| `weave` | the `Thread` on top in linen, twill or satin, and how high it is there |
| `soft_step` `shades` | an edge out of a number, and a colour out of three |
| `over` | one painted on another, as much as a number says: rust on iron |
| `piled` | two in the same place, where the higher is seen: sand between cobbles |

All of them go round, so the sheet lies beside itself without a seam: count with whole numbers, and an even number of
rows where each other is moved.

## Layers

`layered("mossy brick", "brick", "moss", cover)` lays one material on another while the picture is drawn, and
a layered one may get one more: moss on rock, and snow on that. A **`Cover`** says where: how much
(`amount`), only on what faces `up`, in stains (`patchy`), first where it is low (`hollow`), and
how much is seen through it (`clear`, 1 is water). `recover` changes it at any time and costs nothing, so snow falls and
puddles dry. `remake` cooks one again after `write_data` has changed its lists: rust that spreads.

A `coat` is clear lacquer over the bumps, `sheen` the light in the down of cloth and `glow` light of its own.

## On things

- **No places in a picture are needed.** A sheet lies on a thing from the three sides it faces, in metres, so it fits
  a box, a lathe and a rock alike. `wide` is how many metres it covers.
- **`covered(mesh, m, name)`** puts a material on a mesh. Do it before the parts are joined, and one
  model has walls of brick and a roof of tiles, drawn at once. `paint` colours them.
- **`still`** lets it lie still in the world, so that pieces of ground fit each other, and `varied` is how much it changes from metre to
  metre, so that nobody sees that it repeats.
- **`own_wearing`** draws with a look of your own. `worn_by` answers the `Skin` of a place, to give to
  `lit_with` in [`render`](../render/README.md), and `flat_at` reads one material at a place in metres.

## What it takes

`new_materials` asks the card what it reads best, and the card itself makes and packs every smaller version, so nothing
flickers far away. With its smaller versions a material takes:

| card | colour and roughness | bumps, height and metal | 1024 pixels | 512 pixels |
| --- | --- | --- | --- | --- |
| computer | BC7 | BC5 | 4 MB | 1 MB |
| phone | ASTC 4x4 | EAC | 4 MB | 1 MB |
| neither | as they are | as they are | 16 MB | 4 MB |

A wall in one material reads two pixels of pictures for a pixel, three with `metal: true`, a corner that goes round two or
three times as many, and what is so far away that its bumps are gone one. A layer on top adds three where it lies. Use
512 on a phone. `load_material` takes one at a time, for a game that shows something while it starts.

## Photographs

`photo("bark", embed "bark.jpg", embed "bark_bumps.jpg", 1.2)` is a material too, beside the recipes and in the same
layers. `python3 orbs/material/make/surface.py bark colours.jpg nor_gl.jpg arm.jpg` makes the two files
out of what [Poly Haven](https://polyhaven.com/textures) and [ambientCG](https://ambientcg.com) give away. It
takes away stains that are as wide as the photograph, since they show as stripes on a large wall.
