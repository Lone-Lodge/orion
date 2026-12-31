# soft

Jelly that wobbles, balls that flatten, tin that keeps its dent, a car that crumples, and mud
that takes a mark. On top of [`physics`](../../physics/docs/physics.md), whose bodies it pushes and is
pushed by, and drawn with [`render`](../../render/docs/render.md).

```orion
type Game: who: World, bodies: Column<Body>, space: Space, softs: Column<Soft>, paints: Paints

define fill(edit g: Game):
    cube = create(edit g.who)
    put(edit g.softs, g.who, cube, soft_of(cushion_mesh(vec3(1, 1, 1), 0.12, 6), vec3(0, 3, 0), 0.25, jelly, glassy_coat(vec3(0.9, 0.1, 0.2))))
    drum = create(edit g.who)
    put(edit g.softs, g.who, drum, soft_of(drum_mesh(0.3, 0.9), vec3(2, 0.45, 0), 0.15, tin, metal_coat(vec3(0.2, 0.4, 0.8))))

define step(edit g: Game):
    move_softs(edit g.softs, edit g.bodies, g.space, g.who, (_p: Vec3) -> f32: 0, 1 / 60)
    simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
```

`drawn_softs(g.softs, g.who, g.paints)` is what `draw_scene` wants, with `soft_paints()` made
once. Let them come last in the scene: what comes later is not seen through the jelly.

- **Any mesh can be soft.** `soft_of` lays a lattice of points round it, about `step` metres
  apart, and hangs the form in it. `at` is where the middle of the box round the form goes.
- **What it is made of** is a `Stuff`: `jelly` `rubber` `foam` `tin` `clay`, or one of your own.
  `Stuff{..jelly, wobbles: 6}` is a firmer jelly.
- **`yields` is what makes a dent.** A place that is pushed further than that from where it
  belongs moves there for good. With 0 it always springs back. `dented` says how deep the
  worst dent is, and `mended` takes them all away.
- **It meets all of `physics`.** A crate lies on jelly and a ball of lead goes far into it. What
  the one gets the other loses, so nothing is gained or lost. Soft things lie on each other
  too, and go to sleep when they are still.
- **A shell on a body**: `soft_worn_by` puts tin round a body that is inside it. The shell goes along,
  takes the blow first and slows the body as it crumples. So a car is made.
- **By hand**: `felt_along` finds what a finger points at, `grab` holds on to it, `let_be` lets go
  and `shove` is a blow.
- **The answer is the same every time**, on one core, on all of them and in a page, as long as
  `dt` is the same. A `Column<Soft>` is a value: `kept = g` keeps the moment.

| | |
|---|---|
| forms | `cushion_mesh` `round_mesh` `drum_mesh`, or any `Mesh` |
| to make one | `soft_of` `moved_to` `soft_worn_by` `lighter` |
| what it is made of | `jelly` `rubber` `foam` `tin` `clay`, or a `Stuff` of your own |
| how it looks | `coat` `glassy_coat` `metal_coat` |
| a step of time | `move_softs`, before `simulate` |
| to ask | `middle_of` `place_in_soft` `dented` `is_quiet` |
| to touch it | `felt_along` `grab` `let_be` `shove` `mended` |
| mud | `new_mud` `press_mud` `mark_mud` `mud_height` `mud_mesh` |
| to draw it | `soft_paints` `drawn_softs`, or `soft_skins` as one mesh |

## Mud

```orion
edit mud = new_mud(vec3(0, 0, 0), 6, 4)
mark_mud(edit mud, softs, who, dt)
move_softs(edit softs, edit bodies, space, who, (p: Vec3) -> f32: mud_height(mud, p), dt)
press_mud(edit mud, edit bodies, space, edit who, dt)
simulate(edit bodies, edit space, who, dt)
```

A field of heights. The heavier something is and the harder it falls, the deeper it goes, and
what is pushed away lies as a rim round it. `firm` is how hard the mud is to press and `deep` how
far down there is mud. It brakes what goes through it. The hard ground of the game is to lie
under it, at `deep` below.

## How long it takes

On a cloud machine a yard of 1,481 points in 13 things with a car, takes
about 2.5 ms a step on four cores with the physics in it, and 1.3 ms in its light form. `lighter` sets
how many small steps a step is split in, and `step` says most: twice as far between the points
is an eighth as many.

## What it does not do

- Tear: tin crumples but does not crack. For what breaks, see [`fracture`](../../physics/docs/fracture.md).
- Notice itself: a very long, thin thing that is bent double goes through itself.
- Bend finer than its lattice: a dent is never narrower than about `step`.
- Lie on the triangles of `physics`: the ground is the function you hand to `move_softs`.
