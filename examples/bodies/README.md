# Ask, Embla and Björn

A yard to try the three bodies of [`mannequin`](../../orbs/mannequin) in. Choose one, its colours, and whether it is
a person in [`clothes`](../../kits/clothes) or a mannequin, and run, jump, climb the high wall, carry and throw the crates, fall and get up again. Others are
out for a walk around it, and two stand and look on: their eyes follow you, and they are afraid for you when you fall.
The faces are those of [`face`](../../orbs/face), put on by [`folk`](../../orbs/folk). On a phone those out for a walk are mannequins.

```sh
orbit run examples/bodies/bodies.or            # in a window
orbit web examples/bodies/bodies.or
python3 -m http.server -d examples/bodies 8099   # http://localhost:8099
```

W A S D, shift, space, E, F and C, a pad, or two thumbs. They walk, run and fall by the rules of
[`motion`](../../orbs/motion), [`hero`](../../orbs/hero) and [`physics`](../../orbs/physics).
