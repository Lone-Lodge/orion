# How the mannequin is made

`orbs/mannequin/orion.manne` and `orion.png` come from here. Nobody needs to run it to use them.

```sh
python3 -m venv /tmp/v && . /tmp/v/bin/activate && pip install bpy scipy scikit-image pillow
bash tools/mannequin/orion/make.sh <folder>            # three minutes
```

`<folder>` holds files from `makehuman/data` in
[makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman): `3dobjs/base.obj`, and the targets
that `shape` in `body.py` asks for, where the proportions have `prop-` put first. Those files are CC0 1.0, by
MakeHuman's own LICENSE.md. No code of MakeHuman's is used, and nothing of anybody else's mannequin.

From the scripts here `orion/` takes a body of a sex, muscle and weight (`body.py`) and one closed skin of it (`skin.py`). Then

1. `orion/body.py` shapes it after the model sheet, with `form.py` for the head, the neck and the shoes.
2. `cage.py` lays the light mesh on it: only quads, in rings that follow the muscles, five at each elbow and knee.
3. `paint.py` draws the lines and joints on a fine surface and bakes them into pictures of the light one.
4. `bones.py` says which of the 33 bones hold each corner, and bends it in four poses to see that it keeps its thickness.
5. `engine.py` makes it coarser twice and writes the two files.
