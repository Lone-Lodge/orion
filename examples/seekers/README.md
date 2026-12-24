# Find the way

A village where sixty wooden figures make for a flag. It stands behind a wall without a gate, so
they gather outside. Blow a hole in it and they go in through that, draw a new wall and they
go round it or through its gate, move the flag and they follow. A slider turns time back.
`path` finds the ways, `motion` walks them, `fracture` breaks the walls and `rules` builds
new ones; the page only adds the buttons.

```sh
orbit run examples/seekers/seekers.or                # in a window
orbit run examples/seekers/seekers.or -- count       # how long a step takes, and the sum of all places
orbit web examples/seekers/seekers.or
python3 -m http.server -d examples/seekers 8099      # http://localhost:8099
```

In the window 1 to 4 choose flag, bomb, wall and look, Z goes a second back, and the arrows up
and down make more figures or fewer. The right button looks around and the wheel goes nearer.

The sum is the same in the page: `tools/wasm_conformance.sh` checks that.
