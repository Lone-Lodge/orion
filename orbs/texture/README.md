# texture

Surfaces from photographs: brick, bark, cloth and stone, with their bumps and how rough they are.

```orion
use texture

edit t = new_textures(1024, [photo("brick", embed "brick.jpg", embed "brick_bumps.jpg", 1.4)])
load_textures(edit t)
wall = model(covered(box_mesh(vec3(4, 3, 0.3)), t, "brick"))

# A picture
draw_scene(edit r, v, [textured(copies(wall, items, matte), t)])
```

- **No places in a picture are needed.** A surface lies on a thing from the three sides it faces, in
  metres, so it fits a box, a lathe and a rock alike. `wide` is how many metres one photograph covers.
- **`covered(mesh, t, name)`** puts a surface on a mesh. Do it before the parts are joined, and one
  model has walls of brick and a roof of tiles, drawn at once. `paint` colours them, and white
  is as they were photographed.
- **A `Covering`** says how a surface lies: how deep its bumps are, how much it changes from metre to metre
  (`varied`) and whether it lies still in the world (`still`), so that pieces of ground fit each other.
- **`own_textured`** draws with a look of your own, that asks `worn_by` what the place wears.

## On the card

A surface is two square files: `brick.jpg` is its colours, and `brick_bumps.jpg` how it leans to the
right (red) and up (green) and how rough it is (blue). `new_textures` asks the card what it reads
best, and `load_texture` lets the card itself make every smaller version of a picture and
pack it, so the same two files are right everywhere:

| card | colours and roughness | bumps | 1024 pixels | 512 pixels |
| --- | --- | --- | --- | --- |
| computer | BC7 | BC5 | 2.7 MB | 0.7 MB |
| phone | ASTC 4x4 | EAC | 2.7 MB | 0.7 MB |
| neither | as they are | as they are | 11 MB | 2.8 MB |

The first number of `new_textures` is how wide they are on the card, and larger photographs are
halved until they fit: 1024 on a computer, 512 on a phone. Bumps too small to be seen make the smaller
versions rougher, so that nothing glitters far away. `load_texture` takes one surface at a time, for a
game that shows something while it loads.

A wall reads the pictures twice for a pixel, a corner that goes round four or six times, and
what is so far away that its bumps are gone once.

## New surfaces

`python3 orbs/texture/make/surface.py brick colours.jpg nor_gl.jpg arm.jpg` makes the two files
out of what [Poly Haven](https://polyhaven.com/textures) and [ambientCG](https://ambientcg.com) give away. It
takes away stains that are as wide as the photograph, since they show as stripes on a large wall.
