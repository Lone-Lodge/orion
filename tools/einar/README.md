# tools/einar

Makes the files of `kits/einar` out of Blender Studio's Einar (CC-BY, see kits/einar/LICENSE-einar). It needs his
file (580 MB, from https://studio.blender.org/characters/einar/) and Python with `bpy`, `numpy`, `scipy`,
`pillow` and `meshoptimizer`.

```sh
python bake.py einar_release_v1.blend work 4096 | tee work.log   # 15 minutes on four cores
grep "^thing" work.log > work/things.txt
python body.py work out                                          # half a minute
cp out/einar.body ../../kits/einar/
for n in colour facing made; do cp out/${n}2048.jpg ../../kits/einar/$n.jpg; done
```

- `bake.py` puts his arms down with his own rig, makes all 191 things one, lays them on one sheet and has Blender
  work out each picture. `body.py` cuts the corners, gives each a bone, and packs the pictures.
- A thing that his rig hides is not worked out at all: it stays at nothing, 0. So the drivers go first.
- Every material calls its node tree the same name: tell them apart by pointer.
- `body.py work out shape` leaves the pictures alone.
