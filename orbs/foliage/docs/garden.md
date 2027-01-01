# garden

Plants as things in a scene, beside boxes, lamps and effects:

```
thing old_oak:
    at = (4, 0, -6)
    turned = 0.2
    size = (1.2, 1.2, 1.2)
    plant = (kind: "oak", style: "glade", seed: 3)
```

`kind` is one of `plant_names` in [`flora`](flora.md), a file `<kind>.plant` beside the game, or one the
game gave `new_garden`. `style` is one of `style_names`, or a `<style>.style` in the same way. `seed` says which plant of its kind it is, and `age` is 1 when it is full grown.

In a game without `main`, `use foliage` is enough: what has `plant` in the scene grows. A system with `edit plants: Plants` puts
kinds and styles of its own in `plants.kinds` and `plants.styles`, as text, and what has them grows anew when they are changed. `plants.wind` and
`plants.season` are there too, and a system with `edit plant` changes one thing's.

A program with a `main` of its own takes them from [`engine`](../../engine/docs/engine.md):

```orion
garden = new_garden({"my_oak": embed "my_oak.plant"})   # with the rest of what is on the card
show_things(edit shown, things, screen, eye, also: growing(edit garden, things, eye.from, wind))
```

A meadow is one thing: `plant = (kind: "daisy", many: 200, within: 8)` spreads so many over so many metres, and without
`within` they get the room they need.

- **They grow on another core**, one kind at a time, and stand there when they are done. No picture waits for them.
- **All that are alike share one plant on the card.** A wood is a few seeds of a few kinds, turned and of different size.
- **It is ordinary drawing**: what `growing` gives back are `Copies`, so sun, lamps, shadows, mist and motion are the engine's.
- The tool "Plants" of [`nursery`](../../editor/docs/nursery.md) puts them into a scene from the editor, and shapes them there: what is
  written in a `.plant` or a `.style` is seen in the running game at once.
