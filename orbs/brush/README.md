# brush

Moss, mud, dust, soot, cracks, water, blood and plain paint, painted by hand on what stands in a scene. A tool on the desk of
[`editor`](../editor/README.md), and what it leaves in the scene's file.

A game on [`engine`](../engine/README.md) has it by itself while it is worked on. Take a mark and drag over a surface.

- **`[` and `]`** make the brush smaller and larger, and so does the slider. A ring on the surface shows how large it is.
- **Esc**, or the same mark again, gives the hand back. One turns the view with the other button meanwhile.
- **Rub out** takes away what lies within the ring, whatever it is.
- One stroke is one thing in the scene, under the thing it began on: it goes where that goes, and one Ctrl Z takes it away.

```
thing wall:
    form = box(4, 3, 0.2)
    thing moss:
        painted = (mark: "moss", wide: 0.4, much: 0.8, spots: [(at: (0, 1, 0.1), facing: (0, 0, 1))])
```

`wide` is from the middle of a spot to its edge, in metres, and `colour` gives any mark another colour. An AI writes the same lines.
The marks themselves are those of [`marks`](../marks/README.md), so they get into the light, the shine and the unevenness of what they lie on.

| | |
|---|---|
| in the file | `Painted` `PaintedSpot` |
| to draw it | `PaintedOn` `marks_painted` |
| the tool | `BrushGround` `brush_tool` |

- **It paints what `engine` draws from the scene**: balls, boxes, tubes and models, on the very face the mouse is over. What a
  game draws in a way of its own is not met.
- A game that does not draw with `engine` puts `brush_tool` among its tools with a `BrushGround` of its own.
