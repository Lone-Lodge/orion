# How the horse is made

`kits/stallion/horse.flesh` comes from here. Nobody needs to run it to use it.

```sh
python3 -m venv /tmp/v && /tmp/v/bin/pip install bpy numpy scipy numba trimesh libigl
cd tools/horse && /tmp/v/bin/python bake.py <horse_head.gltf> ../../kits/stallion/horse.flesh    # a minute and a half
```

`horse_head.gltf` is [horse_head](https://polyhaven.com/a/horse_head) by Tina at Poly Haven, CC0 1.0. All else is made from numbers here.

1. `anatomy.py` is the horse: its joints, and every bone and muscle as a line with a width and a thickness. Change
   the horse here.
2. `form.py` says how far any place is from all of that together.
3. `skin.py` lays a skin over it: drawn tight over narrow hollows, with fat under it, the head and the hooves put on.
4. `rig.py` binds the skin to the bones. Then it holds the body in 130 ways by chance, puts it together anew in each, and
   learns what every muscle does to every corner.
5. `bake.py` and `bake_flesh.py` make it coarser twice and write the file, which `read_flesh` in `orbs/flesh` reads.

`bake.py <head> <out> .008 60` is a draft in 40 seconds.
