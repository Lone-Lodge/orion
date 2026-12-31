# physics

Bodies that fall, meet, stack and come to rest, in the plane and in space. They lie in
a column of [`world`](../world), like everything else an object has.

```orion
type Game: who: World, bodies: Column<Body>, space: Space

edit g = Game{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0))}

floor = create(edit g.who)
put(edit g.bodies, g.who, floor, fixed(box(vec3(50, 1, 50)), vec3(0, -0.5, 0)))

id = create(edit g.who)
put(edit g.bodies, g.who, id, Body{..body(ball(0.5), vec3(0, 10, 0)), bounce: 0.5})

simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
```

- **The answer is the same every time**, on one core, on all of them and on the web, as
  long as `dt` is the same. Bodies and space are values: `kept = g` keeps the moment,
  `g = kept` goes back to it, and the same steps from there give the same again.
- **Metres, kilos and seconds.** A body is as heavy as water, grips like wood and does
  not bounce until you say otherwise.
- **The plane is a part of space.** `circle`, `pill`, `rect` and `polygon` stay in
  z = 0 and turn only about z. They are bodies like the others.
- **Change a body whenever you like**: its place, speed, mass, shape. `simulate` sees
  who is not as it left them. A body of mass 0 is moved only by its own speed, as a lift.
- **What is still costs next to nothing.** A pile that has been still for half a second
  rests, and wakes when something touches it or what it stood on goes away.
  Those that touch rest and wake together. In a large heap somebody always rocks a little:
  give each `wakes_at: 0.5` and they rest one by one, and only wake for what comes at them
  faster than that, in metres a second. `fracture` does so with rubble.
- **What is fast does not go through walls**: a bullet stops at the first one.
- **A body without numbers harms nobody.** One whose place, speed or mass is no number or has
  no end stands where it is and meets nobody until it is put right. `can_be(b)` tells.
- **A ghost is met but not felt**: a door that opens, a coin to pick up. Bits in `group`
  and `meets` say who can meet whom at all, see "Layers".

| | |
|---|---|
| shapes in space | `ball` `capsule` `box` `hull` |
| shapes in the plane | `circle` `pill` `rect` `polygon` |
| one shape of several | `piece` `made_of` |
| one that stands and loses pieces | `standing_shape` `pull_out` `take_down` `is_out` `beside` `beside_some` |
| ground | `land` `hills` `hills_again` |
| bodies | `body` `fixed` `body_matrix` `pushed` `is_resting` `can_be` |
| layers | `things_layer` `fallen_layer` `figures_layer` `camera_layer` `climbed_layer` `all_but` `new_body_layers` `layers_of` |
| joints | `pin` `hinge` `slide` `weld` `wheel` `rope` `rod` `spring` |
| a step of time | `new_space` `simulate` `next_step` |
| the same on a thread of its own, for many bodies | `physics_thread` `step_physics` `body_at`, see [docs/threaded.md](docs/threaded.md) |
| what is where | `meetings` `ray` `near_by` |

`hull` and `polygon` take points and answer `none` when they all lie in a line or a
plane. The space keeps the corners, so make a hull once and use it for many bodies.
`body_matrix(b)` is the matrix to draw a body with.

## Layers

A body is in one or more layers, its `group`, and `meets` those it says. Two that do not both meet each other go through each
other, and a ray goes by the same rule as a body:

```orion
fence = Body{..fixed(box(vec3(4, 2, 0.1)), at), meets: all_but(camera_layer)}
ray(g.bodies, g.space, g.who, from, way, 20, group: camera_layer)     # sees past the fence
ray(g.bodies, g.space, g.who, from, way, 20, meets: figures_layer)    # sees nothing but figures
ray(g.bodies, g.space, g.who, from, way, 20, past: some(me))          # sees past one of them
```

Five mean the same in every orb: `things_layer`, where a body is unless it says otherwise, `figures_layer` and `fallen_layer`
of [`motion`](../motion/docs/motion.md), `camera_layer`, which figures let
through, and `climbed_layer`, where what one may climb is too. The other 27 are yours: `layers_of(edit layers, "blue")`
gives a name its bit, with `layers = new_body_layers()`.

## One body of several shapes

```orion
hammer = made_of(edit g.space, [piece(box(vec3(0.05, 0.5, 0.05)), vec3(0, 0, 0)), piece(box(vec3(0.3, 0.12, 0.12)), vec3(0, 0.3, 0))])
put(edit g.bodies, g.who, id, body(hammer, vec3(0, 2, 0)))
```

It has the middle and the weight of all its parts, and they never come apart. Make a shape
before the call that uses it: `add(edit g, body(made_of(edit g.space, ..)))` changes `g`
twice at once.

## What stands and loses pieces

`standing_shape` is one shape of thousands of pieces, for a `fixed` body: a wall or a whole house.
It costs a step no more than one body until something comes near. `pull_out(edit g.space, wall, 7)`
takes a piece away, and what lay on it wakes; `beside` says which pieces lie against each
other, and `ray` answers in `part` which of them it found. The orb [`fracture`](../fracture)
lets such walls break.

## Ground

`hills` takes rows of heights, `land` corners and three numbers for each triangle, against
the clock seen from above. Ground is for `fixed` bodies in space, not in the plane. It is
hollow: what comes from above stays there. Nobody trips on an edge where the ground goes on
flat or turns up, and one of 131,000 triangles takes a second and a half to make. `hills_again` gives one other heights in the same place in `space`.

## Joints

A joint is a part of an object of its own, in `space.joints`:

```orion
door = create(edit g.who)
put(edit g.space.joints, g.who, door, Joint{..hinge(g.bodies, frame, panel, vec3(0, 1, 0), vec3(0, 1, 0)), from: 0, to: 1.5})
```

| | what it leaves free | `from`, `to`, `goal` |
|---|---|---|
| `pin` | to turn all ways: a chain, a shoulder | how far it leans |
| `hinge` | to turn about an axis: a door, a mill | the angle, 0 as they stood |
| `slide` | to go along an axis: a lift, a drawer | how far it has gone |
| `wheel` | to turn about its axle and spring | how far the spring has gone |
| `rope` `rod` `spring` | all but how far apart two places are | how far apart they are |
| `weld` | nothing | |

- **They are made as the two stand now**, with places and axes in the world.
- **Change it whenever you like**: `drive` and `force` are a motor, a `force` with a `drive`
  of 0 a brake, `stiff` and `calm` a spring towards `goal`. Turn a wheel's `axis_a` to steer.
- **It breaks** when it holds with more than `breaks_at` newtons or `bends_at` newton
  metres, and is then `broken`. What hangs in it swings when it is hung there, so a weld
  should bear about twice what rests on it.
- **It is gone** when its object is removed, or one of the two bodies.
- **The two no longer meet each other**, but for `rope`, `rod` and `spring`; `meets` says so.
  A door that hangs on the ground itself falls through it unless `meets` is true.

## What it does not do

- Ground in the plane. What breaks is in [`fracture`](../fracture).
- One pile where everything touches is cut up and shared by all cores from 600 touches, but
  not when something in it is joined: that one is worked out on one core. Many piles share
  all of them, and so do many chains.

The room of physics in [`examples/showcase`](../../examples/showcase) is a place to try it.
