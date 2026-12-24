# A castle of loose bricks

450 bricks and four roofs with nothing between them but weight and grip, on the
`physics`, `world` and `math` orbs. Throw balls at it, pull a brick out, and go back in
time to before you did.

```sh
orbit run examples/castle/castle.or     # how long a step takes, and the sum of all places
```

In a page:

```sh
orbit web examples/castle/castle.or
python3 -m http.server -d examples/castle 8099      # http://localhost:8099
```

Nothing is recorded as a film: the castle is kept once a second along with what you did,
and any moment is worked out again from there. That holds since the same steps give the
same answer. `tools/wasm_conformance.sh` checks that the page and the machine agree.
