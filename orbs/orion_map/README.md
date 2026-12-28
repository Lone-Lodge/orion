# orion_map

What a name in the sources is, where it stands and what a change to it touches, in a
few lines. `orbit map` is this orb.

```sh
orbit map quat_mix          # its comment, signature, what it uses, who uses it
orbit map render.way_to     # the same, where more than one orb has the name
orbit map render            # what an orb offers, and programs that show it (orbs/render/examples)
orbit map wave height       # names and comments that have all the words
```

```
use orion_map

print_line(map_answer([map_file{path: "main.or", source: source}], ["quat_mix"]))
```

`map_facts(files, ["render"])` answers the same as values, for a page: `tools/learn.or` makes the
tab "Learn" of it.

Everything is read when it is asked. Nothing is kept, so nothing can be out of date.

Who uses a name is read from the tokens by `orion_names`, so a name in a comment, or a
local name that is spelled the same, is not a use. What only the types can tell, when two
orbs offer the name to a file that takes in neither, is marked `(or another of the name)`.
Fields are not followed: search for `.field`.
