# Orion Showcase

What the engine can do, a room for each subject and a scene file for each room. One walks from room to room, and what is
shown stands free in the room the way that suits it, behind a low desk with a number and a slider. Each room is a place of its own:
gates of neon, a hall of steel, a cave with lava, a pool under beams of wood, a museum, a greenhouse, a concert hall and an arcade.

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
orbit run examples/showcase/showcase.or -- still 1280 720 out_ 1.3 room5   # pictures of that stand, and of room 5 from its door
cd examples/showcase && orbit test                  # goes to every stand, pulls every slider and changes the text, without a window
```

Walk with W A S D or the left stick, look with the mouse, or press `<` and `>` to be led from stand to stand (1 to 9 on a
keyboard). **Rum** lists the rooms, and takes one straight into any of them. Pull the slider on a desk. **Visa texten** shows the lines of the stand in the scene: change one, and the room
is changed at once. **Mät kostnad** draws the room with and without the stand and says how many ms of the graphics card
the stand costs.

| | |
|---|---|
| `showcase.or` | the rooms' features, one line each: take a line away, and what it does is gone. Begin here |
| `visit.or` | the one who walks: goes, looks, is led to a stand, pulls its slider, and the way between the rooms |
| `stands.or` | what a stand and its slider are, and what they change |
| `words.or` | the buttons, the list of rooms, and the text of a stand that one can change |
| `measuring.or` | what a stand costs |
| `scenes/start.scene` | all the rooms, each where it stands |
| `scenes/stand.scene` | the stand itself, a `template` for all rooms |
| the other files in `scenes` | the rooms: everything in them, how it looks, and the floors one can walk on |
| `moving.or` `yards.or` | what moves by itself, `plays`: physics, cloth and water |
| `burning.or` `scenes/show.effects` | what burns, rains and shines, `shows` |
| `figures.or` `living.or` | who lives there, `lives` |
| `worlds.or` `sites.or` | lands, trees, towns and models, `makes` |
| `sounding.or` `scenes/show.tune` | what is heard, `sings` |
| `playing.or` `matches.or` | what is played, `games` |
| `wonders.or` | the great thing of a room, `wonder`: the cradle, the pool one stirs by walking, the wall that dances, the invaders |
| `doors.or` | the doors between the rooms, `leaf`: they slide open for one who comes |
| `rooms_heard.or` `scenes/rooms.tune` | steps by what the floor is made of, the doors, and what each room sounds like by itself |
| `recipes.or` | the materials, each a few lines run on the card, for [`material`](../../orbs/materials) |

There is no `main`: a thing in a scene has components, as `plays = tower`, and a system runs for each thing that has those it asks for.
The first file of a pair has the systems, and the second what they do, for any program to use.

What stands still in a scene is drawn by [`engine`](../../orbs/engine), and what is on a stand is there only when one is within 64 metres of it. The files above draw what moves, with an orb each.

To use one stand in a game of your own, copy its lines out of the scene, and `stand.scene` with them.

A new room is a file beside the others with a thing for it in `scenes/start.scene`, its name in `room_files` in `words.or`, and its
door in `doors` in `visit.or`.

The movements at 6.4 are from mocap.cs.cmu.edu, made with funding from NSF EIA-0196217. The face stands on work whose licences lie
in [`face`](../../orbs/people) and follow with whoever shows it. The robot at 7.5 is by Tomás Laulhé (CC0).
