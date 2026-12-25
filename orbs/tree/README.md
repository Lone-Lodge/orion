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
| grow | `grow` `Grown` `TreePart` `Limb` `put_together` `flecks_of` |
| draw | `plant` `Tree` `grove` `Grove` `standing` `forget_grove` `Wind` |

- **The same number gives the same tree**, everywhere. `grow` needs no graphics card, and what
  it answers has a trunk, 4 to 8 shapes of limb with twigs and leaves, and where each limb holds
  on. The same shapes are used again and again, turned and of different size.
- **A kind is a record**, so `TreeKind{..oak(), high: 20, leaves: 12}` is a kind of your own.
- **Close by it is cut in pieces.** [`detail`](../detail/README.md) cuts each shape of limb, not each
  tree, so `plant` is quick. The card picks the pieces: every leaf and twig near the eye, and
  larger and fewer leaves on bare limbs farther away.
- **From 45 metres** only the coarser pieces are there for the card to choose from.
- **Far away it is a cloud of flecks**, as voxels are in Unreal's foliage: one triangle that turns to
  the eye for each block of the crown, as large as the leaves in it. There are three clouds, of
  some 2,000, 400 and 90 flecks for a large tree. `standing(.., near: 80)` says where they begin.
- **The wind** is a direction, as strong as it is long: 1 is a breeze and 4 a gale. Gusts come
  over the forest, limbs sway and twigs tremble. Farther than 60 m only the whole tree
  sways, and beyond 220 m none does. Shadows go with it.
- **Leaves let light by**, from the sun when one looks towards it, and in part the light that
  goes from thing to thing (`leafy` in [`render`](../render/README.md)).
- **A grove lies on the card**, and is sent there again only when the eye has gone some metres.
- Do `plant` once for each tree and let many copies share it. Four of each kind, turned and of
  different size, are a forest.

`examples/forest` is one with 300 million leaves.
