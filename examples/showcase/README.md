# Orion Showcase

What the engine can do, one room for each subject and one scene file for each room. The room of materials is
the first, with six numbered stands: shiny to matte, metals, surfaces made of text, layer on layer, glass, and
light that goes in.

```sh
orbit run examples/showcase/showcase.or             # in a window
orbit package examples/showcase/showcase.or web     # a page
orbit run examples/showcase/showcase.or -- check    # pulls every slider and changes the text, without a window
```

Walk with W A S D or the left stick, look with the mouse, or press `<` and `>` to be led from stand to stand (1 to 6 on a
keyboard). Pull the slider on a sign. **Visa texten** shows the lines of the stand in the scene: change one, and the room
is changed at once. **Mät kostnad** draws the room with and without the stand and says how many ms of the graphics card
the stand costs.

| | |
|---|---|
| `showcase.or` | starts it: how one walks, pulls, reads, measures. Begin here |
| `stands.or` | what a stand and its slider are, and what they change |
| `scenes/stand.scene` | the stand itself, a `template` for all rooms |
| `scenes/materials.scene` | the room of materials: everything in it, and how it looks |
| `recipes.or` | the materials, each a few lines run on the card, for [`material`](../../orbs/material) |
| `forms.or` | the curved back of a stand and its frame |

Nothing here draws. What stands in a scene is drawn by [`engine`](../../orbs/engine).

To use one stand in a game of your own, copy its lines out of the scene, and `stand.scene` with them.
