# How the people of `kits/villagers` are made

Python with `bpy`, `numpy`, `scipy`, `Pillow` and `meshoptimizer`. Nothing here is needed to use them.

```sh
export MH_DATA=.../makehuman/data      # github.com/makehumancommunity/makehuman: body, targets, weights
export MH_PACK=.../makehuman-data      # MakeHuman's own skins, hair, brows and lashes, now "system assets" under CC0
export PYTHONPATH=tools/villagers

python heads.py tiles                           # heads, hands, hair
python wardrobe.py male cloth                   # clothes: cut, and let fall in Blender
python sheet.py male shirt cloth tiles          # each one coarser, laid out and baked
python props.py UAL1_Standard.glb UAL2_Standard.glb tiles   # what they hold
python atlas.py male tiles male.glb UAL1_Standard.glb UAL2_Standard.glb crowd.acts
```

The last three are Quaternius' Universal Animation Library 1 and 2, CC0, and recordings of real people from
mocap.cs.cmu.edu, packed by the orb `mimic`. `made.py` lists the movements and `people.py` the
faces.
