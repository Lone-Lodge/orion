# The square

A square on the evening of a feast, with thousands of people. They come from the streets, go
between the stalls, stand before the stage and keep out of each other's way. Call them, scare
them with a firecracker, put up fences they have to go round, or go along with one of them. A
slider turns time back. `throng` moves them and dresses them, `motion` and `physics` take care
of those who are thrown, and `market.or` is the square.

```sh
orbit run examples/market/market.or                # in a window
orbit run examples/market/market.or -- count       # how long a step takes, and the sum of all places
orbit web examples/market/market.or
python3 -m http.server -d examples/market 8099     # http://localhost:8099
```

In the window 1 to 5 choose look, call, bang, fence and go along, X takes the fences away, Z
goes a second back, and the arrows up and down make more people or fewer. The right button
looks around, the middle one moves, and the wheel goes nearer.

The sum is the same in the page. `tools/wasm_conformance.sh` checks that.
