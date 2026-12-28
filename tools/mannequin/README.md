# How the mannequins are made

`orbs/mannequin/*.manne` come from here. Nobody needs to run it to use them.

```sh
python3 -m venv /tmp/v && /tmp/v/bin/pip install bpy scipy
/tmp/v/bin/python tools/mannequin/make.py <folder>            # a minute and a half
/tmp/v/bin/python tools/mannequin/make.py <folder> clothes    # the same three in clothes, eight minutes
```

`<folder>` holds files from `makehuman/data` in
[makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman): `3dobjs/base.obj`, and the targets
that `shape` in `body.py` asks for, where the proportions have `prop-` put first. Those files are CC0 1.0, by
MakeHuman's own LICENSE.md. No code of MakeHuman's is used, and nothing of anybody else's mannequin.

1. `body.py` mixes a body of a sex, muscle and weight, with its joints.
2. `skin.py` makes one closed skin of it: no eyes, no mouth, calm feet and belly.
3. `head.py` draws the head out to a helmet that is only worked out.
4. `panels.py` says where every panel and seam is, from the joints, so any body gets them.
5. `cut.py` cuts the skin along their rims, lifts them, lays a list of rubber round each and digs the seams.
6. `rig.py` binds each corner to four bones at the most: what is hard follows one, and what lies between is
   filled in as heat spreads. `mark` puts the stars on the chest. Then it is made coarser twice, and the shade in every fold is worked out.

`clothes.py` takes somebody of ordinary build (`PEOPLE` in `make.py`), cuts a sweatshirt, a T-shirt or a jacket and trousers
out of that body, draws them wide, and lets Blender's cloth fall on it. Then
the seams are sewn, and all of it gets the weights of the skin that is nearest.

## Orion

`orion/make.sh <folder with MakeHuman's files>` makes `orion_body()`, in about 3 minutes: `body.py` the smooth shape, `cage.py` the
mesh of only quads that bends, with five rings at each elbow and knee, `paint.py` the lines and joints, baked into a picture,
`bones.py` which bone holds what, and `engine.py` the two files. It also needs `scikit-image` and `pillow`.
