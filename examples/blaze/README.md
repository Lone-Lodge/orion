# Set fire to a village

A few houses at dusk to light, put out with water and blow up. Smoke and flames go with the
wind and round the walls, wood catches from what burns beside it, and what has burnt for long
falls in. It tries the orb `vfx` together with `rules`, `fracture`, `physics` and `render`.

```sh
orbit run examples/blaze/blaze.or              # a window: 1 fire, 2 water, 3 bomb, 4 look, R from the start
orbit run examples/blaze/blaze.or -- count     # how long a step takes, and the sum of all places
orbit web examples/blaze/blaze.or
python3 -m http.server -d examples/blaze 8099  # http://localhost:8099
```

What burns, spreads and falls is worked out on the processor, the same every time. Only what
is seen of it is on the graphics card: `let_fly` in `blaze.or` says where, and `vfx` does the rest.
