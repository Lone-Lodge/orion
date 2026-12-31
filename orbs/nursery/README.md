# nursery

Shapes a plant of the orb [`flora`](../foliage/docs/flora.md) while one looks at it: its parts as a constellation, sliders for the
chosen part, leaf forms, colours, the style it is drawn in, and the recipe as text. Every change is a change in a text, so what
a person pulls at and what an AI writes are the same thing.

As the tool "Plants" in the engine's [editor](../editor/README.md), for a game whose scene has plants (see
[`garden`](../foliage/docs/garden.md)). These lines are all it takes, and F1 opens it:

```orion
use engine
use foliage
use nursery
```

Press a plant, or drag it into the picture, where it stands as it is to be while it is still held. It puts one or hundreds
there, in the style one chooses, and shapes the one that is chosen. What is shaped lands
in `<kind>.plant` and `<style>.style` beside the game, and the running game follows. "Make a kind of its own" leaves the others
of its kind as they are.

In a panel of your own: show `bed_parts(b, shape)`, and give what is done with them to `tended`.

| | |
|---|---|
| a plant that is shaped | `Bed` `new_bed` `with_source` `with_style` |
| a panel | `bed_parts` `BedPart` (`shape`, `colours`, `look`, `lines`) `tended` `Tend` |
| in the editor | `plants_tool` |

- `Bed.source` is the recipe, to keep in a `.plant` file, and `Bed.style_source` the style, for a `.style`. `Bed.made` goes up
  when the plant must be grown anew.
- A fault in the text is said in the panel, and the plant stays as it was.
