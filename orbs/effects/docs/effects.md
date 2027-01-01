# effects

Fire, smoke, sparks and all else that [`vfx`](vfx.md) makes, as things in a scene. What is said of one is seen at once, and what
flies goes on while it is changed.

```
thing hearth:
    at = (4, 0, 1)
    effect = (name: "fire", high: 1.4, parts: {"smoke": 0.3})
```

A game of components has them by itself when a file of it says `use effects`. Recipes of its own are put in the singleton `Recipes`:

```orion
use effects

system has_magic(edit recipes: Recipes): recipes.texts = [embed "magic.effects"]
```

| what a thing's `effect` can say | |
|---|---|
| `name` | which one: one of `vfx`, or of the game's own recipes |
| `much` | how much of it there is, 1 as it is written |
| `size` `high` `life` `whirl` `glow` | times as large, as high, as long, as much of a whirl, as bright |
| `pace` | times as fast as it goes, 1 as it is written |
| `wind` | a wind of its own beside that of the world, in metres a second: `(1.5, 0, 0)` leans it to the right |
| `tint` | the colour of what glows: `(0.1, 0.35, 1)` is a blue fire, as light and as dark as it was |
| `parts` | how much of each part of it, by name: `{"smoke": 0}` takes the smoke away |
| `every` | seconds between, for one that does not go on: 3 when it is not said |
| `speed` | how fast it goes where the thing is turned, for one that is thrown |

The thing's own size says how wide it is, its `paint` is laid over its colours, and the way it is turned is the way it goes. What has a `form` in the scene is
what smoke goes round and sparks land on.

What is seen once, where nothing stands, is an event: `send(edit world, PlayEffect{name: "sparks", at: p, size: 0.5})`. A `"splash"` is as hard as its `size`.

Things that are alike share a recipe, so a hundred torches cost what the pieces in the air cost and no more. A scene without
effects makes nothing on the graphics card.

A game that draws by itself does it in this order, once a picture, with these names from [`engine`](../../engine/docs/engine.md):

```orion
goes_round(edit e, things, step)
play_effects(edit e, effects_in(things), step)
lamps = lamps_of_effects(e)          # among the lamps of the picture
flying = effects_drawn(edit e, view) # last of what is drawn
```

| | |
|---|---|
| what burns | `Effects` `new_effect_things` `play_effects` `goes_round` |
| what is in the scene | `effects_in` `EffectAt` |
| what is seen once | `Burst` `play_bursts` |
| what is drawn | `lamps_of_effects` `effects_drawn` |
