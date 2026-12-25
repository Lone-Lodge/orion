"""Makes orbs/mannequin/ask.manne, embla.manne and bjorn.manne again.

python3 tools/mannequin/make.py <folder with MakeHuman's files> [ask|embla|bjorn]

See README.md here for which files, and what has to be installed."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "orbs", "mannequin")
BODIES = {
    "ask": ("male", 0.55, -0.25, dict(hs=0.97)),
    "embla": ("female", 0.55, -0.25, dict(hs=0.97, jaw=0.92)),
    "bjorn": ("male", 0.9, 0.2, dict(hs=1.0, jaw=1.1, legs=1.02)),
}


def main():
    if len(sys.argv) < 3:
        # One process each: Blender keeps what it has made.
        made = [subprocess.Popen([sys.executable, __file__, sys.argv[1], name]) for name in BODIES]
        sys.exit(max(p.wait() for p in made))
    import bpy
    import rig

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sex, muscle, weight, more = BODIES[sys.argv[2]]
    rig.made(sex, muscle, weight, os.path.join(OUT, sys.argv[2]), **more)


main()
