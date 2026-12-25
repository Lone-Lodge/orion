# A forest where every leaf is a model

12 800 oaks, birches, spruces and bushes with 300 million leaves in all, and one can go right
up to every one of them. `forest.or` is the whole of it: the orb `tree` grows and draws them,
`detail` leaves out what is too small to be seen, and `render` does light and fog.

```sh
orbit run examples/forest/forest.or                # in a window
orbit web examples/forest/forest.or
python3 -m http.server -d examples/forest 8099     # http://localhost:8099
```

In the window the mouse turns, and the wheel, W and S go forward and back the way one looks.
