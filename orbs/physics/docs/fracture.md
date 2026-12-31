# fracture

What is built can be torn down. Walls, houses and anything else of many blocks stand until
somebody hits them, and then break as they are built: a hole where the ball went in, a
gable that falls when what carried it is gone, rubble that lies there afterwards. On top of
[`physics`](physics.md) and [`world`](../../world/docs/world.md).

```orion
type Game: who: World, bodies: Column<Body>, space: Space, ruins: Ruins

edit g = Game{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0)), ruins: new_ruins()}

wall = loop i in 0 until 20: collect block_of(box(vec3(1, 1, 1)), vec3(i % 5, 0.5 + i // 5, 0))
number = put_up(edit g.ruins, edit g.bodies, edit g.space, edit g.who, wall, (_p: Vec3) -> f32: 0)

crumble(edit g.ruins, edit g.bodies, edit g.space, edit g.who, 1 / 60)
```

`crumble` is a step of time, instead of `simulate`.

- **What stands costs next to nothing.** It is one body that never moves. A town of 7,000
  blocks takes no time until somebody hits it.
- **It breaks the same way every time**, on one core, on all of them and on the web, as
  long as `dt` is the same. All of it is values: `kept = g` keeps the moment and `g = kept`
  goes back to it. What stands is shared between the moments, so keeping many is cheap.
- **To build while the game runs is cheap.** What holds on to what is found out a little in
  each step, or at once if somebody hits it before that. When a whole town is loaded,
  `get_ready` does all of it.
- **No joints to set up.** Blocks that touch hold on to each other, by as many square metres
  as they share. However it is built it stands: only what it loses can bring it down.
- **What is large is ordinary bodies.** It rolls, lands on others and goes to
  sleep, and anything heavy and fast enough breaks what it meets.

| | |
|---|---|
| build and take away | `block_of` `new_ruins` `light_ruins` `put_up` `get_ready` `look_around` `pull_down` |
| a step of time | `crumble` |
| a push from a place | `blast` |
| a push that stays | `press_ruins` |
| where each block is | `where_is` `still_up` `is_calm` |
| a form in shards | `shatter` `shape_sides` |

`where_is(g.ruins, g.bodies, g.who, number, i)` says where block `i` is, and how it is
turned, whether it stands or has fallen: draw it there, as it was drawn before.

## What decides how it breaks

A block has a `tough`: joules for each square metre that holds it. Stone in mortar is
3,000, and timber about 6,000 at 600 kilos a cubic metre.

| in `Ruins` | |
|---|---|
| `juts` | metres that blocks may go on without anything under them |
| `bears` | pascals a block takes before it is crushed |
| `splits` | joules for each kilo that break a block into shards; 0 never |
| `shards` | no more than this many of them |
| `chunk` | blocks that at most fall as one |
| `crumbs` | kilos; what is lighter flies and bounces, but pushes nobody and costs next to nothing; 0 makes all of it real |
| `crowd` | when more than this many are on the move, what falls stays in larger pieces |
| `most` | so many bodies at most have come loose; after that the rest are crumbs |
| `lowest` | what comes loose is gone below this height |

Small shards lie in `ruins.bits`, those with a `count` of 0: draw them with `shape_sides`. The
larger ones are bodies, in `ruins.chunks`.

## What pushes from the side

`press_ruins(edit g.ruins, number, pushed)` says how many newtons each block is pushed with, by water,
wind or a crowd, until it is said again. Every push goes down to the ground through what
carries it. Where a wall is too thin for that it turns over or slides, and what stood on it
falls. The orb [`water`](../../water/docs/water.md) does it for walls that hold water back.

## Shards of anything

`shatter(edit space, shape, count, seed)` cuts a form into pieces that fill it, for a vase or
a pane of glass. Each is a shape for a body of its own, and `shape_sides` gives the corners
to draw it with.

## What it does not do

- Bend, or crack without coming loose. The plane: this is for space.
- Give back the room of what is pulled down: the space keeps its forms, as `physics` does.
- Let small pieces lie in a heap on each other, or be pushed: `crumbs` is what that costs.
- Run as fast on a phone as on a computer: start with `light_ruins()` there.
- Show every stone when a whole town comes down at once: `crowd` holds it back, so that a
  step does not take too long. Raise it where there is time.
