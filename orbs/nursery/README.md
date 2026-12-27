# nursery

Shapes a plant of the orb [`flora`](../flora/README.md) while one looks at it: its parts as a constellation, sliders for the
chosen part, leaf forms, colours, and the recipe as text. Every change is a change in that text, so what a person
pulls at and what an AI writes are the same thing.

As a tool in the engine's [editor](../editor/README.md), for a game that keeps a `Bed`:

```orion
start_game(game, tools: [plant_tool((g: Game) -> Bed: g.bed, (g: Game, b: Bed) -> Game: Game{..g, bed: b})])
```

In a panel of your own: show `bed_parts(b, shape)`, and give what is done with them to `tended`.

| | |
|---|---|
| a plant that is shaped | `Bed` `new_bed` `with_source` `plant_named` |
| a panel | `bed_parts` `BedPart` (`shape`, `colours`, `lines`) `tended` `Tend` |
| in the editor | `plant_tool` |

- `Bed.source` is the recipe, to keep in a `.plant` file. `Bed.made` goes up when the plant must be grown anew.
- A fault in the text is said in the panel, and the plant stays as it was.
