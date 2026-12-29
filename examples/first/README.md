# The first game

What [`docs/FIRST_GAME.sv.md`](../../docs/FIRST_GAME.sv.md) ends with: a small town at dusk, and
lanterns to light. `lyktorna.or`, `scenes/start.scene` and `ui/lanterns.ui` are written by `tools/first_game.py` out of the
guide, so change it there.

```sh
cd examples/first && orbit run
```

`models/lantern.glb` is made by `lantern.py` in Blender (`blender -b -P lantern.py`), and `chime.wav` by
`chime.py`.

Who is steered moves by recordings of real people: the data was obtained from mocap.cs.cmu.edu, and the
database was created with funding from NSF EIA-0196217.
