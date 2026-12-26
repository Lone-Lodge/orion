# Gnomes that dance

Hundreds of gnomes dance in rings round a spruce at dusk, and no two are alike. They are one model
from Blender, read by [`glb`](../../orbs/glb): its shape keys make each of them somebody, the card
bends them while it draws, and those far away are drawn from coarser versions that `glb` makes
by itself when the program starts.

```sh
orbit run examples/gnomes/gnomes.or            # in a window
orbit web examples/gnomes/gnomes.or
python3 -m http.server -d examples/gnomes 8099   # http://localhost:8099
```

Drag to look around, and pinch or scroll to go nearer. Press a gnome, and it turns and waves; press
beside them to go back. "Hurra!" has all of them cheer, from the tree and outwards, and the pulls
change how much there is of bellies, hats, noses and beards. The panel says how many triangles are
drawn, and how many it had been with every gnome as Blender made it.

`gnome.py` makes `gnome.glb` with Blender: `pip install bpy`, and `python3 gnome.py`.
