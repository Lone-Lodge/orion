# A harbour to ask

Two boats go in and out, for as long as nobody stops them. Start it, and leave it running:

```sh
cd examples/bridge
orbit run harbour.or
```

Then, in another terminal:

```sh
orbit ask things
orbit ask see gull                          # where it is now, and what the file says
orbit ask change gull sails.speed 6         # look in harbour.scene afterwards
orbit ask back 200                          # it was there 200 steps ago
orbit ask picture                           # the harbour from above, in build/pictures/now.png
orbit ask go
orbit ask stop
```

Or write something in `harbour.scene` and save it: it is in the game at once. Change the code
in `harbour.or` too, while the boats are out: the new version goes on from where they are. `orbs/bridge` tells how it works.
