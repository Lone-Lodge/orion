# How the person with muscles is made

`kits/brawn/ask.flesh` and `ask.manne` come from here. Nobody needs to run it to use them.

```sh
python3 -m venv /tmp/v && /tmp/v/bin/pip install bpy numpy scipy numba trimesh libigl
/tmp/v/bin/python tools/brawn/bake.py <folder> kits/brawn/ask    # half a minute
```

`<folder>` holds the files of MakeHuman that [`tools/mannequin`](../mannequin/README.md) wants, and `default_weights.mhw`. All are CC0 1.0.

1. `anatomy_of_people.py` says where each muscle is: how far down a limb, which way round it, how wide and how thick. Change
   the muscles here.
2. `man.py` takes a body of `tools/mannequin`, makes it stronger, and lays each muscle right under its skin at that place. So the
   same muscles fit another body.
3. `bake.py` makes the skin finer, digs it down between the muscles, holds the body in 130 ways by chance and learns what
   every muscle does to every corner. The learning and the file are those of [`tools/horse`](../horse/README.md).
