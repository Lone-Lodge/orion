# The lantern wood

A small wanderer with a lamp in a wood, with a cave under it. All of it is in the plane:
[`flat`](../../orbs/flat) draws it, [`shine`](../../orbs/shine) lights it, [`tiles`](../../orbs/tiles) is the ground
and who runs there, and [`physics`](../../orbs/physics) moves crates, lamps and the bridge. There is no
picture file: the kit [`lampwood`](../../kits/lampwood) paints every picture when it starts.

```sh
orbit run examples/lantern/lantern.or                # in a window
orbit run examples/lantern/lantern.or -- count       # how long a step takes
orbit web examples/lantern/lantern.or
python3 -m http.server -d examples/lantern 8099      # http://localhost:8099
```

| | keys and mouse | pad | fingers |
|---|---|---|---|
| go | A D | left stick | left thumb |
| jump | space | south | Hopp |
| throw a light | F, or press | west | Ljus, or press |
| dig and build | press | | press on the right half |
| down through the bridge | S | left stick down | left thumb down |

Under "Mer" are the clock and the fireflies, up to a hundred thousand of them. The card moves them, and
each of them is a lamp.
