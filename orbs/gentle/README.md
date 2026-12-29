# gentle

What not everybody stands: a picture that shakes, light that flashes, a pad that shakes in the hand. Whoever makes such a
thing asks how much of it is wanted, and the settings menu of `engine` shows a line for each that has been asked for.

```orion
strength = 0.4 * eased("shake")      # 0.4 for most, and 0 for who has turned it off
```

| | |
|---|---|
| `eased(name)` | how much is wanted, from 0 for none to 1. It is noted that the game has such a thing |
| `ease(name, much)` | from now on so much of it |
| `is_eased(name)` | whether anything has asked for that one yet |

The names that the menu knows are `shake` (asked by `camera` and `flat`), `flash` (by `scenery`) and `pad` (by `grip`).
