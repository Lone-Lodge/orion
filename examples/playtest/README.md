# The engine plays by itself

Does the bridge hold ten people, and can one get to the flag? `tester` plays a hundred worlds
with people on a hanging bridge, and shows the one that fell soonest. On a board of squares it
looks for the way to the flag, and for places one cannot get out of: draw in the board, and it
looks again. `tester`, `physics`, `world` and `math`.

```sh
orbit run examples/playtest/playtest.or     # what the tester found, and how fast it played
```

In a page:

```sh
orbit web examples/playtest/playtest.or
python3 -m http.server -d examples/playtest 8099      # http://localhost:8099
```

The page has an Orion of its own on each core, and gives every one a world at a time.
