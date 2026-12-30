# scene

A scene is a tree of things, and a thing is what it is made of: a lamp is one thing with a
place, a model and a light. It is written as text (`orbs/config`), checked by the build,
and put in a `world`.

```orion
type Parts: at: maybe Vec3, model: maybe text, light: maybe Light

type Game: who: World, at: Column<Vec3>, light: Column<Light>, placed: Placed<Parts>

define stand(edit g: Game, scene: Scene<Parts>):
    place(edit g.who, edit g.placed, scene)
    fill_column(edit g.at, g.who, g.placed, (has: Parts) -> maybe Vec3: has.at)
    fill_column(edit g.light, g.who, g.placed, (has: Parts) -> maybe Light: has.light)

stand(edit g, embed "island.scene" as Scene<Parts>)
```

- **The parts are the game's own.** `Parts` is any type; `fill_column` takes one kind of data
  from it to a column of the world.
- **A scene can be changed while the game runs.** Call `stand` again with the new one: a
  thing with the same path is the same object, new things are made, and those that are gone
  are removed. Only what was changed in the scene is written, so a door the game has
  opened stays open, and a wall it has torn down stays down.
- **From the game to the file:** `path_of` tells which thing an object is, and
  `change_config(text, path, "at", write_value(at))` writes it.

| | |
|---|---|
| types | `Scene` `Thing` `Placed` |
| in the world | `new_placed` `place` `fill_column` |
| who is who | `thing_at` `path_of` |

`tests/scene` is a whole program.
