# fair

A market square in a town of wood in the north, where the snow is about to melt: houses with roofs of planks, a
gate, a gangway, stalls full of goods, a stage with a pole, flags on ropes, carts, barrels and bales.

```orion
edit m = new_materials(1024, fair_materials())
load_materials(edit m)
square = fair(m, 7)
draw_scene(edit r, v, square.copies)
```

- **It is one model of about 280,000 triangles** in 31 materials, and the card draws only the pieces that are seen.
- **`spots` is where people have something to do**: a place on the ground, how high they stand or sit, the way
  they face, and `sit`, `buy`, `sell`, `watch`, `play`, `talk` or `carry`. There are a little over 200.
- **`floor` is where one can walk**, as `throng` wants it.
- **The ground is flat at height 0.** Houses stand `free_within` metres from the stage and farther.
- **The same `seed` gives the same square**, with other goods and planks for another.

`examples/fair` shows it, with a wood round it.
