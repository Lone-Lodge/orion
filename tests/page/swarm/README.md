# 100,000 objects

A fountain where everybody flies, falls, bounces and is used up, and a new one takes
the place. `swarm.or` is the whole of it, on the `world` and `math` orbs.

```sh
orbit run tests/page/swarm/swarm.or       # how long a step takes, and the sum of all places
```

In a page, drawn from the very list Orion keeps the places in:

```sh
orbit web tests/page/swarm/swarm.or
python3 -m http.server -d tests/page/swarm 8099      # http://localhost:8099
```

The sum is the same on one core, on all of them and in the page.
`tools/wasm_conformance.sh` checks that.
