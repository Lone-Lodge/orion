# A field of stones

670 stones, shells and pillars, each with more than a hundred thousand triangles: close to a
hundred million in all, and one can go right up to every one of them. `stones.or` is the
whole of it. `in_pieces` in the orb `detail` cuts each model in pieces that get coarser step
by step, `fine_model` in `render` puts them on the graphics card, and the card draws the
pieces that are fine enough where they stand.

```sh
orbit run examples/stones/stones.or                # in a window
orbit web examples/stones/stones.or
python3 -m http.server -d examples/stones 8099     # http://localhost:8099
```

In the window the mouse turns and the wheel goes nearer, left and right turn the hour, up
and down say how many pixels off a piece may be, and P shows the pieces, each in a colour.
