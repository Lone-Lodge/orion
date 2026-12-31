# engine

The common start of a game made with Orion Engine. The game says what it is made of, and
gets steering, a menu, settings, sound, saving and smooth pictures.

**Most games need none of what stands here.** A game of components and systems has no `main`, and `use engine` is all it takes:
see [Orion Engine](../../../docs/ENGINE.md). What follows is what that stands on, for a game with a drawing of its own.

```orion
use engine
use ui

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
        systems: [System{..system("walk", walk), draw: picture_of}]})
```

| | |
|---|---|
| `title` `settings` `scene` `file` `fresh` `stand` `prepare` | as in [`play`](play.md) |
| `actions` | what one can do, for keys, pad and fingers, from [`steer`](../../input/docs/steer.md) |
| `keeps` | a name to keep the game by when the player leaves, `""` for one that always begins anew. The next time one is in it at once, where one was. What a game kept by an older version does not know of is said with `start_game(.., changes: ["Monster.hunger = 0.5"])`, as in [`save`](../../save/README.md) |
| `said` `opened` | for a game that is much more than what somebody has made in it, as a castle of 29,000 stones: `said` tells what of it to keep, with `saved_bytes`, and `opened` makes the game of that again, with `from_saved`. It is then kept within a second of each change |
| `theme` | how menus look, from [`widgets`](../../ui/docs/widgets.md) |
| `says` | the words of the menu: `english()`, `swedish()`, or a `MenuWords` of your own |
| `systems` | what the game does, in order |

A `System` has a `step`, and may have words `over` the picture and something to `draw`. `system(name, step)`
gives one with only a step.

| `Turn`, for a step | |
|---|---|
| `hands` | what somebody wants as long as they want it: `hands.go`, `wants(t.hands, "jump")` |
| `began` | the actions begun since the step before: `began(t, "jump")` |
| `did` | what was chosen in the buttons of `over` |
| `step`, `screen` | how long the step is, in seconds, and the window, without what the buttons took |

| for `draw` | |
|---|---|
| `Sight` | the game as it `was` and is `now`, and which `part` of the way between them to show |
| `Stage` | what is on the card (`art`), the `speakers`, and the `effort` a picture may cost by what the player chose, for `use_effort` in [`render`](../../render/docs/render.md) |

- **It rests**: a menu goes at 60 pictures a second and at 30 when nobody touches it, and in a window that is hidden nothing is drawn.
  `before.unseen` in a `draw` of your own says so: play what is to be heard, and leave out the rest. How many pictures a second there may be is chosen in the menu, or by `screen: most` in `game.config`.
- **The menu** opens with escape, start, Android's back or its button, and the game stands
  still meanwhile. What is behind it goes soft and dark, see [`overture`](../../ui/docs/overture.md): there is no menu
  before the game. Its settings have the loudness of each group of sounds that `game.config` names, how much detail, the whole screen, how large
  words are and how fast it goes, and beside them all that the game and its orbs bring, see "What the one who plays may
  choose" in [docs/ENGINE.md](../../../docs/ENGINE.md). A game that calls `start_game` itself gives them as `brings: (g) -> list of Setting` and
  `settles: some((g, name, written) -> game)`. `others` in `MenuWords` has their words in another language.
- **Ways to begin** are given to `start_game`, and "New" is then a list of them, where the one pointed at is seen behind the
  list. With `keeps`, a new game does not write over the old one: "Open" has them all.

  ```orion
  start_game(Engine{...}, begins: [
      Beginning{name: "Summer", fresh: () -> Game: glade(summer()), seen: (g): Game{..g, season: summer()}},
      Beginning{name: "Winter", fresh: () -> Game: glade(winter()), seen: (g): Game{..g, season: winter()}}])
  ```

  `fresh` is the game it begins, and `seen` the game one is in as that one would look, which has to be quick.
- **The game comes into sight when all of it is there**: until then the stars of Orion are lit, or a screen of the game's own given
  as `loading:`, see [`loading`](../../ui/docs/loading.md).
- **What flickers or trails** is found by `orbit run game.or -- flaws`, see [`flaws`](../../profiling/docs/flaws.md). `find_flaws` does it
  from places of your own. In the [palette](../../editor/docs/palette.md), `picture` shows one part of it alone.
- **A test plays without a window**: `run_systems(systems(), game, turn)` as many times as it takes.

## The editor

While a game is worked on it has the engine's [`editor`](../../editor/docs/editor.md): **F1**, three fingers on a telephone, or **Editor** in the menu. The tree of the
scene, the values of what is chosen, every dial, the log and time stand round the picture, and things are pressed, moved, turned and sized in it.
Nothing has to be told: what `show_things` draws is known, and a game with a drawing of its own is read from its scene, a box for
each thing with an `at` and a `size`. One that wants to say it better gives `sights`, as in [`inspect`](../../editor/docs/inspect.md).

```orion
start_game(Engine{...}, tools: [wolves_tool()])
```

**In the plane.** `plays_in_plane()` before the start says that the game is flat. The editor then leaves out what is only for a room (materials, the brush,
views from above and from the side), its free eye goes straight before the picture, and `view_in_plane(at, high)` says where that looks. `sights_in_plane(at, high, boxes)`
makes the `sights`. A game without `main` that uses `flat` has all of it done.

`tools` are the game's own, beside the engine's. In a finished game there is none of it.

A game that keeps its things in a way of its own, and changes them by its own hand, says them with `told`. It gets the scene as it is written and
answers what it is to be, or `none` when nothing is new, and what was done by hand is then one change to undo. `nothing_had()` is a thing to
begin from, and `in_editor()` and `editor_holds()` tell the game when its own arrows and hints are to rest. When the editor has nothing left to undo, `editor_undoes()` tells the game to go back a step of its own.

## One name, two uses

In games made by `orbit new`, change `[package].title` in Orbit.toml and rebuild.
The window, menu and generated package use it, or `[package].name` when omitted.
Keep `name` stable. It names the packaged program, and the folder with the player's settings where the game says no `kept_as`.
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
| `model` | the name of a form of your own, given to `new_shown`, or of a file in `models`: see below |
| `moves` | which movements in the file of its `model` it does: `"Walk"`, or `"Attack, Idle"`: see below |
| `words` | letters in the room: `says`, `high`, `from` (`starts`, `middle`, `ends`), `carved` |
| `line` | a wall, a house or a road along points, built of what the game gave [`mason`](../../editor/docs/mason.md): then the editor has the tool Build |
| `goes` | a way it goes by itself, with `things_go` in the game's step: see [`travel`](../../camera/docs/travel.md) |
| `paint` `coat` | the colour, and how `rough`, `metal`, uneven (`grain`) and glowing (`glow`) it is |
| `wears` | a material by its name, given to `new_shown` |
| `glass` `skin` | what one sees through, and what light goes into |
| `light` `sky` | what shines, all round or as a `panel`, and the sky, once in a scene |
| `hidden` | not drawn, nor what stands under it |
| `locked` | the editor's hand goes past it, and neither moves it nor takes it out; the game does not mind |
| `seen_to` | how many metres away it and what is under it matter, for a scene in pieces |

| while the game runs | |
|---|---|
| `thing_named` `path_in` `things_where` | finds one by its path, says the path of one, finds those that something is true of |
| `has_now` `set_thing` | reads what a thing has, and gives it something else |
| `move_thing` | another place and turn, the quick way: for what moves in every step |
| `things_go` | lets what has a way in the scene go on it, say it in every step: see [`travel`](../../camera/docs/travel.md) |
| `put_thing` `take_away_thing` | makes one that the scene does not have, and takes one away with all under it |
| `place_in` | where one is in the world |

Only what has changed since the picture before is worked out and sent to the card, so ten thousand things that
stand still cost next to nothing. What is alike is one drawing, however many there are.

### A scene of any size

`stand_in_pieces(edit room, scene)` in place of `stand_things`, and `things_near(edit room, eye)` in each step. The
scene is divided into squares by itself, small things in small squares and large ones in large. What one could see
from where one is comes before it would be seen, some hundred things in each step, and the rest is not there.

- **What the game has changed is kept** when a thing goes, and is there when it comes again: a door that was opened, a box
  that was removed. What has been moved far goes by where it is now.
- **A saved game** holds what is near and what has been changed, not the scene.
- **How far away a thing matters** is worked out from its size, its lamp and its letters. Say `seen_to` for a `model`, whose
  size is not known, or it is there from a kilometre away, and for what only matters inside a house.
- **What the game knows of a thing belongs in `own`.** A `Column` of your own on `room.who` forgets it when the thing goes.
- `things_near(edit room, eye, all: true)` brings all of it at once, for a start or a jump, and `things_wait` says
  whether something is still on its way.

- **Balls and tubes have fewer corners far away**, by themselves. A `model` has as many as it was given.
- **Small things that shine strongly give blotches** in the light that bounces. Let a wide thing glow a little, and a
  `light` do the rest.
- **What stands a little out from a wall gets a dark edge behind it.** Set it against the wall.
- Not there yet: smooth movement between two steps, and a scene read from its file piece by piece: all of it lies in the program.

### Models of your own

Put `fox.glb` in the folder `models` beside `scenes`, and `model = "fox"` is a thing in the scene that looks as it does in Blender. While the game is
worked on the file is in the editor's Library within a second, and one that is saved again is seen as it is now. A `.glb` that is let go over
the game while the editor is open is put in the folder: in a window on Windows, and in a page, where it is there until the page is closed.

- With `wears`, `coat` or `glass` it is only its form, and looks as they say. Then it does not move either.
- **It moves as it does in Blender.** Every action in the file is a movement by its name, and `moves = "Walk"` does it over and over. `"Attack, Idle"` does the
  first once and then the other, and `"Fall, stay"` stays as it ended. A model that is told nothing does the one that is called idle, if it has one. From one to
  another it goes softly, in the middle of a movement too.
- In a system `edit moves` is the same: `moves = if fast > 3 then "Run" else "Walk"`. What is done once, as a blow, is an event: `send(edit world, PlayMove{to: wolf, move:
  "Attack"})`, and then it goes on with what it did.
- **In the editor** the movements are in the ring round the thing, each as a small picture of itself. What is pointed at is seen on the thing at once, and a press writes it.
- **Recordings for every body** lie in the folder `moves`, as `.bvh` or `.glb`: `moves = "wave"`, or `"sword/Slash"` where a file has several. Whoever has two legs can
  do them, models and the one who is steered, and they are in the ring with the others. One that is let go over the game is put there. See [`movebook`](../../motion/docs/movebook.md).
- A finished game has the same folders: `orbit package` takes them along by itself.
- An orb whose figures wear a model takes it with `model_there(name)` and says each picture how it is held: `hold_model(path, some(actor))`.
- A name with no file is said once in the console, and the game goes on without it.

## Watch out for

- **A name at the top of a file is worked out each time it is read.** What is made of a file, as
  `read_book(embed "x.rules")`, belongs in the game, put there by `stand`.
- **A step gets the game and gives it back**, so begin it with `edit m = before`.
- A button of `over` that is pressed while no step is taken comes to the next one, and only once.

[`examples/showcase`](../../examples/showcase) is rooms drawn from their scenes, and [`docs/ENGINE.md`](../../../docs/ENGINE.md) how
all the parts belong together.
