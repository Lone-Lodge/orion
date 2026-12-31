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
| `subtitles()` | how large what is said stands in letters, 0 for not at all. `subtitle` in `widgets` asks, and then the menu has a row for it |
| `show_subtitles(size)` | from now on so large |
| `see_apart(weak)` | all that is shown, the menus too, in colours that who sees 1 red, 2 green or 3 blue badly tells apart. 0 is off |
| `is_eased(name)` | whether anything has asked for that one yet |

The names that the menu knows are `shake` (asked by `camera` and `flat`), `flash` (by `scenery`) and `pad` (by `grip`).
