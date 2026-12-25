# Windy day

A shore in the wind: flags on poles, a banner between two posts, washing on a line, people in
cloaks, and a boat that its sail pulls. Pull the cloth until it tears, cut it, throw balls at
it, lead the people about, and change how hard it blows and which way. `cloth` moves all that
is cloth, `motion` the people, `physics` the balls, and `render` draws it.

```sh
orbit run examples/windy/windy.or                # in a window
orbit run examples/windy/windy.or -- count       # how long a step takes, and the sum of all places
orbit web examples/windy/windy.or
python3 -m http.server -d examples/windy 8099    # http://localhost:8099
```

In the window 1 to 4 choose pull, cut, throw and look, R mends all the cloth, the arrows up
and down change how hard it blows, and left and right the way. The right button looks around
and the wheel goes nearer.

The sum is the same in the page: every thread is in the same place.
`tools/wasm_conformance.sh` checks that.
