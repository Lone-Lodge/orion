# Draw a village

An island to draw on: walls, houses and roads come out of the lines, all of it can be
taken back, and the day goes from morning to night, when the windows are lit. `town.or` is
the whole of it, on the `rules`, `shape` and `render` orbs, with the land and the water as
shaders of its own. The page only adds the buttons.

```sh
orbit run examples/town/town.or                # in a window
orbit run examples/town/town.or -- count       # how much is built, and how long it takes
orbit web examples/town/town.or
python3 -m http.server -d examples/town 8099   # http://localhost:8099
```

`orbit package examples/town/town.or` makes it into a program and a page to give away.

In the window 1 to 6 choose wall, house, road, move, remove and look, Z takes back, and
the arrows left and right turn the hour. The right button turns the island and the wheel
goes nearer.

The sum that is said is the same in the page: every stone lies in the same place.
`tools/wasm_conformance.sh` checks that.
