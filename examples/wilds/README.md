# Draw a country

A country without end to draw on: press a hillside and a river finds its way to the sea,
drag out mountains, lakes, islands and biomes, build walls, houses and roads, and let
boulders roll. All of it can be turned back in time. `wilds.or` is the whole of it, on the
`terrain`, `rules`, `physics` and `shape` orbs; the page only draws and says where the
finger is.

```sh
orbit run examples/wilds/wilds.or       # how much is made, and how long it takes
orbit web examples/wilds/wilds.or
python3 -m http.server -d examples/wilds 8099      # http://localhost:8099
```

Drag with `Look` or use W A S D to travel, Q and E to turn. The sum it says is the same in
the page: every tree stands in the same place. `tools/wasm_conformance.sh` checks that.
