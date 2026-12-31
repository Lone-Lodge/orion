# motion

People and animals that move. Say where somebody wants to go, and it walks, runs, turns and
stops as its legs allow. Rules put the feet where they stand, and how people hold the rest of
their body comes from recordings and drawings. On top
of [`world`](../../world/docs/world.md) and [`physics`](../../physics/docs/physics.md).

```orion
type Game: who: World, bodies: Column<Body>, space: Space, crowd: Crowd

edit g = Game{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0)), crowd: new_crowd()}

id = create(edit g.who)
put(edit g.crowd.figures, g.who, id, Figure{..figure(person(1.75), vec3(0, 0, 0), vec3(0, 0, 1)), wish: vec3(0, 0, 1.4)})

lead(edit g.crowd, edit g.bodies, g.who, ground, 1 / 60)
simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
catch_up(edit g.crowd, edit g.bodies, edit g.space, edit g.who, 1 / 60)
```

`ground` answers how high the ground is at a place: `(p: Vec3) -> f32: 0`. Those three
lines are a step of time. Put `crumble` from [`fracture`](../../physics/docs/fracture.md) in the middle where
houses can fall. Where nobody can be hit, `walk` alone is enough and needs no physics.

- **Say where, not how.** `wish` is a way and a speed, metres a second. At 1.4 somebody
  1.75 tall walks, at 3 it runs, and a child runs before that. `face` lets it look one way
  and go another.
- **A foot that stands does not slide.** It stays where it was put until it is lifted, and
  the leg is bent to reach it: on a slope, a stair, whatever `ground` says.
- **Who stands is at ease.** The feet stay where they are, the breast breathes, the weight goes over to the other
  leg about every twelfth second, and now and then the head turns a little.
- **Two legs or four.** `person(1.75)`, `dog(0.6)` and `horse(1.6)` are a `Build`, which is only
  lengths. A horse walks, trots, canters and gallops by how fast it goes, and the hooves come
  down in the order they do in each; [`ride`](../../character/docs/ride.md) is about sitting on one.
  Change them for a giant, a horse or something that never was; it finds its own pace.
- **Who is pushed staggers, and who is hit hard falls**: its bones become bodies in
  `physics`, and when it has lain still for a while it gets up from how it lay. People do not fall as sacks: the
  hands reach for the ground where they are about to land and the head is held away from it. They get up as recorded people do, by the
  hands and the knees off the face, and by sitting up off the back. `fall`
  throws somebody when you say so, and `lies_for: -1` leaves everybody lying, limp.
- **The answer is the same every time**, on one core, on all of them and on the web, as
  long as `dt` is the same. A `Crowd` is a value: `kept = g` keeps the moment.

| | |
|---|---|
| how somebody is built | `person` `dog` `horse` `leg_length` `top_speed` `stride_rate` |
| everybody | `new_crowd` `figure` `feet_of` |
| a step of time | `lead` `catch_up`, or `walk` without physics |
| throw somebody | `fall` |
| to draw | `skeletons` `bones` `bone_count` |
| to hear | `new_treads` `footfalls` |
| one skeleton | `pose_of` `rest_pose` `mix_pose` `leaned` `lowered` `joints_of` `bone_at` |
| ready moves | `move_at` `placed` `on_its_feet` `pose_mirrored`, and `move_stand` `move_walk` `move_run` `move_sprint` `move_carry` `move_jump` `move_leap` `move_fall` `move_land` `move_over` `move_swim` `move_float` `move_rise_back` `move_rise_face` |
| moved by somebody else | `held` in `Crowd`, `walk_alone` `limb_to` |

## To draw them

```orion
all = skeletons(g.crowd, g.bodies, g.who)
loop k in 0 until bone_count:
    scene = append(scene, copies(forms[k], data(bones(g.crowd, g.who, all, k)), wood))
```

`bones` lie as `Copy` does in [`render`](../../render/docs/render.md): one mesh for each of the 18 bones,
one metre wide, high and deep, and everybody's in one list. `bone_at` says which is which.

## Ready moves

How people walk, run, jump, leap, land and get up are recordings of real people from Carnegie Mellon University, which asks
to be named: see [`mimic`](mimic.md). How they fall, climb and swim was drawn by hand: Universal Animation Library 1
and 2 by [Quaternius](https://quaternius.com), who gave them to everybody (CC0). They are 54 KB in
`person.moves`, which [`tools/moves`](../../../tools/moves) makes. `pose_of` uses them for everybody
on two legs, so nothing needs to be asked for. To hold a figure in one of them yourself:

```orion
p = on_its_feet(placed(move_at(move_land, 0.4), f), f, feet)
```

`placed` makes it as large as the figure, turned and leaning as it is, and `on_its_feet` bends the
legs to where the feet stand. `move_swim` and `move_float` stand at the surface
of the water instead: 0 is where it is, and they need no `on_its_feet`. Animals are held by rules alone.

## Recorded movement

[`puppet`](puppet.md) makes a `Pose` of a movement recorded for a model from Blender, and
holds such a model as a figure here is held. What moves is made in three parts, and each only
knows the one before:

1. where the body goes and which foot stands where: `Figure` and `Feet`
2. how the skeleton is held for that: a `Pose`
3. what is drawn: `bones`

A recording is a list of `Pose`. It says how every bone is turned and not how long it is,
so it fits other builds. Before `bones`, change `all.poses[i]` and set `all.joints[i]` to
`joints_of(build, pose)`, or `mix_pose` it first with what the rules say. [`mimic`](mimic.md)
does it with many recordings: it finds the moment that fits best where a `Figure` is going,
many times a second, and holds the feet still that stand.

## How long it takes

A thousand people on four cores of a cloud machine: 3 ms for a step, 7 ms for all their
skeletons and bones, and what `physics` takes for a thousand bodies that move, about 10 ms.
Skeletons are only for those who are drawn. One who has fallen is eleven bodies.

## What it does not do

- Find the way, or keep out of each other's way: they only push.
- Swim. Jumping, climbing and carrying are in [`hero`](../../character/docs/hero.md), for who is steered.
- Stand on what moves. Over an edge higher than its knees it falls.
