# The bay

A boat in the evening, and five lanterns to gather. Steer with the arrow keys, or hold down
a finger or the mouse where the boat should go.

```sh
cd examples/play
orbit run bay.or               # in a window
orbit run --page bay.or        # in a web page
```

Leave it running, and:

1. In `bay.scene`, write `hour = 12` instead of `hour = 17.2`, and save. It is noon.
2. In `bay.or`, make `sail` another colour, or let `eye_round` look from farther away. The
   boat is where it was, and the lanterns that were taken are still taken.
3. In another terminal:

```sh
orbit ask see red                              # where the boat is
orbit ask change red speed 20
orbit ask add . "rock new:
    at = (4, 0, -4)"
orbit ask pause
orbit ask back 200
orbit ask picture                              # build/pictures/now.png
orbit ask dial eye away 30                     # what F2 turns in the window
orbit ask go
```

The changes are in `bay.scene` afterwards.
