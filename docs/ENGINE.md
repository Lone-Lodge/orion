# Orion Engine

How a game is put together, in four layers. Each rests only on those before it.

| | what it is | where | today |
|---|---|---|---|
| **the core** | the window, time in equal steps, the scene from its file, the live link, the start of a game | `orbs/engine`, `orbs/engine` | there |
| **orbs** | one thing each: light, sound, abilities, ways to walk. A game that does not `use` one does not carry it | `orbs/` | over a hundred |
| **kits** | what a kind of game needs, made of orbs: painted figures, towns, forests | `kits/` | growing |
| **packs** | files and a list of them, without code: recorded instruments and sounds of nature. `use instruments (violin)` takes one of them | `packs/` | two |
| **templates** | a small whole game to begin from and change | `examples/first` | the game of the guide |

## A game is components and systems

A game has no `main` and starts nothing: it says what its things can have, what can happen, and what is done. This is a whole
file, and a whole part of a game: it is in it with a line of `use poison`, and gone when that line is.

```orion
use engine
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
```

The world is in `scenes/start.scene`, and what is on the screen in `ui/score.ui`:

```
thing wolf:
    at = (3, 0, -4)
    form = box((1, 1, 2))
    life = 10
    poison = 3
```

```
title fallen:
    at = top
    says = score.fallen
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
| `places: column(at)`, `who: World` | one component of all things and the world itself, to read: for an orb that steps all of them in one go |
| `edit world` | `send`, `spawn`, `destroy`, `add_components` and `remove_component(edit world, me, poison)` |

- **A system changes its own thing and nothing else.** What is to happen to another is an event to it. So two systems are never
  in each other's way, and it is seen in the first line what each of them can change.
- **An event is heard at once**: by all that ask for it, before the next system, with all the events they send in their turn.
- **The order** is as it is written in a file. Between files the one that changes a component goes before the one that reads it,
  and after that they go in the order of `use`. `after fell` says it where that is not enough.
- **Not everything is done in every step**: `every 0.5 seconds` spreads the things over the steps, and `when life changes` waits for it.
- **Facts** are numbers by name that all parts of a game share: `send(edit world, Note{name: "bell rung"})` adds one, and `fact(facts, "bell rung")` with `facts: Facts`
  reads it. Rules, quests, talks and bags go by the same ones, so they need not know of each other.
- **F8 copies the last seconds** as a text. Whoever pastes it in the same game sees them again, step for step: [`moment`](../orbs/engine/docs/moment.md).
- **Film what happened** in the menu: cameras, cuts and slow motion in the last minute, saved as an .mp4: [`filming`](../orbs/engine/docs/filming.md).
- **Each system is measured** under its own name, `system burn`: F12 and `orbit worst` say which of them takes the time.
- **What comes and goes is heard**: `when life is added` runs once for each thing that gets a life, born with it or given it later, and
  `when life is removed` once for each that had one, with what it had, also when the thing itself is gone. That one reads `life` and no other component.
- **New things** are made from a thing in the scene with `hidden = true`: `spawn(edit world, Entity{look: some("spark"), at: some(at)})`
  has all that the spark has in the scene, and what is said here instead of it. `lasts` is how many seconds it is there.
- **What is drawn that no scene has** is a system too: `-> list of Copies`, or `-> list of Sprite` in the plane, gives things to draw,
  `-> list of Lamp` lamps, and `-> list of Playing` what is heard all the while: `wide: vec3(40, 6, 40)` has it come from all of a place that large and not from one spot in it. `-> list of HeardWalls` is what stands between: `adventure` tells of all that is `solid`, so a shut door dulls what is behind it and a room rings.
- **What is heard once** is an event, `PlaySound{sound: chime(), at: some(at), group: "steps"}`. How a group is mixed is said in the scene, and
  `sounds.mood = "combat"` brings a mood: [`mixer`](../orbs/editor/docs/mixer.md).
- **What is seen once** is an event too: `PlayEffect{name: "sparks", at: p, size: 0.5}`, in a game that says `use effects`.
- A place with a sound of its own, as a cave or a brook, is `sound_zone = (size: (8, 3, 8), bed: "drips", room: 2.4)` on a thing: [`ambience`](../orbs/editor/docs/ambience.md).
- **How a thing looks** are components too: `edit paint`, `edit coat`, `edit light`, `edit words`, `edit hidden`, and `under` is what it stands under.
- **What a model from Blender does** is `edit moves`, the name of a movement in its file, and `send(edit world, PlayMove{to: wolf, move: "Attack"})` has it do one once. Recordings in the folder `moves`, `.bvh` or `.glb`, are for every body on two legs: `moves = "sword/Slash"`, and one made by hand in Animate is `moves/name.move`. Several at once: `moves = "dance + wave on left arm at 0.5"`.
- **From where it is seen** is a singleton: a system with `edit view: View` sets `view.eye`. Without one it is the thing that has `looks_at`.
- **Who steers** has `player = 1` in the scene, and gets `hands`: `hands.go`, `holds(hands, "run")`, `presses(hands, "jump")`. While a part of the screen `takes = all` they are still, and `hands.page` has the sticks, the wheel and the mouse for a page one moves about in, such as a map.
  What one can do is said once: `actions = [action("jump", ["space", "south"], "Jump")]`.
- **What the mouse is for** follows from what is there. `mouse = locked` hides it and lets it turn the view, `mouse = free` is to point
  with. A part in `ui` that says `takes = mouse` has it free for as long as it is there, and with `takes = all` the keys do not go to the
  game either. The menu, F12, the editor, another window in front and a held Alt let it go too, and it is taken back by itself.
- **What one does for a while**, as driving or building, is a mode with actions and a mouse of its own. The same key may do another thing
  in each, and only those of the mode one is in are heard, beside `actions`, which always are:

  ```orion
  modes = [mode("on_foot", locked, [action("get_in", ["e"], "In")]), mode("driving", locked, [action("get_out", ["e"], "Out")])]

  system gets_in(hands, _walks, edit doing: Doing): if presses(hands, "get_in"): doing.now = "driving"
  ```

  The game begins in the first. The key that changed the mode does nothing in the new one until it is pressed again.
- **To another scene**: `send(edit world, Enter{scene: "cave", with: [me], at: "door"})`. The one that is left waits as it was.
- **A scene in a scene**: a thing with `scene = "cave"` has all of `scenes/cave.scene` under it.

**What is on the screen** is in the files of `ui/`, that are in the game by lying there. Each part says what it shows and which event it
sends, and is laid out and painted anew only when that has changed:

```
panel lost:
    at = centre
    hidden = score.fallen < 10
    words:
        says = "All are gone."
    button:
        says = "Again"
        sends = Began
    slider:
        says = "Sound"
        value = sound.loud
        sends = Louder
```

It reads singletons by their names in small letters, `now`, `view` and `all(life, at)`. A system hears the event, and what a slider, a
toggle, a choice or a field says is in it: `event Louder: value: f32 = 0`, and in the same way `on`, `pick` and `written`, and `dragged` for what is dropped somewhere. All the parts,
and what they can have, are in [`ui`](../orbs/ui/docs/ui.md).

**What the one who plays may choose** is said by a system too, `-> list of Setting`. It is in the menu under Settings, is kept on that
computer, and holds in every game that is begun or opened. This is a whole one, in `comfort.or`, in the game with `use comfort`:

```orion
use engine
use ui
use world

singleton Comfort: shake: f32 = 1, blood: truth = true

system comfort_settings(it: Comfort) -> list of Setting:
    [
        Setting{name: "comfort.shake", says: "Camera shake", group: "Camera/Comfort", held: a_level(it.shake, 0, 1, 0.1),
            also: "Accessibility", hint: "None at all helps against feeling sick."},
        Setting{name: "comfort.blood", says: "Blood", group: "Gameplay", held: a_switch(it.blood)}
    ]
```

`name` is the field that is changed, so a name that leads nowhere does not build. `group` is the category, and after a `/` a heading
in it: one that is not there comes by being said. `also` shows the same one in a second place, and `rests: true` one that means nothing just now. Besides `a_level` and `a_switch` there is
`one_of(["Near", "Far"], it.far)` and `a_text_of(it.name)`. Any system reads the singleton as usual. It is for how a game is seen, heard and
steered: a rule that one could cheat with belongs to the game. An orb brings its own in a file that begins `with engine`, as `character` has them for the mouse and the camera.

The engine's own rows are there without a word: the picture, its light one by one, every group that a sound is played in (`play(.., group: "music")`), and less
shaking and flashes for a game whose camera shakes or whose sky has lightning. So are sharpening, film grain, vignette, saturation,
night mode, how much is seen of the HUD and how far in it stands, and pause while another window is used. A game that has `mouse` or `stick` among its settings, as all with a figure from `character` have,
gets what belongs to them: up and down by itself, the sticks' dead zone and response, which stick does what, and how fast one turns while an action called `aim` is done.
Depth of field has a row once a picture has had any. What else shakes or flashes asks [`gentle`](../orbs/window/docs/gentle.md) how much is wanted.

**How much there is of something** follows the level that is chosen, Low, Medium, High or Epic, with one line where it is used:

```orion
use render

many = to_whole(400 * quality("crowd", low: 0.3, medium: 0.6, epic: 1.5, hint: "How many walk in the square."))
```

1 is as it was made and what High has. The row "Crowd" comes in the menu by itself, under Picture and Quality, goes with the level, and can be chosen alone.
Ask once a picture, and not once for each thing. The engine's own rows are made so too: shadow quality, water reflections, shadows from lamps, view distance, clouds,
grass, effects and textures, each only in a game that has such a thing. `game.config` says what a game begins with: `level = "medium"` and `parts = {"crowd": "low"}`.

What is in `actions` and `modes` is there too, under Controls, each mode under a heading of its own: one presses the row and then the key.

**What the game says itself** goes before what `engine` says. All of it can be left out:

| | |
|---|---|
| `actions = [...]` | what one can do, and with which keys |
| `mouse = locked` | the mouse turns the view; without it, it is `free` to point with |
| `modes = [...]` | what one does for a while, each with actions and a mouse of its own |
| `kept_as = "Coins"` | the game and the player's settings are kept by that name when one leaves it, and go on the next time. Leave it when the game gets a new title |
| `menu_words = swedish()` `menu_look = night()` | the words and the look of the menu. Escape opens it, Start on a pad, and for whoever plays with fingers a small button. The game stands still behind it, with its wind, water and sounds, and only the music goes on. With `multiplayer` it goes on for the others, and a game with a net of its own says `share_world(true)` |
| `steps_a_second = 60` | how often the systems run |
| `materials()` | what the things of the scene can be made of |
| `before_start()` | done once, before there is a window. It takes the place of a kit's own: with `use town` say `build_with(..)` in it too |
| `ways_to_begin()` | what is under "New" in the menu: `[WayToBegin{name: "Winter", sends: [send(Season{at: 2})]}]` |
| `loading_screen()` | what is seen until all is there, a `LoadingScreen` of [`loading`](../orbs/ui/docs/loading.md) |
| `menu_places()` | pages of their own in the menu: `[mod_page("Coins", rules)]` with `use mods` is the page where the player turns mods on and finds more. See [`modmenu`](../orbs/mods/docs/modmenu.md) |
| `editor_tools()` | tools of the game's own under F1, as in [`editor`](../orbs/editor/docs/editor.md) |
| `kept_changes()` | what a game kept by an older version does not know of |
| `own_picture(edit r, g, seen)` | what is drawn in place of the scene: `some(OwnPicture{seen: view, copies: rows})` for a world with a sky and fog of its own, as `games/darkwood` does |
| `stops()` | the places that `orbit run -- still 1280 720 out_` makes pictures of and `orbit run -- flaws` looks for flicker at. With `hud` after it, what the game shows over its picture is there too |

[`examples/showcase`](../examples/showcase) and [`examples/greenhouse`](../examples/greenhouse) have most of them. In the plane, with [`2d`](../orbs/2d/docs/2d.md), all but
`materials` and `editor_tools` are the same.

`orbit test` asks every `example` and every `define test_` in all files of the game, in the game as it is. There is nothing to list or set up, and all
that hold are only counted. A test that takes something, `define test_pay(h: Hero, price: number): require pay(h, price).gold >= 0`, is a rule: a hundred
heroes and prices are made up for it, and the simplest that it falls for is told. `orbit learn` in the folder of the game begins with
pages made of its own code: each function with the remark above it, its examples, and who uses it.

The whole game is one value, so it can be saved, sent and played again from any step. In a test, or on a server, a program with a `main` of its own takes the
steps: `edit g = new_game()`, `spawn_now(edit g, Entity{life: some(10)})`, `step(edit g)`. `enable(edit g, "poison", false)` rests
a file's systems, `component gold: number only owner` is left out of what `known_to` gives others, `only server` of all it gives,
and `on server` after a system keeps it there.

An orb or a kit can bring components and systems of its own, in a file in its folder that begins `with engine`, whatever it is called. A line of `use` is all:

| | what it brings |
|---|---|
| [`character`](../orbs/character) | `walks`, somebody one steers, `solid`, what is firm under them, and `walk_on` for a land of your own, or `walk_on_land` with [`weather`](../orbs/weather) for ice, water, trunks and steps; `lets_through` and `layer` say who goes through what; `door`, that opens for who comes, and `loose`, what is shoved, carried and thrown. `character = 1.75`: somebody on two legs who goes where the thing goes, whoever moves it, on feet that do not slide; `ragdoll = 8` lets the body fall when the thing is destroyed |
| [`combat`](../orbs/combat) | `states` and `team`: health, damage, states and abilities by the `.rules` beside the program, and trees of what one can learn by the `.talents`, with experience, levels and points |
| [`inventory`](../orbs/inventory) | `carries`, `pickup` and `holds_goods`: bags, what lies about and chests, by the `.goods` |
| [`story`](../orbs/story) | quests by the `.quests`, that follow the facts of the game, and `talks`: somebody to talk with, by the `.talks` |
| [`ai`](../orbs/ai) | `mind`: figures that see, remember, choose and act, by the `.minds`. `walk_speed`, and `GoTo` finds the way round what is `solid` |
| [`2d`](../orbs/2d) | ground in the plane as rows of signs, `rows`, somebody who `runs` and jumps on it, and `crate` |
| [`wildlife`](../kits/wildlife) | `animal = "wolf"`, `"stag"` or `"hind"`: a body on four legs that goes where the thing goes, bites and flinches; `lies_dead = 8` lets it lie on its side when the thing is destroyed |
| [`town`](../kits/town) | walls, houses and roads that are drawn with a `line`, and are firm |
| [`terrace`](../kits/terrace) | stone with grass on it in any size, ramps, gates, arches, and hills far off |
| [`foliage`](../orbs/foliage) | `plant` in the scene grows |
| [`effects`](../orbs/effects) | `effect` in the scene burns, smokes or sprays |
| [`nursery`](../orbs/editor) | the tool Plants in the editor |
| [`arches`](../kits/arches) | how that looks: light stone, moss, old arches and the Orion figure. `stands` is a part of it |
| [`lampwood`](../kits/lampwood) | or a wood at night, with `lamp` |

`use ai` brings all that `ai` has. `use ai (walk_speed)` brings only the part with that component, the way to go and not the minds, and hides no name of the orb: a game pays for what it asks for.

With these orbs the ring of the editor has the states, minds, goods and talks of the game for the thing one points at, and F3 shows what the nearest figure is, wants and has
just been through (F9: the next). A finished game has neither. A game and an orb of your own put theirs there with one system, of any name:

```orion
system moods() -> list of PlayDeed: [PlayDeed{name: "Angry", kind: "Mood", values: {"mood": "\"angry\""}, sign: "fire"}]
```

`values` is what a press writes for the thing in the scene, and `kind` the ring it stands in: a new kind is a new ring, and one there is gets one more. With more than twelve
kinds the smallest stand together under More.

What a kit draws by itself the editor knows nothing of, so a press on it goes through to what stands behind. A system in the kit says while
`in_editor()` what room each thing takes, and then it can be picked, framed and pulled: `takes_room(it.look, middle, size, turned)`.

How a game begins is in the `start.or` of [`engine`](../orbs/engine/start.or), and of [`2d`](../orbs/2d/start.or) for the plane. What the game says
itself goes before what stands there.

## Begin a game

```sh
orbit new mygame        # empty: a window, a camera and a scene with nothing in it
orbit new mygame 3d     # a course over the hills, with stars to take and somebody who runs and jumps
orbit new mygame 2d     # a course in the plane, somebody who runs and jumps, stars to take and a ring to reach
orbit new mygame adventure    # a yard with somebody to talk to, two quests, a bag and a chest
orbit new mygame windowless   # a program without a window, with a `main`
cd mygame && orbit run  # or: orbit run --page
```

Each is a scene, what is on the screen, and a file of code for each part of the game, from [`templates`](../templates).

## The folder of a game

As [`examples/showcase`](../examples/showcase) has it. Only the first file must be there.

| | |
|---|---|
| `game.or` | a line of `use` for each part of the game; called what the game is called |
| `coins.or` `heroes.or` ... | the parts, each with its components, events and systems |
| `beasts.rules` `beasts.minds` | health, states and abilities, and what figures want, with `use ai`; `.goods`, `.quests`, `.talents` and `.talks` in the same way. All files of a sort are read together, and again when they are saved while the game runs |
| `swords.data` | the swords there are, when the code says `data Sword: harm: f32 = 10`. Every file `.data` is read, and the editor shows them as tables under **Data** ([more](../orbs/world/docs/data_files.md)) |
| `scenes/` | places, as `.scene` |
| `ui/` | what is on the screen, as `.ui`. `ui/coins.ui` goes with `coins.or`: without `use coins` neither is there |
| `models/` | `model = "lantern"` in a scene looks like `models/lantern.glb`. A `.gltf` or an `.obj` that is put there is made into one, and with Blender on the computer a `.blend`, `.fbx`, `.stl` or `.ply` |
| `sounds/` | `.wav` and `.ogg`, when the game has its own. An `.mp3`, `.flac` or `.m4a` is made into an `.ogg` with Blender |
| `marks/` | names the game begins with, as `.png` and `.tune`, in the order that `opening` in `game.config` says |
| `fonts/` | `fonts/cinzel.ttf` is `cinzel` in `letters` and `titles` of `menu_look = Theme{..night(), titles: "cinzel"}`: the game, its menu, settings and hints are written in it. TrueType only, and a font made small with `tools/font_for.py` makes a smaller game |
| `game.config` | the window, the sound and other settings the game begins with. `first = "menu"` shows the menu while the world is made. `touch = true` under `steering` is for a game that is played with fingers as well: a thumb stick and round buttons come, and a prompt such as `[talk] Talk` is itself what one presses |
| `Orbit.toml` | the name and version, which Orion it is for, what goes along, how a phone holds it, and under `[allow]` what the orbs of others may reach |

With an `Orbit.toml` there, `use heroes` takes in `heroes.or` from the same folder:

- What another file is to use is marked `public`. The rest is the file's own.
- What the game calls something goes before what an orb calls the same.
- A file may not be called what an orb is called. The compiler says so.

Several people work on it with `git`: a new project has a `.gitignore`, and changes to the same scene are joined
[thing by thing](../orbs/live_link/docs/merge.md). On a computer without a screen `orbit test` and `orbit package` do the same as elsewhere, so a server
can test each change and make the finished game.

## What others do, and what we do

| | how a game is joined | what we took | what we do another way |
|---|---|---|---|
| **Bevy** | plugins add systems to an app, and the data is found by its types when the game runs | small parts that hook themselves in | The order is the one it is written in. That two parts do not fit is told when it is built, not when it runs |
| **Unity** | components on things in a scene, set in an editor | a scene in a file that is changed while one plays | All is text: a person, a program and `git` read the same thing. No part changes another behind its back |
| **Unreal** | large ready classes for a game, a player, a match | whole games to begin from | Nothing to inherit: what one does not want is a line that is not there |

What comes of the game being one value:

- **Saving, going back in time and playing over a net** are the same thing: the value is kept, or sent.
- **New code goes into a game that runs**, since the code owns nothing.
- **A test plays a whole match without a window**: `goes_on(e, first_stood(e), 30)` is thirty seconds of it, where `e` is `orion_engine()`.
- **What is shown lies between two steps.** `now.part` is how big a part of the way this picture is. So a screen with 120 pictures a second shows 120
  different ones, though there are sixty steps.

## How fast it goes

- **A system goes on all cores by itself** when it changes only the components of its own thing. What it sends, spawns, adds, removes and
  destroys is laid together in the order of the things, so the answer is the same on one core, on all of them and on the web. One that
  changes a singleton goes from thing to thing, and so does one that says something to the rest of the program: `log`, a slot, a file.
  So count with an event, or let a system of its own count, where there are thousands.
- **What few have costs little**: places in the world where nobody has all that a system asks for are passed by 256 at a time.
- **`all(..)` is gathered once** and given to every system that asks for the same components, until something in it has changed. Ask for no more than is read.
- **Events of one kind are heard together**, and so are many that are spawned at once.
- **Write out what is born where it is spawned**, `spawn(edit world, Entity{at: some(p), life: some(5)})`, where there are thousands: that goes three times as
  fast as an `Entity` made in a function of its own, as nothing is wrapped up first.

## Not there yet

- Two systems do not go at the same time as each other: each of them goes on all cores instead.
