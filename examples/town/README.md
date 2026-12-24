# Draw a village

An island to draw on: walls, houses and roads come out of the lines, and all of it can be
turned back in time. `town.or` is the whole of it, on the `rules`, `shape` and `math`
orbs; the page only draws the pieces and says where the finger is.

```sh
orbit run examples/town/town.or         # how much is built, and how long it takes
orbit web examples/town/town.or
python3 -m http.server -d examples/town 8099       # http://localhost:8099
```

The sum it says is the same in the page: every stone lies in the same place.
`tools/wasm_conformance.sh` checks that.
