# Ringing planks

Marbles drip on planks of stone, wood, metal and glass, and every plank sounds as it does
because of what it is made of, how long it is and where it is hit: `sound`, `physics`,
`world` and `math`. Nothing is recorded.

```sh
orbit run examples/chimes/chimes.or          # how long ten seconds take, and the sum of every sample
orbit run examples/chimes/chimes.or main play     # and then plays it
```

In a page:

```sh
orbit web examples/chimes/chimes.or
python3 -m http.server -d examples/chimes 8099      # http://localhost:8099
```

Drag out planks, move them by the middle or an end, knock on them, drag the taps, or tear it
all down. `tools/wasm_conformance.sh` checks that the page and the machine make the same
samples.
