# tile_brush

Ground of tiles, painted by hand in the picture while the game runs.

The kit `arches` has it by itself, so a game from `orbit new x 2d` has it too: F1, Space, **Ground**.

| | |
|---|---|
| drag | paints |
| Shift and drag | fills a box |
| Ctrl | rubs out while it is held |
| `[` and `]` | a smaller or larger brush |
| Escape | puts the brush away |

What is painted outside the map makes it larger, to the right and upwards. The ground is written in the scene as `rows` when the
button is let go, one stroke is one change, and Ctrl Z takes it back.

A game or kit with tiles of its own gives the tool in `kit_tools`:

```orion
tile_brush_tool(no_work, 0.5, [TilePaint{name: "Grass", sign: "#"}, TilePaint{name: "Sand", sign: "~"}])
```

`0.5` is how many metres a tile is, and the signs are those the game reads in `rows`. `icon: "moss"` gives a kind a drawing of its
own in the ring, one of those in `icons`.
