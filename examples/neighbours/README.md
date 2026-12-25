# Neighbours

A village where fires break out, and those who live there see it, tell each other, fetch
water, hand on the buckets, and remember who lit it. None of that is in the program. What
burns and what puts it out stands in [`village.rules`](village.rules), and what they care
about in [`village.minds`](village.minds); both can be changed while it runs. It tries the orb
`mind` together with `ability`, `path`, `motion`, `vfx` and `render`.

```sh
orbit run examples/neighbours/neighbours.or              # a window
orbit run examples/neighbours/neighbours.or -- count     # how long a step takes, and the sum of all there is
orbit web examples/neighbours/neighbours.or
python3 -m http.server -d examples/neighbours 8099       # http://localhost:8099
```

Light the hay with Rut, in the red hat, and see who comes to scold. Lightning is
nobody's fault. Ask somebody, and it tells why it does what it does.

The sum is the same in the page; `tools/wasm_conformance.sh` checks that.
