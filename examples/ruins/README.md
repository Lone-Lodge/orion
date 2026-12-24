# Tear down a town

An island with walls, towers and houses that stand until you throw something at them. Draw
new ones, bomb them, and turn time back to before you did. The town comes out of a few lines
with `rules`, stands and falls with `fracture` and `physics`, and `ruins.or` puts them
together; the page only draws and says where the finger is.

```sh
orbit run examples/ruins/ruins.or         # how long a step takes, and the sum of all places
orbit web examples/ruins/ruins.or
python3 -m http.server -d examples/ruins 8099      # http://localhost:8099
```

The sum is the same in the page: every stone falls to the same place.
`tools/wasm_conformance.sh` checks that.

The page reckons in a worker, beside what it draws: however much falls, one can look around.
