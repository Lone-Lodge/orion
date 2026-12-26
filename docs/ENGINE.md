# Orion Engine

How a game is put together, in four layers. Each rests only on those before it.

| | what it is | where | today |
|---|---|---|---|
| **the core** | the window, time in equal steps, the scene from its file, the live link, the start of a game | `orbs/play`, `orbs/engine` | there |
| **orbs** | one thing each: light, sound, abilities, ways to walk. A game that does not `use` one does not carry it | `orbs/` | over a hundred |
| **kits** | what a kind of game needs, made of orbs: painted figures, towns, forests | `kits/` | growing |
| **templates** | a small whole game to begin from and change | `examples/arena` | one |

## A game is a value and a list of plugs

```orion
use engine

define plugs() -> list of Plug<Match, Art, Wish>:
    [plug("waves", waves), plug("moving", moving), Plug{..plug("eye", following), draw: picture_of}]
```

All that changes while one plays is in one value of the game's own type, `Match` above. A
plug is a name and up to three functions:

| | |
|---|---|
| `step(game, Turn) -> game` | a sixtieth of a second, always as long |
| `over(game, Screen, Steering)` | the words and buttons that lie over the picture |
| `draw(Sight, Stage) -> Stage` | pictures and sound |

`start_game` does the rest: steering with keys, pad and fingers, a menu that stops the game, settings the
player changes and that are kept, sound, and the game itself kept when the player leaves.
[`orbs/engine`](../orbs/engine/README.md) has every part of it.

They go in the order of the list, and nowhere else is it said what comes first. A plug is
taken out by taking out its line.

## Begin a game

```sh
orbit new mygame        # empty: a window, a camera and a scene with nothing in it
orbit new mygame 3d     # ground, sky, sun, and somebody who walks, runs and jumps
orbit new mygame 2d     # the same in the plane
cd mygame && orbit run  # or: orbit run --page
```

Each is one file of code and one scene, from [`templates`](../templates).

## The folder of a game

As [`examples/arena`](../examples/arena) has it. Only the first file must be there.

| | |
|---|---|
| `arena.or` | starts the game with `start_game` and names its plugs; called what the game is called |
| `match.or` `heroes.or` ... | the rest of the code, a file for each subject |
| `heroes.rules` | numbers and abilities as text, beside the code they belong to |
| `scenes/` | places, as `.scene` |
| `models/` `sounds/` | `.glb`, `.wav` and pictures, when the game has its own |
| `game.config` | the window, the sound and other settings the game begins with |
| `Orbit.toml` | the name and version, which orbs it needs, how a phone holds it |

With an `Orbit.toml` there, `use heroes` takes in `heroes.or` from the same folder:

- What another file is to use is marked `public`. The rest is the file's own.
- What the game calls something goes before what an orb calls the same.
- A file may not be called what an orb is called. The compiler says so.

## What others do, and what we do

| | how a game is joined | what we took | what we do another way |
|---|---|---|---|
| **Bevy** | plugins add systems to an app, and the data is found by its types when the game runs | small parts that hook themselves in | The order is a list one reads, not found out. That two parts do not fit is told when it is built, not when it runs |
| **Unity** | components on things in a scene, set in an editor | a scene in a file that is changed while one plays | All is text: a person, a program and `git` read the same thing. No part changes another behind its back |
| **Unreal** | large ready classes for a game, a player, a match | whole games to begin from | Nothing to inherit: what one does not want is a line that is not there |

What comes of the game being one value:

- **Saving, going back in time and playing over a net** are the same thing: the value is kept, or sent.
- **New code goes into a game that runs**, since the code owns nothing.
- **A test plays a whole match without a window**: `run_plugs` in a loop.
- **What is shown lies between two steps.** `Sight` has the game as it `was`, as it is `now`, and how
  big a `part` of the way this picture is. So a screen with 120 pictures a second shows 120
  different ones, though there are sixty steps.

## Moving a game over from `play`

| in `play(...)` | in `start_game(Engine{...})` |
|---|---|
| `title` `scene` `file` `settings` `fresh` `stand` `prepare` | the same |
| `step: step` | `plugs: [plug("all", step)]`, where `step` takes a `Turn` for a `Screen`: the screen is `t.screen` |
| `draw: picture_of` | `Plug{..plug("all", step), draw: ...}`, that takes `see.now` first and `mix(see.was.at, see.now.at, see.part)` when it is to be smooth |
| its own `Steering` and `steered` | `actions`, and `t.hands`, `began(t, "jump")` |
| its own `Ui`, `ask` and `draw_ui` | `over`, and what was pressed is in `t.did` |
| its own menu, settings and `save_game` | taken away |

It can be done a piece at a time: first one plug with everything in it, then one for each thing.

## Not there yet

- Plugs go one after another. Which of them could go at the same time can be seen from what
  they read and change, and the compiler is to do that itself.
- The older examples start by themselves, with `play` or a loop of their own.
