# Market day

A square in a town of wood, with 300 people on it, no two alike: they sell, buy, sit, watch the stage, play, talk and
carry, and there are thousands more on the squares round it. Turn the number up to 7,500.

```sh
orbit run examples/bustle/bustle.or            # in a window
orbit web examples/bustle/bustle.or
python3 -m http.server -d examples/bustle 8099   # http://localhost:8099
```

Drag to look round, go with W A S D, the wheel or two fingers, and press the ground to go there. Press somebody and
they answer. "Smäll!" is a firecracker: they run, and come back.

The people are [`kits/villagers`](../../kits/villagers), the square [`kits/fair`](../../kits/fair), and what they do comes from
the spots of the square, by [`throng`](../../orbs/throng). [`extras`](../../orbs/extras) draws them.

Their talking, waiting, offering, sitting and walking are recordings of real people from mocap.cs.cmu.edu; the database was
created with funding from NSF EIA-0196217.
