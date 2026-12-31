# wilds

Makes the animals of [`wildlife`](../../kits/wildlife/README.md), the figures of [`horde`](../../kits/horde/README.md) and the stone of [`kings`](../../kits/kings/README.md). Needs Python with
numpy, scipy, numba, trimesh, scikit-image and fast-simplification, and Blender's `bpy` for the figures.

```sh
python animals.py deer ../../kits/wildlife               # or wolf: bones, muscles and hide, about 35 seconds
python figures.py UAL1.glb UAL2.glb ../../kits/horde king  # or knight, rotling: about a minute each
python figures.py UAL1.glb UAL2.glb ../../games/darkwood warden  # eleven minutes and much memory: its picture is four times as large
python kings.py ../../kits/kings                          # two minutes
```

- `UAL1.glb` and `UAL2.glb` are Quaternius' Universal Animation Library 1 and 2, standard (CC0): the skeleton and the movements.
- `anatomy.py` has the bones and muscles of each animal, `form.py` lays the hide over them, `skin.py` and `rig.py` tie it to the bones.
- `figures.py` builds each figure out of round shapes that melt together, and paints it by where they are.
- `kings.py` hews the seated kings, arches, walls, stair and paving, and works out how open each place in them is to the sky.
