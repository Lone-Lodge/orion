# A rocket that sees its futures

Before it moves, the rocket tries 48 ways to go on from where it is, and takes the best one.
Beside it the engine guards three goals in 100 worlds, and tells at once when a change breaks
one: more gravity, less fuel, a stone in the way. It uses only `tester`.

```sh
orbit run examples/futures/futures.or     # how it lands, how fast it thinks, what a change breaks
```

In a page:

```sh
orbit web examples/futures/futures.or
python3 -m http.server -d examples/futures 8099      # http://localhost:8099
```

Stop time to see the futures, and tap one to follow it. Drag the pad and the stones. Tap a
goal that broke to see the world that broke it.
