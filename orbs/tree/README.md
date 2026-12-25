# tree

Trees that grow from a number, with trunk, limbs, twigs and every leaf as a model of its own.
Thousands of them stand in a forest, move in the wind and let the sun shine through.

```orion
t = plant(grow(oak(), 3))
edit g = grove(t, [copy(vec3(0, 0, 0), vec3(1, 1, 1), vec3(1, 1, 1))])

# For each picture:
draw_scene(edit r, v, standing(edit g, v.eye.from, Wind{way: vec3(1, 0, 0), time: time}))
```

| | |
|---|---|
| kinds | `TreeKind` `oak` `birch` `spruce` `bush` |
| grow | `grow` `Grown` |
| draw | `plant` `Tree` `grove` `Grove` `standing` `forget_grove` `Wind` |

- **The same number gives the same tree**, everywhere. `grow` needs no graphics card, and what
  it answers has the bark as meshes and the leaves as one.
- **A kind is a record**, so `TreeKind{..oak(), high: 20, leaves: 12}` is a kind of your own.
- **No pictures of trees.** [`detail`](../detail/README.md) cuts the leaves in pieces, and far
  away there are fewer and larger ones, so that the crown is as thick as before. The bark has
  four meshes, from every twig to only trunk and limbs, for four rings around the eye.
- **The wind** is a direction, as strong as it is long: 1 is a breeze and 4 a gale. Gusts come
  over the forest, limbs sway and twigs tremble. Shadows go with it.
- **Leaves let light by**, from the sun when one looks towards it, and in part the light that
  goes from thing to thing (`leafy` in [`render`](../render/README.md)).
- **A grove lies on the card**, and is sent there again only when the eye has gone some metres.
- `plant` takes up to about a second for the largest, so do it once for each and let
  many copies share it. Four of each kind, turned and of different size, are a forest.

`examples/forest` is one with 300 million leaves.
