# engine

The common start of a game made with Orion Engine. The game says what it is made of, and
gets steering, a menu, settings, sound, saving and smooth pictures.

```orion
use engine
use play
use widgets

type Game: x: f32
type Wish: again

define walk(g: Game, t: Turn<Wish>) -> Game: Game{x: g.x + t.hands.go.x * 4 * t.step}

define main():
    start_game(Engine{
        title: "Walk",
        settings: embed "walk.config" as Settings,
        scene: embed "walk.scene" as Scene<Parts>,
        file: "walk.scene",
        actions: [action("jump", ["space", "south"], "Jump")],
        keeps: "",
        theme: night(),
        says: english(),
        fresh: () -> Game: Game{x: 0},
        stand: stand,
        prepare: prepare,
        plugs: [Plug{..plug("walk", walk), draw: picture_of}]})
```

| | |
|---|---|
| `title` `settings` `scene` `file` `fresh` `stand` `prepare` | as in [`play`](../play/README.md) |
| `actions` | what one can do, for keys, pad and fingers, from [`steer`](../steer/README.md) |
| `keeps` | a name to keep the game by when the player leaves, `""` for one that always begins anew |
| `theme` | how menus look, from [`widgets`](../widgets/README.md) |
| `says` | the words of the menu: `english()`, `swedish()`, or a `MenuWords` of your own |
| `plugs` | what the game does, in order |

A `Plug` has a `step`, and may have words `over` the picture and something to `draw`. `plug(name, step)`
gives one with only a step.

| `Turn`, for a step | |
|---|---|
| `hands` | what somebody wants as long as they want it: `hands.go`, `wants(t.hands, "jump")` |
| `began` | the actions begun since the step before: `began(t, "jump")` |
| `did` | what was chosen in the buttons of `over` |
| `step`, `screen` | how long the step is, in seconds, and the window |

| for `draw` | |
|---|---|
| `Sight` | the game as it `was` and is `now`, and which `part` of the way between them to show |
| `Stage` | what is on the card (`art`), the `speakers`, and the `detail` the player chose, for `effort_named` in [`render`](../render/README.md) |

- **The menu** opens with escape, start, Android's back or its button, and the game stands
  still meanwhile. It has how much detail, how large words are, how fast it goes, and
  the loudness of each group of sounds that the settings name.
- **What flickers or trails** is found by `orbit run game.or -- flaws`, see [`flaws`](../flaws/README.md). `find_flaws` does it
  from places of your own. In the [palette](../palette/README.md), `picture` shows one part of it alone.
- **A test plays without a window**: `run_plugs(plugs(), game, turn)` as many times as it takes.

## One name, two uses

In games made by `orbit new`, change `[package].title` in Orbit.toml and rebuild.
The window, menu and generated package use it, or `[package].name` when omitted.
Keep `name` stable. It names the entry file and the preferences folder.
Orbit prepares `build/orbit.title`, `build/orbit.name` and `build/orbit.game.config`
for the entry file to embed. Edit the original optional game.config, never these copies.

An explicit `Engine.title` sets the menu and default caption. A title in game.config
overrides just the caption. Player choices override game defaults.
Without `preferences:`, `start_game` still uses `Engine.title/settings`.
When changing an existing game's title, pass its old title as `preferences:`
to keep its settings. Game saves still use `keeps`.

## What stands in a scene

A `.scene` says what there is and how it looks, and the engine draws it, so a game needs no drawing of its own:

```
thing lamp:
    at = (0, 3, 0)
    form = ball(0.1)
    paint = (1, 0.8, 0.5)
    coat = (rough: 0.3, glow: 2)
    light = (colour: (4, 3, 2), reach: 5)
```

Read it with `embed "room.scene" as Scene<Has<Mine> >`, where `Mine` is what your own game wants to know of a thing, under
`own`. Then `edit room = new_things()`, `stand_things(edit room, scene)` when the scene comes or is changed, and
`show_things(edit shown, room, screen, eye)` for each picture, with `shown` from `new_shown`. `also` are lists of your own to draw with
them, `bright` how strong the day is, and `lit` more lamps than those in the scene.

| `Has` | |
|---|---|
| `at` `turned` `tilted` `size` | where it is, from the thing it stands under. `turned` and `tilted` are parts of a whole turn |
| `form` | `ball(radius)`, `box(size)`, `block(size)` with soft edges, `tube((radius, long))` |
| `model` | the name of a form of your own, given to `new_shown` |
| `words` | letters in the room: `says`, `high`, `from` (`starts`, `middle`, `ends`), `carved` |
| `paint` `coat` | the colour, and how `rough`, `metal`, uneven (`grain`) and glowing (`glow`) it is |
| `wears` | a material by its name, given to `new_shown` |
| `glass` `skin` | what one sees through, and what light goes into |
| `light` `sky` | what shines, all round or as a `panel`, and the sky, once in a scene |
| `hidden` | not drawn, nor what stands under it |

`has_now` and `change_thing` read and change a thing while the game runs, `thing_named` finds one by its path, `things_where`
those that something is true of, and `place_in` says where one is in the room.

- **Small things that shine strongly give blotches** in the light that bounces. Let a wide thing glow a little, and a
  `light` do the rest.
- **What stands a little out from a wall gets a dark edge behind it.** Set it against the wall.
- Not there yet: smooth movement between two steps, models from files, and rooms that load as one comes near.

## Watch out for

- **A name at the top of a file is worked out each time it is read.** What is made of a file, as
  `read_book(embed "x.rules")`, belongs in the game, put there by `stand`.
- **A step gets the game and gives it back**, so begin it with `edit m = before`.
- A button of `over` that is pressed while no step is taken comes to the next one, and only once.

[`examples/showcase`](../../examples/showcase) is rooms drawn from their scenes, and [`docs/ENGINE.md`](../../docs/ENGINE.md) how
all the parts belong together.
