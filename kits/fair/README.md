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
- **A whole town of them**: `town_of_squares()` is nine copies to draw it with, and `spots_round_about(square, count)`
  what there is to do on the eight round the one in the middle, for thousands of people.
- **The same `seed` gives the same square**, with other goods and planks for another.

## A town with streets

```orion
edit m = new_materials(1024, fair_materials(0) + vale_materials(0) + bulwark_materials(0) + town_materials(0))
load_materials(edit m)
town = burgh(m, 7)
draw_scene(edit r, v, [bulwark(ring, m)] + town.copies)
```

- **`burgh` is a whole town in two levels**: a street from the gate, a square with a fountain and a market, lanes along the wall, and stairs
  and two climbing streets to the upper town with its hall and bell tower. One can go into the inn, the hall and the smithy.
- **`town_high` is how high its ground is**, `town_middle` and `town_round` where it lies. `homes` is every house of it.
- `lamps` is where lanterns hang and `fires` where it burns in a hearth. Their light is the game's.

It stands in `games/darkwood`, inside the wall of [`bulwark`](../bulwark).
