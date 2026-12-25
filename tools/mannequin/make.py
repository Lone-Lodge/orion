"""Makes orbs/mannequin/ask.manne, embla.manne and bjorn.manne again, or with `clothes`, or one of the tops, those of kits/clothes.

python3 tools/mannequin/make.py <folder with MakeHuman's files> [ask|embla|bjorn] [clothes|sweater|shirt|jacket]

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


# Who wears clothes is somebody one could meet, and not built as a hero.
PEOPLE = {
    "ask": ("male", 0.2, -0.15, dict(hs=0.97, ideal=0.3)),
    "embla": ("female", 0.15, -0.25, dict(hs=0.97, ideal=0.3)),
    "bjorn": ("male", 0.45, 0.35, dict(hs=1.0, ideal=0.3)),
}

TOPS = ["sweater", "shirt", "jacket"]


def main():
    names = [a for a in sys.argv[2:] if a in BODIES]
    worn = [a for a in TOPS if a in sys.argv[2:] or "clothes" in sys.argv[2:]]
    if len(names) != 1 or len(worn) > 1:
        # One process each: Blender keeps what it has made.
        for top in worn or [None]:
            to_make = [
                [sys.executable, __file__, sys.argv[1], name, *([top] if top else [])] for name in names or BODIES
            ]
            made = [subprocess.Popen(line) for line in to_make]
            if any([p.wait() for p in made]):
                sys.exit(1)
        return
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = names[0]
    sex, muscle, weight, more = BODIES[name]
    bare = os.path.join(ORBS, "mannequin", name)
    if worn:
        import clothes

        sex, muscle, weight, more = PEOPLE[name]
        clothes.clothed(sex, muscle, weight, os.path.join(HERE, "..", "..", "kits", "clothes", f"{name}_{worn[0]}"), worn[0], **more)
    else:
        import rig

        rig.made(sex, muscle, weight, bare, **more)


main()
