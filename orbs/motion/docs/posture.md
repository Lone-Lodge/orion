# posture

What is put right in how a figure moves. A move is most often good as it is, but for a hand that does not reach the ledge. This
lays such things on the finished pose, just before it is drawn: where the figure goes and what it runs into is as before.

```
thing hero:
    walks = true
    posture = (touches: [(move: "climb", part: "left hand", by: (0, 0.03, 0.05), turned: (0, 0.1, 0))], mixes: [(move: "walk", with: "carry", much: 0.4, arms: true)])
```

| in `touches` | |
|---|---|
| `move` | one of `move_names`: stand, crouch, walk, run, sprint, sneak, jump, land, climb, climb over, slide, swim, float, carry. `"every"` is all of them |
| `part` | one of `parts_of_body`: hands, feet, elbows and knees, each `left` or `right`, and head, chest, hips |
| `by` | how far it is moved, for somebody 1.75 metres tall: x to its left, y up, z ahead |
| `turned` | how it is turned: the axis in the part itself, as long as the turn is in parts of a whole one |
| `bent` | how closed the fingers of a hand are: 0 is straight, 0.5 over an edge, 1 a fist |
| `when` | where in the move, 0 to 1, and softly on each side of it. Without it, all through the move |

| in `mixes` | |
|---|---|
| `move` `with` | in that move there is something of the other one |
| `much` `arms` | how much of it, 0 to 1, and whether only the arms have it |

[`adventure`](../../character/docs/adventure.md) reads it from the scene. A game with figures of its own does this:

```orion
worn = worn_on(worn, MoveMoment{move: "walk", share: stride_share(f.build, pose, f.ahead)}, dt)   # in a step
pose = held_so(pose, f, how, worn)                                                                # to draw it
```

- Feet stay where they stand when the hips or the back are moved, and so do hands that hold on to something, as in a climb. Other hands go with the back.
- From one move to another it goes over in a fifth of a second.
- The numbers are for any `Build`, large or small, on two legs.

| | |
|---|---|
| what is written | `Posture` `PostureTouch` `MoveMix` `no_posture` `with_touch` `touch_of` `without_touches` `other_side_of` |
| where in a move | `MoveMoment` `PostureWorn` `not_worn` `worn_on` `stride_share` `move_names` |
| on a pose | `held_so` `turn_at` `parts_of_body` `part_place` `part_turned` `turn_told` `turn_as_told` `as_by` |
| moves to look at | `shown_in` `move_seconds` |

The tool that writes it is [`animate`](../../editor/docs/animate.md).
