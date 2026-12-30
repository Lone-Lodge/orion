# library

What a game has to build with, each with a picture of it, as a tool on the desk of [`editor`](../editor/README.md).

A game on [`engine`](../engine/README.md) has it by itself while it is worked on: the forms everybody has, the `models` and
`materials` it gave `new_shown`, and every `template` in its scene. Nothing has to be said about them twice.

- **Press** a form, a model or a template, and it stands in the middle of the picture.
- **Press a material**, and the chosen thing wears it.
- **Drag** one into the picture, and it stands there at once, in the light of the game, and goes with the mouse over what is under
  it until it is let go. A material is worn by the thing under it while it is held there. Nothing is written before that.
- **Search** in the header with F2: `Put in crate`, `Wear moss`.

What is done is written in the scene's file, and is undone and gone through under Changes like all else.

The pictures are drawn by the card, one for each picture of the game, and only once the tool is on the desk. A game that is handed over makes none.

## For what draws the game

A game that does not draw with `engine` tells it what there is:

```orion
if library_asks():
    show_library(materials, () -> list of Good: [Good{name: "crate", kind: GoodKind.form(crate_mesh), lines: "model = \"crate\"", up: 0.5}])
```

| | |
|---|---|
| what there is | `Good` `GoodKind` (`form`, `stuff`) |
| pictures of it | `library_asks` `show_library`, or `show_goods` for a game that draws its things in a way of its own |
| the tool | `library_tool` |

`lines` is what the thing has in the scene's file, and `up` how far its middle is from what it stands on.
