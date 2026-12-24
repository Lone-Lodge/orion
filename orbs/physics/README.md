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
- **What is fast does not go through walls**: a bullet stops at the first one.
- **A ghost is met but not felt**: a door that opens, a coin to pick up. Bits in `group`
  and `meets` say who can meet whom at all.

| | |
|---|---|
| shapes in space | `ball` `capsule` `box` `hull` |
| shapes in the plane | `circle` `pill` `rect` `polygon` |
| bodies | `body` `fixed` `place_of` `pushed` `is_resting` |
| a step of time | `new_space` `simulate` |
| what is where | `meetings` `ray` `near_by` |

`hull` and `polygon` take points and answer `none` when they all lie in a line or a
plane. The space keeps the corners, so make a hull once and use it for many bodies.
`place_of(b)` is the matrix to draw a body with.

## What it does not do

- Joints, ropes and motors.
- Hollow shapes, ground made of triangles, and one body of several shapes.
- One pile where everything touches is worked out on one core. Many piles share all of
  them.

`examples/castle` is a castle of loose bricks to throw balls at.
