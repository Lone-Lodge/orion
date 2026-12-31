# detail

A mesh with any number of triangles, cut in pieces so that it can be drawn as finely as it is
seen. Close by it is as fine as it was made, far away a few triangles, and in between one
side of it can be finer than the other without a gap.

```orion
statue = fine_model(in_pieces(mesh))
draw_scene(edit r, v, [copies(statue, keep_data(places), matte)])
```

`fine_model` is in [`render`](../render/README.md), and there the graphics card chooses among
the pieces for each copy and each picture. `pieces_for(detail, eye, least)` makes the same
choice on the processor.

| | |
|---|---|
| cut | `in_pieces` `crown_in_pieces` `for_afar` `without_small` |
| choose | `pieces_for` `is_fine_for` |
| pass by many at once | `in_bundles` `bundles_of` |
| what bends | `halved` |

## How it works

1. The triangles are laid together 128 and 128. That is a `DetailPiece`.
2. Four pieces that have long edges in common are taken together, and made into two with half
   as many triangles. Places are put on other places, the ones that change the surface least
   first. The edge towards all other pieces is left as it is, so both sides of it still fit.
3. The new pieces do the same, with other neighbours, until there is one left.

A piece knows how far from the first mesh it is (`made_off`) and how far what comes instead of
it is (`left_off`). It is drawn when the first is too small to be seen and the second is not.
Both count from a ball that is the same for all four that change at once and lies inside that
of the next step, so all choose alike, without asking each other.

`in_bundles` lays pieces that are drawn from as far away and lie close to each other side by side, and
`bundles_of` says for each 32 of them where they are and from how far away any can be drawn. `render` asks that
first, and mostly has no more to ask: a forest has 26 million pieces to choose among in a picture.

- **Do it once**: 360 000 triangles take about a second and a half on four cores, and three
  models of 130 000 about five seconds in a page.
- **No new corners**: the coarse pieces use the corners of the mesh, so the pictures that are
  laid on it still fit.
- **Hard edges and seams** are taken last, so a model of only sharp faces gets coarser later
  than a soft one.

- **Leaves** hang together with nothing, so no surface can be made simpler. When that is all
  that is left, one is taken away of two that are close to each other, and the other grows as
  much. A crown stays as thick as it was from any distance, with fewer and larger leaves.

- **No leaf leaps**: each corner of a crown knows where the next form has it (`slides`), and goes there
  a little at a time as the eye goes away (`gone_of`). What is cut by `in_pieces` alone shares its corners
  between the forms, so it does not: there the fault is small enough not to be seen.
- **A tree or a bush** goes through `crown_in_pieces`, which is faster and gets coarse much sooner: 256 000
  triangles of a spruce are 5 000 from a hundred metres. First each leaf becomes two triangles and then one,
  as long and as large as it was, and only then are there fewer of them. A round twig counts as wide as it is seen, a third
  of its surface. What is thin gets thicker before it gets longer. The pieces are full, for a card draws 128 triangles for each, also those that are not there. Stems of more than 500 triangles are still cut by `in_pieces`.

## What it does not do

- Pieces of models that bend: the balls are counted once. `halved(mesh, bends)` makes such a mesh
  coarser as a whole, half as many triangles at a time, and lets corners go that move with
  their neighbours before those in a knee or the corner of a mouth. [`glb`](../models/docs/glb.md) does it.
