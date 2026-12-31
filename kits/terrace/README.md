# terrace

Pale stone with grass on top, in any size, for a course to run and jump on: terraces, ramps, gates and arches, and rows of
hills in the haze behind them. It is what `orbit new <name> 3d` is built of, and nothing of it is a picture or a model file.

`use terrace` in a game without `main` is all it takes. The scene says how large each part is, and it is firm for one who
[`walks`](../../orbs/character):

```
thing ledge:
    at = (0, 2, -8)                      # the middle of its top, where one stands
    terrace = (size: (4, 1, 3), grass: true)
thing ramp:
    at = (0, 2, -8)                      # the middle of its upper edge; it comes down two metres on five, towards z
    terrace = (size: (3, 1, 0), falls: (2, 5))
thing gate:
    at = (0, 5, 0)
    terrace = (size: (6, 5, 4), door: (1.6, 2.6))
thing over:
    arch = (reach: 9, thick: 1.2)
thing far:
    at = (0, -14, 0)
    hills = (near: 170, high: 34)
```

| | |
|---|---|
| `terrace` | `size` is how wide, high and deep. `grass` gives it a soft edge that hangs over the stone, `falls` makes it a ramp, and `door` a gate with round corners, so wide and high |
| `arch` | half a ring: `reach` is from the middle to its inner side, `thick` how high the stone is, `deep` how deep |
| `hills` | `rows` of them all round, 4 when it is not said, the first `near` metres away |

`turned` turns them as all else in a scene. A door of (1.8, 1.5) wants one to crouch: its top is round for who walks too, so make it wide.

A program with a drawing of its own makes the same with `yard_of(parts)`, draws `yard_seen(yard)`, and gives `yard_pieces(parts)`
to `physics` or `adventure`. The parts are made with `part_of`.

- All stone is five draws on the card, however much there is of it. The one that somebody pulls at in the editor is by itself while they do, and the rest is left as it is.
- A ramp or a gate wears no grass.
