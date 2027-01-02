# adventure

One figure to steer among solid things, with a camera, ready made. A whole game to walk
around in, with keys, mouse, pad or fingers:

```orion
use character
use gpu
use math
use physics
use render
use math
use window

type Game: a: Adventure, render: Render, blocks: Copies, models: Mannes

define begin(_s: Screen) -> Game:
    floor = fixed(box(vec3(60, 2, 60)), vec3(0, -1, 0))
    step = fixed(box(vec3(4, 1, 4)), vec3(0, 0.5, 6))
    drawn = [copy(floor.at, vec3(60, 2, 60), vec3(0.35, 0.45, 0.2)), copy(step.at, vec3(4, 1, 4), vec3(0.6, 0.55, 0.45))]
    Game{a: new_adventure([floor, step], vec3(0, 0, 0)), render: new_render(), blocks: copies(model(box_mesh(vec3(1, 1, 1))), keep_data(drawn), matte), models: figure_models()}

define frame(before: Game, s: Screen) -> Game:
    edit g = before
    _ = go_on(edit g.a, s)
    draw_scene(edit g.render, view(s, g.a.eye, day(9)), [g.blocks] + figure_copies(g.a, g.models))
    g

define main(): show("A walk", 1280, 800, begin, frame)
```

W A S D or the left stick walk, shift runs, space jumps, and climbs when a rock is in the
way. E takes and lets go, F throws. C crouches, and stands up again, and at a run it slides; Q, held, leans out past a corner, and the camera goes along. The mouse turns the view while it is pressed.

- **`new_adventure(things, at, actions)`**: `things` is a list of `Body`, `at` where its feet
  begin. `add_body` puts in more later, and `copy_of_body` is a box or a ball as something
  to draw, where it lies now.
- **It looks along z** when it begins, or the way that is last in `new_adventure` and
  `begin_again`. Who falls `a.deepest` metres, 40 if you say nothing, begins again.
- **`walk_ahead()`**, in every picture before somebody walks, makes the body and the moves on another core, so that no
  picture is late when the walk begins. It is true from when all is there.
- **`water_stands(edit a, high)`**, before `go_on`, says how high a sea or a lake stands where the figure
  is: it wades and swims by itself, the button for jumping is up in deep water, and the ones for taking and for crouching are down.
- **`a.told = some(hands)`** makes the figure do that instead of what the player says, who then steers something
  else, such as a boat. `none` gives it back.
- **`lift_all(edit a, by)`** takes everybody up with a ground that rises under them, as with [`acre`](../../editor/docs/acre.md).
- **`add_walls(edit a, stones)`** puts in a house or a town of any number of `Piece`, as one
  thing that costs no more than one body.
- **`near = ground_under(edit a, near, ground)`**, before `go_on`, makes a land firm however large it is: `ground` says how
  high it is in a place, a few squares go along with the figure, and who is under the land is put on it. `none` the first time.
- **`those = things_under(edit a, those, things)`** is the same for what stands about in a large land, as trees: `things` says which bodies
  there are near a place, and only those near the figure are in the world.
- **`leaves_tracks(edit t, edit soles, a, ground)`**, in each picture, lets everybody leave tracks in the grass, the snow and the sand of
  [`tracks`](../../foliage/docs/tracks.md). `soles` is what `new_walk_treads()` began.
- **`go_on(edit a, s)`** once for each picture. It goes on in steps of a sixtieth of a second,
  whatever the screen does, and answers with what somebody wants. In a game made with
  [`play`](../../engine/docs/play.md) it is called in `step`, and an `Adventure` can be all of its game: it is only data.
- **`go_by(edit a, t.hands, t.step)`** is the same for a game made with [`engine`](../../engine/docs/engine.md), which has
  read the keys already. Give the engine `figure_actions()`, and see [`templates/3d`](../../templates/3d).
- **Actions of your own** go after those of the figure, and `go_on` says when they are wanted:

```orion
a = new_adventure(things, at, figure_actions("Hopp", "Ta", "Kast") + [action("pause", ["escape", "start"])])
if wants(go_on(edit a, s), "pause"): ...
```

- **With a menu** of [`ui`](../../ui/docs/ui.md), give `go_on` the screen that `rest_of` answers, and put
  `thumb_parts(a.steering, s)` in yours for the buttons of a telephone.
- **It moves as real people did**, in recordings that come with [`mimic`](../../motion/docs/mimic.md), when it stands, walks, runs,
  stops and turns. `a.recorded = false` leaves that to the rules of `motion`. Name where the recordings come
  from in your game: the line to use is in the README of `mimic`.
- **`act_begins(edit a, "kneel")`** and it kneels, sits, talks, drinks or waves: the names are in the README of `mimic`.
  `act_begins_at(edit a, "sit 1", seat, ahead)` sits down on that very seat. `act_ends(edit a)` lets it rise, and so does
  who steers it away. `acting(a)` is the name of what it does now, or "".
- **On a horse** it sits by [`ride`](ride.md), see "On a horse of another kind" there.
- **The camera is not stopped by who it follows**, nor by other figures. With a wall right behind it, it goes up and looks down
  over the head, and where there is no room at all the figure is not drawn.
- **Under a low roof** the camera comes down behind the figure by itself, and up again when there is room.
- **`a.inside = true`** looks through its eyes, and `a.how = over_shoulder()` past its shoulder.

## When you want more

Nothing is hidden. `a.bodies`, `a.space` and `a.who` are the world of [`physics`](../../physics/docs/physics.md);
`a.heroes.items[a.id.slot]` is the [`hero`](hero.md), where one says how fast it runs and how
high it jumps; `a.crowd` takes more figures of [`motion`](../../motion/docs/motion.md), for whom a function last in
`go_on` says how high the ground is; `a.steering` and `a.camera` are those of [`steer`](../../input/docs/steer.md) and [`camera`](../../camera/docs/camera.md).
A game that needs another order of things makes the same calls itself: `go_on` is short, and
a good place to begin from.

## What it does not do

- Two who are steered in one picture.
- Draw the world: only the figures.

## In a game of components

`use character` in a game without `main` is enough. In the scene, `walks = true` with `player = 1` is the figure one steers, and `solid = true` is
something to stand on and go round, as large as its `form`. The camera follows by itself. It is in [`systems.or`](../systems.or).

**A body of your own**: put `knight.glb` in the folder `models`, and `model = "knight"` on the one who walks. It stands, runs, jumps, climbs and slides as the figure that comes with
the engine, on legs and arms of its own length, as long as it has two of each with bones in them. It is as large as in Blender, or as `size` says. No skeleton of a
certain kind is needed: names as Mixamo, Blender, Unreal and most others write them are understood, and the console says what is missing.

A land that is no thing in the scene, but a mesh of your own, is told of in `before_start()`: `walk_on(high_at)`, with a function that says how high
it is in a place. Without that it is only seen, and one walks through it.
`walk_on_land` tells of more: how high the water stands, what is heard under a foot, and the trunks one goes round. For a land of [`terrain`](../../terrain/docs/terrain.md) all of it
is one line, with ice that bears and snow that is heard: see [`outdoors`](../../weather/docs/outdoors.md).

`lets_through` says what goes through a thing that is `solid`, one name or several:

```
thing fence:
    solid = true
    lets_through = "camera"         # it stops who walks, and the camera sees past it
thing blue_door:
    solid = true
    lets_through = "blue camera"    # only for who has `layer = "blue"`
thing hero:
    walks = true
    layer = "blue"
```

**A blow or a wave while it walks**: `send(edit world, PlayMove{to: hero, move: "sword/Slash"})` has it do a movement of its model or of the folder `moves` once, with all of
the body when it stands and with what is above the legs when it is on its way. `moves = "wave"` on it in the scene does it over and over. It lets go while the figure falls, climbs, slides or swims.

Its steps are heard, recorded and never two alike in a row, softer when it steals along and harder when it runs or comes down from a jump. `underfoot = "wood"` on a
thing that is `solid` says what it sounds like to walk on, by the names of `material_of` in [`sound`](../../sound/docs/sound.md); without it, it is stone, and the land is grass
(`WalkSteps.ground`). Whoever lays a ground of its own writes `Footing.on`, as the kit `terrace` does. They are in the group `steps` of the mixer, and `WalkSteps.loud = 0` is
for a game with steps of its own. Who has no such system asks `steps_heard`.

**Doors and what lies loose** answer who walks:

```
thing door:                     # opens for who comes, away from them, and shuts behind them; for who has a `walk_speed` too
    solid = true
    door = true                 # `false` is a locked one
thing crate:                    # falls, slides when one walks into it, is taken with E and thrown with F
    form = box((0.5, 0.5, 0.5))
    loose = 12                  # kilos; it can lift some twenty
```

A thing with `form` or `model` that is larger than half a metre and says nothing of `solid` is named once in the console, since one walks straight through it.
`solid = false` says that it is meant.

**A model is as firm as it looks**: `solid = true` beside `model = "rock"` stops who walks at every side of it, and lets them in under the branches of a tree.
One that is `loose` falls and rolls as the box round it. `send(edit world, Push{to: me, way: vec3(0, 5, 0)})` makes it hop.

Both are heard, by `underfoot` or else as wood. A thing with `form = ball(0.2)` rolls. A door is as wide as its form and hangs by the edge at the low end of it:
see [`hinges`](../../building/docs/hinges.md). What is `solid` may be moved, come and go while somebody stands there.

Water answers who is in it, where the land says how high it stands (`wet` in `LandTold`): each step, stroke and fall is heard, and `use effects` shows the
drops. A game with water of its own gives `WalkWater.came` to `stirs` in `sea` for the rings. One that steps by itself asks `splashes_heard`, which tells of each step, stroke, fall and rise, with where on the water and how hard:

```
loop s in splashes_heard(edit wet, a, dt):
    stirs(edit country.rings, s.at, s.hard, screen.time)      # rings, `sea`
    water_splash(edit fx, s.at, s.hard)                             # drops, `vfx`
    _ = play_at(edit ears, splash_on(turn, s.hard), s.at)     # `thuds`
```

with `wades` in `sea` in every picture for the wake. `country` is a `Vista`, and `waters(country, screen.time)` draws them.

`posture` on the figure puts right how it moves, as a hand that does not reach. Pull its hand, foot or head in the editor: see [`animate`](../../editor/docs/animate.md).

A plain wall cannot be climbed, only what one reaches the top of. `climbable = true` beside `solid` makes a thing one that can:
a rock, a ladder, ivy. Hands and feet take hold of whatever stands out from it, if that is climbable too.

`camera` and `figures` are there from the start, and the rest are names of your own. A name that nobody has is said in the log.
The camera never stops at a figure, whether it stands or has fallen. In code it is the same with `group` and `meets` of a `Body`,
see "Layers" in [`physics`](../../physics/docs/physics.md).

It brings settings for the menu too: how fast the mouse and the stick turn the view, whether up is down, how much is seen at once and whether the view turns along.
