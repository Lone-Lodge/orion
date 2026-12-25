# Figures in a glade

A glade full of mannequins and some wooden dogs. They walk about by themselves, go where you
point, climb the stairs, and fall and get up again when a ball hits them. A slider turns
time back. `motion` moves them, `physics` knows who was hit, `render` draws them, and
`figures.or` says who goes where; the page only adds the buttons.

```sh
orbit run examples/figures/figures.or                # in a window
orbit run examples/figures/figures.or -- count       # how long a step takes, and the sum of all places
orbit web examples/figures/figures.or
python3 -m http.server -d examples/figures 8099      # http://localhost:8099
```

In the window 1 to 3 choose lead, throw and look, Z goes a second back, and the arrows up
and down make more figures or fewer. The right button looks around and the wheel goes
nearer.

The sum is the same in the page: every bone is in the same place.
`tools/wasm_conformance.sh` checks that.
