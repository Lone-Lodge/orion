# patchwork

Many meshes that are not alike, drawn as one. For what comes and goes in pieces: the squares
of the ground, the sea between them, the walls of a cave.

A model of its own costs a dozen calls to the graphics card in every picture, and a hundred
squares of ground are a hundred models. Sewn together they are one.

```orion
edit ground = new_patchwork(100, 1300, 2304)      # so many, with at most so many corners and faces
n = sew_mesh(edit ground, mesh, paints)                # one Vec4 for each corner
draw_scene(edit r, v, [sewn(ground, patch_look(shader_of(paint_ground)))])
rip(edit ground, n)                               # its place is free for the next
```

| | |
|---|---|
| sew | `new_patchwork` `sew_mesh` `rip` `patches_in` |
| draw | `sewn` `patch_look` `stand_patch` |

## How it works

- Every patch has a place of the same size in the lists on the card. `sew_mesh` writes only that
  place, and `rip` marks its pieces as nothing to see. When the places run out there is made
  room for twice as many.
- The faces are laid so that 128 that follow each other lie close together: a piece, as those
  of [`detail`](../detail/README.md). The card asks for each piece if the eye or the sun sees
  it, so what is behind you costs nothing, though it all is one model.
- What `sew_mesh` is given for a corner comes to the look as `paint` and `on.x` of the `Surface`.

## Good to know

- In a page a look has room for eight lists. The corners take five of them (`corners`, `faces`,
  `paints`, `parts`, `air`), so there are three left for lamps and your own.
- The places are all as large as the largest patch: do not sew one with a hundred thousand
  faces beside a hundred with ten.
- Light that bounces does not see steep sides of a patch.
- Many that ARE alike belong in `copies` of `render`.

`cut_model(mesh)` is for one large mesh that stays as it is, such as the ground of a small game: the
card draws only the pieces that are seen, by the eye, the shadows and the blocks of light. It takes
the usual look, or `own_look(.., cut: true)`. `fine_model` from `render` also makes what is far away
coarser, but takes a second or more to cut a large mesh in a page.

`place_model(mesh)` is for a town or a wall that one walks in and also sees from far away: each square
of it has four forms of its own. It takes seconds, so make it on another core.
