# hero

A figure that somebody steers. It walks, runs, jumps, climbs, comes up over edges, swims
and dives, rides lifts, and lifts, carries and throws what is loose. It is one of the figures of
[`motion`](../../motion/docs/motion.md), among bodies of [`physics`](../../physics/docs/physics.md).

```orion
type Game: who: World, bodies: Column<Body>, space: Space, crowd: Crowd, heroes: Column<Hero>

id = create(edit g.who)
put(edit g.crowd.figures, g.who, id, figure(person(1.75), vec3(0, 0, 0), vec3(0, 0, 1)))
put(edit g.heroes, g.who, id, new_hero())

hands_to(edit g.heroes, g.who, id, HeroHands{..no_hero_hands(), way: vec3(0, 0, 1), run: true})
move_heroes(edit g.heroes, edit g.crowd, edit g.bodies, edit g.space, edit g.who, 1 / 60)
lead(edit g.crowd, edit g.bodies, g.who, ground, 1 / 60)
simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
catch_up(edit g.crowd, edit g.bodies, edit g.space, edit g.who, 1 / 60)
```

- **It is told by its hands.** `HeroHands` is where to go, where to look, where to throw, and
  which of six buttons are down. It does not matter whether a person, a recording, another
  computer or a program fills them in, and the same hands give the same steps.
- **It knows no camera.** `way` is a direction in the world, so turn the stick by your camera
  first. With `face` it looks one way and goes another, as in a game seen through its eyes;
  without, it looks where it goes. `eyes_of` is where the eyes are, without the head's rocking.
- **It stands on what is there.** Rays find the ground, so crates, roofs, lifts and hills
  need nothing said about them. The `ground` that `lead` takes is for all the others.
- **It does not walk into a wall.** Steered at one it slows, stands there and looks at it; at a slant
  it goes along it.
- **`crouch`** takes it down to two thirds of its height, at a slower walk, and under something low it stays
  down until it is out again.
- **`peek`** by a corner leans it out on the side that is open, for as long as it is held. `eyes_of` goes along,
  and `leans_out` says how far.
- **It puts a shoulder to a wall** when it is steered on into it at a walk: with bent knees and a hand on the wall it
  sneaks along it, crouched too, and stays there until it is steered away, runs or jumps.
- **It touches what is near.** It has a hand on the wall it walks along, both on one it stands before, rests them on
  a crate, and leans with its shoulder or its back against a wall when it has stood by it for two seconds.
- **`jump`** is higher the longer it is held, and works a moment after an edge and a moment
  before the ground. In the air, against a wall, it comes up over an edge it can reach.
- **`crouch` at a run is a slide** on its behind: it slows by itself, `way` steers it, and it ends crouched, or at a run if `run` is held.
  Under something low it slides on with `run` held, and stays crouched until there is room. A body of 1.75 m needs 1.2 m; lower than that stops it.
  A roof that slopes down presses its head down a little at a time.
  Down a slope steeper than 17 degrees it gains speed, and there a walk is enough to begin. `jump` or letting go of `crouch` ends it.
- **It climbs what the game says may be climbed**, and no other wall: a body that is in `climbed_layer` of
  [`physics`](../../physics/docs/physics.md) too. HeroHands and feet take hold of the edges that stand out from it and that the arms reach, with the fingers over them. `way` climbs, `jump` leaps
  upwards or away, and `grab` lets go.
- **It swims** where the water is too deep to stand in. `water_over` says how high the water is
  where it is, in each step where there are waves: [`sea`](../../water/docs/sea.md) answers that with `sea_high`.
  `jump` is up and `grab` is down for as long as they are held, and `way` may point there as well. It
  wades slowly where it is shallow, finds its feet by itself, and comes up on a quay or a boat.
- **It weighs something.** It gathers itself for a jump, and lands softer or deeper by how fast it
  came down; who lands running runs on. From one thing to another its limbs go on as they went and come over softly, as
  heavy as they are, so that nothing jumps. Up a steep hill it walks slower.
- **`grab`** lifts the nearest loose thing before it, up to `strength` kilos, and puts it down
  again. What is heavy makes it slow. The load is a body all the while: it stops at walls,
  and is dropped when it gets stuck. **`throws`** throws it where `aim` says, a ball far and a crate less.
- **It falls only when the game says so**, with `fall` in [`motion`](../../motion/docs/motion.md): it drops what it holds, and gets
  up again by itself. A hit makes it stagger, and a landing from high up goes deep in its knees. With `falls = true` a
  hard hit, and a landing faster than `hurts_at`, throw it over as they do everybody else.
- **`rides`** is for when somebody else moves it, as [`ride`](ride.md) does on a horse: it is left
  alone, drops what it holds, and goes on from where it is when `rides` is false again.
- **Change a `Hero` as you like**: `walks`, `runs`, `leaps`, `strength`, `climbs`, `falls`, `hurts_at`, `swims`.

| | |
|---|---|
| make one | `new_hero` `put_hero` |
| what it wants | `no_hero_hands` `hands_to` |
| water where it is | `water_over` |
| a step of time, before `lead` | `move_heroes` |
| how it is | `carried_by` `is_climbing` `is_airborne` `is_swimming` `is_low` `is_sliding` `leans_out` `eyes_of` |
| held by recordings, among what is near | `among_things` |
| what a camera behind it sees past | `clear_past` |

[`steer`](../../input/docs/steer.md) makes `HeroHands` out of keys, pads and fingers easy. A step in a
ruin with all of this takes about 0.2 ms on one core.

## What it does not do

- Run out of breath, carry anything as it swims, hang by its hands from an edge, or climb what leans out far.
- Animals can be steered too, but not climb.
- Carry somebody, or carry with two.
