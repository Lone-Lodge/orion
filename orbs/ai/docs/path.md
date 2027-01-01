# path

Who is to go somewhere finds the way there, also when a wall has just come down. On top of
[`physics`](../../physics/docs/physics.md) and [`world`](../../world/docs/world.md).

In a game of components `use ai` is all: what has `walk_speed = 2` in the scene goes with `send(edit world, GoTo{to: me, place: vec3(9, 0, 4)})`, round
all that is `solid`, and hears `Arrived{to, reaches}`. `StopWalking{to: me}` ends it. In the plane the same, with `spot3(at)` for the place.
A program with a `main` does it itself:

```orion
type Game: who: World, bodies: Column<Body>, space: Space, paths: Paths

edit g = Game{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0)), paths: new_paths(vec3(-40, 0, -40), vec3(40, 0, 40))}

put(edit g.paths.walkers, g.who, id, walker(vec3(0, 0, 0), vec3(10, 0, 5)))

survey(edit g.paths, g.bodies, g.space, g.who)
guide(edit g.paths, g.who)
```

After `guide` every `Walker` has a `wish`: the way and the speed to go now. `survey` is called
once in every step, and a new `goal` may be set at any time.

- **The map makes itself** of what stands in `physics`: ground, boxes, hulls, houses of
  thousands of stones. Nothing has to be marked or built beforehand.
- **It follows what happens.** A stone that is gone, a wall that is built, rubble that has
  come to rest: only the squares around it are made again, and only those whose way it
  matters to look for another. What moves is not on the map until it lies still.
- **More than one floor.** One can go under a gate and over it, up a stair and in below it.
- **A common door is wide enough**: who is 0.6 m wide goes through 0.8 m, however the house is turned. A step as high as `climb` and a slope
  as steep as `steep` are taken.
- **Doors are opened.** What has `door = true` opens for who goes through it by itself too. They wait until there is room, and those who meet
  in a door go one way at a time.
- **Who cannot get there goes as near as possible**, `reaches` is false, and it goes on by
  itself when a way opens. `can_reach` is known already, so asking costs next to nothing.
- **Nobody walks into anybody.** Those who meet both give way, and to the same side. Who has
  come steps aside for the others, and who has been held up for long turns sideways. Nobody stands in anybody, in a crowded gate either.
- **Other cores do the work.** Squares of the map and ways are begun some steps before they are
  wanted ([`aside`](../../tasks/docs/aside.md)), and taken in at a given step, never sooner.
- **The answer is the same every time**, on one core, on all of them and on the web. `Paths`
  is a value: `kept = g` keeps the moment, and squares that are alike are shared.

| | |
|---|---|
| the map | `new_paths` `survey` |
| ask it | `way` `can_reach` `foot_at` `height_at` `spots` |
| doors | `door_link` |
| those who walk | `walker` `guide` |

`spots(paths, place, 60, 0.9)` answers where sixty can stand around a place, for a crowd that
is to come to the same one.

## With figures

`motion` goes where `wish` says, and gets its ground from the map, rubble and stairs with it:

```orion
survey(edit g.paths, g.bodies, g.space, g.who)
update_with(edit g.paths.walkers, g.crowd.figures, g.who, (w: Walker, f: Figure) -> Walker: Walker{..w, at: f.at, speed: f.speed})
guide(edit g.paths, g.who)
update_with(edit g.crowd.figures, g.paths.walkers, g.who, (f: Figure, w: Walker) -> Figure: Figure{..f, wish: w.wish})
paths = g.paths
lead(edit g.crowd, edit g.bodies, g.who, (p: Vec3) -> f32: height_at(paths, p, 0), 1 / 60)
```

Set `minds: 4294967293` to walk over those who have fallen: `motion` gives their bodies bit 2.

## Doors

In a program with a `main` the door is its own. Say where it is and how far it is open before each `guide`, and open it for who has it as its `link`:

```orion
g.paths.links = [door_link(leaf, vec3(0, 0, 0), 0.25, 0.9, open)]
guide(edit g.paths, g.who)
comes = any(g.paths.walkers.items, (w: Walker) -> truth: w.link is 1 and w.link_far < 1.9)
```

The body `leaf` is then no wall on the map. A locked door is left out of `links`, and is one.

## For whom the map is made

A map is for one size: `new_paths(low, high, wide, tall)`. Give a giant or a mouse one of its
own. `climb` is the highest step, `steep` how flat it is where one can stand, and `lowest`
the height of the water. Set them before the first `survey`.

## How long it takes

In a village of 6,000 stones, 68 by 64 metres, on four cores of a cloud machine: the whole
map 15 ms once, then nearly nothing until something changes. A way across it is found in
less than a millisecond, and sixty who walk take half of one in a step. `plans` is how many
get a new way in one step, and `tiles` how many squares are made again. In a page, with houses
that fall all the time, a step of a village takes 4.0 ms instead of 5.1, and the heavy
ones 6.5 instead of 9.

## What it does not do

- Jump, climb or swim.
- Let large crowds from both sides through a narrow door: ten from each side get through 0.8 m, thirty get stuck.
- Grow: the map has the corners it was given.
- Get out of the way of what comes flying.
- Prefer a road to the grass beside it.
