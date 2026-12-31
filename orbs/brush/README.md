# brush

Moss, mud, dust, soot, cracks, water, blood and plain paint, painted by hand on what stands in a scene: what the brush does in the
picture, and what it leaves in the scene's file. One takes it as a ball in the tool **Material**, from [`coating`](../coating/README.md).

- **`[` and `]`** make the brush smaller and larger. Until then it is as large in the picture near as far away.
- **Esc**, or the same ball again, gives the hand back. One turns the view with the other button meanwhile.
- One stroke is one thing in the scene, under the thing it began on: it goes where that goes, and one Ctrl Z takes it away.

```
thing wall:
    form = box(4, 3, 0.2)
    thing moss:
        painted = (mark: "moss", wide: 0.4, much: 0.8, spots: [(at: (0, 1, 0.1), facing: (0, 0, 1))])
```

`wide` is from the middle of a spot to its edge, in metres, and `colour` gives any mark another colour. An AI writes the same lines.
The marks themselves are those of [`marks`](../render/docs/marks.md), so they get into the light, the shine and the unevenness of what they lie on.

| | |
|---|---|
| in the file | `Painted` `PaintedSpot` |
| to draw it | `PaintedOn` `marks_painted` |
| what it paints on | `BrushGround` `brush_meets` |
| for the tool | `BrushNow` `brush_now` `set_brush` `paint_strokes` `paint_spot` |

- **It paints what `engine` draws from the scene**: balls, boxes, tubes and models, on the very face the mouse is over.
- **A game that draws in a way of its own** says what a ray meets with `brush_meets`, as the castle in Bramblewick does for its walls and
  roofs. Without it the brush falls on the boxes of the things.
