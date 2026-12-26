# dress

Fills a street, a yard, a room or a glade with things that stand where somebody would have put them. The rules are a few lines
of text, and what the things look like is up to the game.

```orion
props = [prop("crate", vec3(0.9, 0.8, 0.8), true), prop("sack", vec3(0.7, 0.8, 0.7)), prop("jug", vec3(0.3, 0.5, 0.3))]
rules = try prop_rules("by wall: crate 3, sack, nothing 2\nbeside crate: sack 2, crate\non crate: jug, nothing")
all = dressed(street_setting([vec3(0, 0, 0), vec3(40, 0, 0)], 7), props, rules, 0.8, 1)
```

- **Rules** - one on each line: where, a colon, and names with how often each is chosen. `nothing` leaves a place empty.

| where | what it does |
|---|---|
| `by wall` | stands along the walls, with its back to them |
| `on wall` | hangs on them |
| `beside x` | next to an `x` on both sides, and in front of it |
| `on x` | on the tops of an `x`, in one row or two |
| `in the open` | stands inside the ring `open` |
| `across` | hangs in pieces on a line from wall to wall |
| `on the ground` | lies where one may tread on it |

- **A place** - `street_setting` from a line and how wide it is, `room_setting` from a ring and its doors. Or make a `Setting` of
  its own `walls`, what is `kept` free, the `lanes` where one walks, and what is `given` and stands there already: a stall that is
  given gets goods on it and crates beside it.
- **What comes out** - a list of `Placed`: a name, where, how it is turned and how large. Everything is laid out on y 0. In a hilly
  land, lift each by how high the ground is at its `foot`, and it stands with what is on top of it.
- **Little by little** - `new_dressing` and `dress_more` do one wall at a time. A town of 70 houses is about 200 of them, each
  under a millisecond.

Nothing that stands is inside anything else, and the same place with the same seed is always the same. To look good it has to be
cheap to draw as well: give the things to `near_and_far` in `render`, in a form with few triangles from 20 metres on.
`playset` has goods and ready rules (`dressing("market homes")`), and `examples/continent` towns and forests dressed with them.
