# svg

Reads a `.svg` drawing and paints it as a picture of any size, so that a form drawn once is sharp on every screen.

```orion
choose read_svg(embed "tree.svg", 3):          # three pixels for each number of the drawing
    ok(tree) then use_it(tree.image)            # an `Image`, as `read_png` gives one
    error(why) then log_error(why)
```

`left`, `top`, `wide` and `high` say where the picture lies in the numbers of the drawing. Draw with 0, 0 where the thing stands
or turns, and it can be put in its place without a table beside it.

| | |
|---|---|
| `read_svg`, `Svg` | a whole file |
| `outline_lines` | one outline, what stands after `d=`, as lines from `x, y` to `z, w`: `ui` draws its signs from it |

- **It reads** `path` with all of its letters, `rect` with round corners, `circle`, `ellipse`, `line`, `polyline`, `polygon`, `g`, `transform`,
  `style`, `fill`, `stroke` and its width, `opacity`, colours as `#rgb`, `#rrggbb` and by name, and `linearGradient`.
- **It leaves out** words, pictures, masks, filters, round blends and what `use` points at.
- A blend is spread by half a step of a byte, so that a large quiet one has no bands.
- It paints on the processor. Do it once, when the game starts, and keep what comes out.
