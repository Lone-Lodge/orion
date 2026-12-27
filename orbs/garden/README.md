# garden

Plants as things in a scene, beside boxes, lamps and effects:

```
thing old_oak:
    at = (4, 0, -6)
    turned = 0.2
    size = (1.2, 1.2, 1.2)
    plant = (kind: "oak", style: "glade", seed: 3)
```

`kind` is one of `plant_names` in [`flora`](../flora/README.md), or a file of your own that ends in `.plant`, and `style`
one of `style_names` or a `.style`. `seed` says which plant of its kind it is, and `age` is 1 when it is full grown.

```orion
garden = new_garden()                                        # with the rest of what is on the card
show_things(edit shown, things, screen, eye, also: growing(edit garden, things, eye.from, wind))
```

- **They grow on another core**, one kind at a time, and stand there when they are done. No picture waits for them.
- **All that are alike share one plant on the card.** A wood is a few seeds of a few kinds, turned and of different size.
- **It is ordinary drawing**: what `growing` gives back are `Copies`, so sun, lamps, shadows, mist and motion are the engine's.
- The tool "Plant" of [`nursery`](../nursery/README.md) puts them into a scene from the editor.
