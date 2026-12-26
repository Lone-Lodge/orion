# A hall of light

A hall of columns in the grass to look at light in: beams between the columns, a floor that
shines when it is wet, gold and silver that mirror what stands around them, and fires that
are lit when it gets dark. `hall.or` is the whole of it, on the `render` and `shape` orbs.
The page only adds the sliders.

`hall.config` says what it chooses of the engine, and the button in the corner opens a menu
where all of it can be changed: how much a picture may cost and each part of it, the wind and
the fires, and which key does what. The yellow lines are what the changes would look like in a file.

```sh
orbit run examples/hall/hall.or                # in a window
orbit web examples/hall/hall.or
python3 -m http.server -d examples/hall 8099   # http://localhost:8099
```

In the window the mouse turns and the wheel goes nearer, left and right turn the hour, up
and down the haze, F lets the fog in and W wets the floor.
