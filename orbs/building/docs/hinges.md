# hinges

A door that opens for who comes, away from them, and shuts behind them.

In a game of components it comes with [`adventure`](../../character/docs/adventure.md), and the scene says which thing is a door:

```
thing door:
    at = (0, 1, 3)
    form = box((1.1, 2, 0.08))
    solid = true
    door = true
    underfoot = "wood"      # what it sounds like
```

`door = false` is a locked one, and a system that writes `true` there unlocks it.

A game that steps its own world asks for the same thing:

```orion
was = s
s = swing_door(was, off, 1.1, dt)                     # `off`: where who comes is, from the foot of the doorway
leaf = swing_leaf(s, middle, turned, 1.1)           # where the leaf is now
if swing_heard(was, s) > 0: ...                     # `hit_on("wood", n, hard)` in thuds
```

The leaf is in nobody's way while it is open: take its body out of the world as long as `s.open > 0`.

| | |
|---|---|
| the door | `DoorSwing` `swing_door` `swing_heard` |
| its leaf | `SwingLeaf` `swing_leaf` |

## What it does not do

- Open for others than the one it is told of.
- Slide, or roll up.
