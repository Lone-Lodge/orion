# Break the dam

A lake behind a stone dam, and a village under it. Blow a hole in the dam: the water tears the
hole open, takes along what came loose, floods the valley, puts out what burns and brings down
houses. Or let water into the lake until it runs over. It tries the orb `water` together with
`fracture`, `terrain`, `rules`, `vfx`, `physics` and `render`.

```sh
orbit run examples/dam/dam.or              # a window: 1 bomb, 2 water, 3 fire, 4 look, N a new dam, R from the start
orbit run examples/dam/dam.or -- count     # dam after dam, how long a step takes, and the sum of it all
orbit web examples/dam/dam.or
python3 -m http.server -d examples/dam 8099  # http://localhost:8099
```

Up and down let more or less water into the lake. What runs, burns and falls is worked out on
the processor, the same every time and the same in a page.
