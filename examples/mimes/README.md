# Figures that move as people did

A practice hall where a [mannequin](../../orbs/mannequin) moves by motion matching ([`mimic`](../../orbs/mimic)). Press
the floor and lead it: near by it walks, far away it runs, over the hill too. The strip
shows all the recordings, where it is in them now, and every jump between them. Press the strip
and it does that recording to its end.

```sh
orbit run examples/mimes/mimes.or            # in a window
orbit web examples/mimes/mimes.or
python3 -m http.server -d examples/mimes 8099   # http://localhost:8099
```

Arrows or WASD steer it too, with shift to run. "Only rules" shows the same figure without
recordings, by `motion` alone. A `.bvh` or `.glb` of one's own is learnt and shown at once, and a
model with a shape is worn by everybody. The files never leave the browser.

- `person.glb` has 84 recordings, 277 seconds: walking, running, starting, stopping, turning,
  backwards, sideways and standing. `zombie.glb` has three.
- They come from Carnegie Mellon University's collection, free for all use, by way of Bruce Hahne's
  .bvh version. `pack.py` made the files.
- `../models/robot.glb` is RobotExpressive, see [`examples/models`](../models).

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created
with funding from NSF EIA-0196217.
