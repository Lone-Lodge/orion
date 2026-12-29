# Orion Engine

How a game is put together, in four layers. Each rests only on those before it.

| | what it is | where | today |
|---|---|---|---|
| **the core** | the window, time in equal steps, the scene from its file, the live link, the start of a game | `orbs/play`, `orbs/engine` | there |
| **orbs** | one thing each: light, sound, abilities, ways to walk. A game that does not `use` one does not carry it | `orbs/` | over a hundred |
| **kits** | what a kind of game needs, made of orbs: painted figures, towns, forests | `kits/` | growing |
| **templates** | a small whole game to begin from and change | `examples/first` | the game of the guide |

## A game is components and systems

A game has no `main` and starts nothing: it says what its things can have, what can happen, and what is done. This is a whole
file, and a whole part of a game: it is in it with a line of `use poison`, and gone when that line is.

```orion
use engine
use ui
use world

component life: f32
component poison: f32                   # seconds left

event Fell: to: Id

singleton Score: fallen: number = 0

system poisoned(edit life, edit poison, me, now, edit world) every 0.5 seconds:
    if poison > 0: life -= 1
    poison -= now.seconds
    if life <= 0: send(edit world, Fell{to: me})

system fell(_it: Fell, _life, me, edit score: Score, edit world):
    score.fallen += 1
    destroy(edit world, me)

system show_score(score: Score) -> list of Part: [pinned(Edge.top, title("{score.fallen}"))]
```

```
thing wolf:
    at = (3, 0, -4)
    form = box((1, 1, 2))
    life = 10
    poison = 3
```

| | |
|---|---|
| `component life: f32` | something a thing can have. In the scene it is said on the thing, as `life = 10` |
| `singleton Score: ...` | something there is one of, the same in all scenes. Each field has a value to begin with |
| `event Fell: ...` | something that happens. With `to` it is heard by that thing only |
| `system poisoned(...)` | what is done, sixty times a second, for each thing that has the components it asks for |

**What a system asks for** stands between its brackets, and is all that it can see:

| | |
|---|---|
| `life` | the component, to read. `edit life` to change it, `maybe life` for those with and without it, `_life` where it only has to be there |
| `me` | which thing it is |
| `now` | `now.seconds` since the last time, `now.clock` since the game began, `now.step` |
| `score: Score` | a singleton, `edit score: Score` to change it |
| `it: Fell` | an event: the system runs when it is sent, and not in every step |
| `foes: all(at, life)` | all that have these. `rows_in(foes)` goes through them, `near(foes, at, 12)` those within twelve metres |
| `edit world` | `send`, `spawn`, `destroy` and `add_components` |

- **A system changes its own thing and nothing else.** What is to happen to another is an event to it. So two systems are never
  in each other's way, and it is seen in the first line what each of them can change.
- **An event is heard at once**: by all that ask for it, before the next system, with all the events they send in their turn.
- **The order** is as it is written in a file. Between files the one that changes a component goes before the one that reads it,
  and after that they go in the order of `use`. `after fell` says it where that is not enough.
- **Not everything is done in every step**: `every 0.5 seconds` spreads the things over the steps, and `when life changes` waits for it.
- **New things** are made from a thing in the scene with `hidden = true`: `spawn(edit world, Entity{look: some("spark"), at: some(at)})`
  has all that the spark has in the scene, and what is said here instead of it. `lasts` is how many seconds it is there.
- **What is seen** is a system too. `-> list of Part` gives words and buttons, where a button sends an event with
  `button("Again", send(Began{}))`, and `-> list of Copies`, or `-> list of Sprite` in the plane, things to draw.
  `-> list of Lamp` gives lamps that are in no scene, and `-> list of Playing` what is heard all the while.
- **What a slider or a field says** comes along in its event: `event Louder: value: f32 = 0` has it in `it.value` from
  `slider(...)`, and in the same way `on`, `pick` and `written`.
- **How a thing looks** are components too: `edit paint`, `edit coat`, `edit light`, `edit words`, `edit hidden`, and `under` is what it stands under.
- **From where it is seen** is a singleton: a system with `edit view: View` sets `view.eye`. Without one it is the thing that has `looks_at`.
- **Who steers** has `player = 1` in the scene, and gets `hands`: `hands.go`, `holds(hands, "run")`, `presses(hands, "jump")`.
  What one can do is said once: `actions = [action("jump", ["space", "south"], "Jump")]`.
- **To another scene**: `send(edit world, Enter{scene: "cave", with: [me], at: "door"})`. The one that is left waits as it was.
- **A scene in a scene**: a thing with `scene = "cave"` has all of `scenes/cave.scene` under it.

**What the game says itself** goes before what `start.or` says: `materials()` is what the things of the scene can be made of,
`before_start()` is done once before there is a window, and `stops()` are the places that `orbit run -- still 1280 720 out_` makes pictures of
and `orbit run -- flaws` looks for flicker at. [`examples/showcase`](../examples/showcase) has all three.

`orbit test` runs the tests in all files of the game, in the game as it is.

The whole game is one value, so it can be saved, sent and played again from any step. In a test, or on a server, a program with a `main` of its own takes the
steps: `edit g = new_game()`, `spawn_now(edit g, Entity{life: some(10)})`, `step(edit g)`. `enable(edit g, "poison", false)` rests
a file's systems, `component gold: number only owner` is left out of what `known_to` gives others, `only server` of all it gives,
and `on server` after a system keeps it there.

An orb or a kit can bring components and systems of its own, in a `systems.or` beside its `lib.or`:
[`adventure`](../orbs/adventure) has `walks` and `solid`, and [`lampwood`](../kits/lampwood) a wood at night with `runs`, `lamp` and `crate`.
How a game begins is in the `start.or` of [`engine`](../orbs/engine/start.or), and of [`flat`](../orbs/flat/start.or) for the plane. What the game says
itself goes before what stands there.

## Begin a game

```sh
orbit new mygame        # empty: a window, a camera and a scene with nothing in it
orbit new mygame 3d     # ground, sky, sun, and somebody who walks, runs and jumps
orbit new mygame 2d     # a wood at night in the plane, and somebody who runs and jumps
orbit new mygame windowless   # a program without a window, with a `main`
cd mygame && orbit run  # or: orbit run --page
```

Each is a scene and a file of code for each part of the game, from [`templates`](../templates).

## The folder of a game

As [`examples/showcase`](../examples/showcase) has it. Only the first file must be there.

| | |
|---|---|
| `game.or` | a line of `use` for each part of the game; called what the game is called |
| `coins.or` `heroes.or` ... | the parts, each with its components, events and systems |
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
| **Bevy** | plugins add systems to an app, and the data is found by its types when the game runs | small parts that hook themselves in | The order is the one it is written in. That two parts do not fit is told when it is built, not when it runs |
| **Unity** | components on things in a scene, set in an editor | a scene in a file that is changed while one plays | All is text: a person, a program and `git` read the same thing. No part changes another behind its back |
| **Unreal** | large ready classes for a game, a player, a match | whole games to begin from | Nothing to inherit: what one does not want is a line that is not there |

What comes of the game being one value:

- **Saving, going back in time and playing over a net** are the same thing: the value is kept, or sent.
- **New code goes into a game that runs**, since the code owns nothing.
- **A test plays a whole match without a window**: `run_systems` in a loop.
- **What is shown lies between two steps.** `Sight` has the game as it `was`, as it is `now`, and how
  big a `part` of the way this picture is. So a screen with 120 pictures a second shows 120
  different ones, though there are sixty steps.

## A game with a drawing of its own

```orion
use engine

define systems() -> list of System<Match, Art, Wish>:
    [system("waves", waves), system("moving", moving), System{..system("eye", following), draw: picture_of}]
```

All that changes while one plays is in one value of the game's own type, `Match` above. A
system is a name and up to three functions:

| | |
|---|---|
| `step(game, Turn) -> game` | a sixtieth of a second, always as long |
| `over(game, Screen, Steering)` | the words and buttons that lie over the picture |
| `draw(Sight, Stage) -> Stage` | pictures and sound |

`start_game` does the rest: steering with keys, pad and fingers, a menu that stops the game, settings the
player changes and that are kept, sound, and the game itself kept when the player leaves.
[`orbs/engine`](../orbs/engine/README.md) has every part of it.

They go in the order of the list, and nowhere else is it said what comes first. A system is
taken out by taking out its line.

## Moving a game over from `play`

| in `play(...)` | in `start_game(Engine{...})` |
|---|---|
| `title` `scene` `file` `settings` `fresh` `stand` `prepare` | the same |
| `step: step` | `systems: [system("all", step)]`, where `step` takes a `Turn` for a `Screen`: the screen is `t.screen` |
| `draw: picture_of` | `System{..system("all", step), draw: ...}`, that takes `see.now` first and `mix(see.was.at, see.now.at, see.part)` when it is to be smooth |
| its own `Steering` and `steered` | `actions`, and `t.hands`, `began(t, "jump")` |
| its own `Ui`, `ask` and `draw_ui` | `over`, and what was pressed is in `t.did` |
| its own menu, settings and `save_game` | taken away |

It can be done a piece at a time: first one system with everything in it, then one for each thing.

## Not there yet

- Systems go one after another. Which of them could go at the same time can be seen from what
  they read and change, and the compiler is to do that itself.
