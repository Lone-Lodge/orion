# wilds

Makes the animals of [`wildlife`](../../kits/wildlife/README.md), the figures of [`horde`](../../kits/horde/README.md) and the stone of [`kings`](../../kits/kings/README.md). Needs Python with
numpy, scipy, numba, trimesh, scikit-image and fast-simplification, and Blender's `bpy` for the figures.

```sh
python animals.py deer ../../kits/wildlife               # or wolf: bones, muscles and hide, about 35 seconds
python figures.py UAL1.glb UAL2.glb ../../kits/horde king  # or knight, rotling: half a minute each
python figures.py UAL1.glb UAL2.glb ../../games/darkwood warden  # its picture is four times as large
python folk.py first.glb ../../kits/villagers/male.glb     # goes over the people of the town once more
python kings.py ../../kits/kings                          # two minutes
```

- `UAL1.glb` and `UAL2.glb` are Quaternius' Universal Animation Library 1 and 2, standard (CC0): the skeleton and the movements.
- `anatomy.py` has the bones and muscles of each animal, `form.py` lays the hide over them, `skin.py` and `rig.py` tie it to the bones.
- `host.py` says what each figure is: a free model by somebody else, where its joints are, and how it is coloured. The models lie in `$FOUND` (as standard
  `/mnt/project-files/free-models`), and who made them is in the README of the kit they go to.
- `carrion.py` builds the carrion bird out of three scans, which `scans.py` makes ready: `python carrion.py ../../kits/carrion/carrion.glb`, about a minute and a half.
- `unwoven.py` puts the red giant's skeleton together out of two more, `python unwoven.py ../../kits/unwoven/bones.glb`. `bones.py` is what the two share: bones
  set on joints, and dried, stained and cracked.
- `found.py` reads such a model, lays our bones in it however it stands, and puts all its pictures on one sheet.
- `figures.py` builds roots, gear and straps out of round shapes that melt together, paints them, and writes the figure with its movements.
- `folk.py` takes the townspeople as they were first made (`git show ef5b131:kits/villagers/male.glb`) and gives them woven cloth, round hats and hair
  that no scalp comes through. `dress.py` gives them woven edges, fur, beards, weather in the face, fingers that hang together and something to do with their hands while they wait.
- `kings.py` hews the seated kings, arches, walls, stair and paving, and works out how open each place in them is to the sky.
