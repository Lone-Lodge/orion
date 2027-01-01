# dial

A line in the code says that a value may be turned while the program runs. Nobody builds sliders and buttons for a test again.

```orion
wind = dial("wind", 3, 0, 10)                        # 3 until it is turned, 0 to 10
if dial_switch("shadows", true): draw_shadows(s)
sky = dial_choice("sky", ["day", "evening", "night"])
if dial_press("again"): g = new_game()
```

The value goes back to where the line stands, so what is turned is seen at once. It is grouped by the orb or the file it
stands in, by itself. The first run of the line makes the dial, so a part of the program that nobody has come to has none yet.

| | |
|---|---|
| in the code | `dial` `dial_switch` `dial_choice` `dial_press` |
| for who turns them | `dials` `turn_dial` `Dial` `DialKind` |
| to measure each value in turns | `compare_dial` `dial_to_compare` `dial_compared` |
| in words | `ask_dials` |

## Who turns them

- **You**, with the orb [`palette`](../../editor/docs/palette.md): one key, or a small button on a telephone.
- **A terminal or an AI**: `orbit ask dials`, `orbit ask dial wind 5`, `orbit ask compare sky`, in a program with a
  [`live_link`](live_link.md).
- **Whoever works on a page**, through its database: see the end of [`meter`](../../profiling/docs/meter.md).

All use the same names, and none of it is in the code that has the dial.

## Watch out for

- **A name is a dial for a whole file.** The same name on two lines in it is one dial, with the ends of the first line that ran.
- **The name is written out**, not made with `{}`: each new text would be a new dial. There is room for 512.
- When you have found the value, write it in the code and take the line away. A dial costs a few nanoseconds each time, so
  read it once for a picture and not once for each leaf.
