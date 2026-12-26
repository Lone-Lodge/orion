# Orion Showcase

What the engine can do, a room for each subject and a scene file for each room. One walks from room to room, and what is
shown stands free in the room the way that suits it, behind a low desk with a number and a slider.

- **1 Material** - shiny to matte, metals, surfaces made of text, layer on layer, glass, light that goes in.
- **2 Ljus** - shadows, red green and blue, light that bounces, what glows.

```sh
orbit run examples/showcase/showcase.or             # in a window
orbit package examples/showcase/showcase.or web     # a page
orbit run examples/showcase/showcase.or -- flaws    # what flickers and trails at each stand, and why
orbit run examples/showcase/showcase.or -- check    # pulls every slider and changes the text, without a window
```

Walk with W A S D or the left stick, look with the mouse, or press `<` and `>` to be led from stand to stand (1 to 9 on a
keyboard). Pull the slider on a desk. **Visa texten** shows the lines of the stand in the scene: change one, and the room
is changed at once. **Mät kostnad** draws the room with and without the stand and says how many ms of the graphics card
the stand costs.

| | |
|---|---|
| `showcase.or` | starts it: how one walks, pulls, reads, measures. Begin here |
| `stands.or` | what a stand and its slider are, what they change, and the way between the rooms |
| `scenes/stand.scene` | the stand itself, a `template` for all rooms |
| `scenes/materials.scene` `scenes/light.scene` | the rooms: everything in them, how it looks, and the floors one can walk on |
| `recipes.or` | the materials, each a few lines run on the card, for [`material`](../../orbs/material) |

Nothing here draws. What stands in a scene is drawn by [`engine`](../../orbs/engine).

To use one stand in a game of your own, copy its lines out of the scene, and `stand.scene` with them.

A new room is a file beside the others, put to them in `with_light` in `showcase.or`.
