# Ask, Embla and Björn

A yard to try the three bodies of [`mannequin`](../../orbs/mannequin) in. Choose one, its colours, and whether it is
a person in [`clothes`](../../orbs/clothes) or a mannequin, and run, jump, climb the high wall, carry and throw the crates, fall and get up again. Others are
out for a walk around it, and two stand and look on: their eyes follow you, and they are afraid for you when you fall.
The faces are those of [`face`](../../orbs/face), put on by [`folk`](../../orbs/folk). On a phone those out for a walk are mannequins.

```sh
orbit run examples/bodies/bodies.or            # in a window
orbit web examples/bodies/bodies.or
python3 -m http.server -d examples/bodies 8099   # http://localhost:8099
```

W A S D, shift, space, E, F and C, a pad, or two thumbs. On flat ground they move as people were
recorded, by [`mimic`](../../orbs/mimic) and the recordings of [`examples/mimes`](../mimes), and otherwise by the rules of
[`hero`](../../orbs/hero), [`motion`](../../orbs/motion) and [`physics`](../../orbs/physics). `mix_pose` goes softly from one to the other.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created
with funding from NSF EIA-0196217.
