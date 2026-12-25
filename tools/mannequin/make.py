"""Makes orbs/mannequin/ask.manne, embla.manne and bjorn.manne again, or with `clothes` those of orbs/clothes.

python3 tools/mannequin/make.py <folder with MakeHuman's files> [ask|embla|bjorn] [clothes]

See README.md here for which files, and what has to be installed."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ORBS = os.path.join(HERE, "..", "..", "orbs")
BODIES = {
    "ask": ("male", 0.55, -0.25, dict(hs=0.97)),
    "embla": ("female", 0.55, -0.25, dict(hs=0.97, jaw=0.92)),
    "bjorn": ("male", 0.9, 0.2, dict(hs=1.0, jaw=1.1, legs=1.02)),
}


def main():
    names = [a for a in sys.argv[2:] if a in BODIES]
    worn = [a for a in sys.argv[2:] if a == "clothes"]
    if len(names) != 1:
        # One process each: Blender keeps what it has made.
        made = [subprocess.Popen([sys.executable, __file__, sys.argv[1], name, *worn]) for name in names or BODIES]
        sys.exit(max(p.wait() for p in made))
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = names[0]
    sex, muscle, weight, more = BODIES[name]
    bare = os.path.join(ORBS, "mannequin", name)
    if worn:
        import clothes

        more = {k: v for k, v in more.items() if k != "legs"}
        clothes.clothed(sex, muscle, weight, os.path.join(ORBS, "clothes", name), bare, **more)
    else:
        import rig

        rig.made(sex, muscle, weight, bare, **more)


main()
