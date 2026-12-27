# Bramblewick

A castle on a crag in a lake, to look at from all sides and at every hour. The first view of a building game.

```sh
../../dist/orbit.exe run bramblewick.or
../../dist/orbit.exe package bramblewick.or web
```

- `land.or`: the crag, the shores and the mountains, as one height for each place.
- `looks.or`: how land, rock, stone, slate, glass and cloth are painted.
- `things.or`: cobbles, lanterns, landing, boat, flags, birds and ivy.
- `bramblewick.or`: what stands where, the hand and the picture.

The castle itself is the kit [`castle`](../../kits/castle).

Pictures without a window, one for each six words after the size (hour, turned, tilt, far, place, detail):
`bramblewick still 1280 720 view 16.3 0.55 0.13 108 0 full` writes `view.png`.

With `full`, take one picture each run: a software card runs out of room for more.
