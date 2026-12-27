# Orion Showcase

What the engine can do, a room for each subject and a scene file for each room. One walks from room to room, and what is
shown stands free in the room the way that suits it, behind a low desk with a number and a slider.

- **1 Material** - shiny to matte, metals, surfaces made of text, layer on layer, glass, light that goes in.
- **2 Ljus** - shadows, red green and blue, light that bounces, what glows.
- **3 Fysik** - balls, a tower that falls, a chain, a wall that breaks, cloth, jelly.
- **4 Effekter** - fire, smoke, sparks, fireworks, a whirlwind, a door of light.
- **5 Vatten** - a brook, what floats and sinks, a dam that bursts, rain, snow, mist.
- **6 Figurer** - walking to running, feet on uneven ground, one who falls and gets up, recorded movements, a crowd, a face.
- **7 Världar** - a land out of a number, trees in the wind, a town that follows a line, forty thousand blocks, models out of
  Blender, forms turned out of a line.
- **8 Ljud** - a tone, a motor, rain and wind, music out of a text, what things are made of, a sound that flies.
- **9 Spel** - time that goes back, figures that find their way, a board one tilts, a flock.

```sh
orbit run examples/showcase/showcase.or             # in a window
orbit package examples/showcase/showcase.or web --beside     # a page, and its large files beside it
orbit run examples/showcase/showcase.or -- flaws    # what flickers and trails at each stand, and why
orbit run examples/showcase/showcase.or -- check    # pulls every slider and changes the text, without a window
orbit run examples/showcase/showcase.or -- tour     # draws every room, there and back, as on a card that does not keep up
```

Walk with W A S D or the left stick, look with the mouse, or press `<` and `>` to be led from stand to stand (1 to 9 on a
keyboard). **Rum** lists the rooms, and takes one straight into any of them. Pull the slider on a desk. **Visa texten** shows the lines of the stand in the scene: change one, and the room
is changed at once. **Mät kostnad** draws the room with and without the stand and says how many ms of the graphics card
the stand costs.

| | |
|---|---|
| `showcase.or` | starts it: how one walks, pulls, reads, measures. Begin here |
| `stands.or` | what a stand and its slider are, what they change, and the way between the rooms |
| `scenes/stand.scene` | the stand itself, a `template` for all rooms |
| the other files in `scenes` | the rooms: everything in them, how it looks, and the floors one can walk on |
| `moving.or` | what moves by itself: `own.plays`, physics, cloth and water |
| `burning.or` `scenes/show.effects` | what burns, rains and shines: `own.shows` |
| `people.or` | who lives there: `own.lives` |
| `worlds.or` | lands, trees, towns and models: `own.makes` |
| `sounding.or` `scenes/show.tune` | what is heard: `own.sounds` |
| `playing.or` | what is played: `own.games` |
| `recipes.or` | the materials, each a few lines run on the card, for [`material`](../../orbs/material) |

What stands still in a scene is drawn by [`engine`](../../orbs/engine), and what is on a stand is there only when one is within 64 metres of it. The files above draw what moves, with an orb each.

To use one stand in a game of your own, copy its lines out of the scene, and `stand.scene` with them.

A new room is a file beside the others, put to them in `with_rooms` in `showcase.or`, with its text in `new_visit` and its door
in `doors` in `stands.or`.

The movements at 6.4 are from mocap.cs.cmu.edu, made with funding from NSF EIA-0196217. The face stands on work whose licences lie
in [`face`](../../orbs/face) and follow with whoever shows it. The robot at 7.5 is by Tomás Laulhé (CC0).
