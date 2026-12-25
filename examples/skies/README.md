# Weather over a farm

Bring rain, snow, wind, thunder, mist or sun, or let them follow each other. Puddles stand
on the grass, snow keeps every footprint, everybody runs for the barn when it rains, the mill
goes as fast as it blows, lightning takes the tallest tree, and fire runs with the wind
through the grass until the rain gets there. A flag and the washing hang in the same wind, and
heavier when they are wet. It tries the orbs `weather`, `scenery` and `thunder`, with `cloth`.

```sh
orbit run examples/skies/skies.or              # a window: 1 to 6 a weather, 0 as it likes, Q W E A tools, R from the start
orbit run examples/skies/skies.or -- count     # how long a step takes, and the sum of all the ground
orbit web examples/skies/skies.or
python3 -m http.server -d examples/skies 8099  # http://localhost:8099
```

`step_on` in `skies.or` is the game, and `frame` what one sees and hears of it.
