# Rules that meet

A glade with wooden figures, a pond, hay and barrels, where fire, rain, lightning, frost and
wind meet. Fire spreads and rain puts it out, lightning jumps between those who are wet, who
is frozen shatters when hit, and barrels do what barrels do. None of that is in the program:
it stands in [`magic.rules`](magic.rules), and can be changed while it runs. It tries the orb
`ability` together with `motion`, `physics`, `vfx` and `render`.

```sh
orbit run examples/magic/magic.or              # a window: 1 to 7 choose, 8 asks why, F fights, Z goes back
orbit run examples/magic/magic.or -- count     # how long a step takes, and the sum of all there is
orbit web examples/magic/magic.or
python3 -m http.server -d examples/magic 8099  # http://localhost:8099
```

`follow_news` in `magic.or` makes what the rules tell of happen, and `let_fly` shows it.
The sum is the same in the page; `tools/wasm_conformance.sh` checks that.
