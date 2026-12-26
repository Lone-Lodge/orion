# The winter fire

Ride down through an old spruce wood in the mist, past the opening where one sees the town, in through the gate to a market
with 300 people. Get off, walk among them, and light the fire on the square: they cheer, the lanterns come on one after the
other, it gets night, and they dance. It plays by itself, in three minutes, until somebody takes over.

```sh
orbit run examples/embers/embers.or            # in a window
orbit web examples/embers/embers.or
python3 -m http.server -d examples/embers 8099   # http://localhost:8099
```

W A S D and the mouse, Shift for a gallop, E to get on and off, F to light the fire and to greet. Thumbs or a pad do too.

Without a window: `embers shots wood fire <folder>` keeps pictures of places, and `embers play small -240 3 <folder>` plays all of
it, tells how long the worst step took, and keeps a picture 240 metres before the town and one after 3 seconds of fire.

The valley is [`kits/vale`](../../kits/vale), the wood [`kits/oldwood`](../../kits/oldwood), the horse
[`kits/saddled`](../../kits/saddled), the square [`kits/fair`](../../kits/fair) and the people [`kits/villagers`](../../kits/villagers).
All that is heard is in `embers.tune`.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
