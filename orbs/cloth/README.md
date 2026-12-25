# cloth

Flags, sails, cloaks and curtains that hang, blow, drape over what is in the way, and tear.
On top of [`world`](../world), and drawn with [`render`](../render/README.md).

```orion
type Game: who: World, flags: Column<Cloth>, steps: number, look: Look

define hoist(edit g: Game, top: Vec3):
    red = vec3(0.7, 0.1, 0.1)
    edit flag = cloth(top, add(top, vec3(2, 0, 0)), add(top, vec3(0, -1.2, 0)), add(top, vec3(2, -1.2, 0)), 0.15, linen, dye(red, vec3(1, 1, 1), cross_on))
    loop i in 0 until length(flag.points):
        if flag.on[i].x is 0: hold(edit flag, i, flag.points[i].at)
    id = create(edit g.who)
    put(edit g.flags, g.who, id, flag)

define step(edit g: Game):
    time = g.steps / 60
    move_cloths(edit g.flags, g.who, (p: Vec3) -> Vec3: breeze(p, time, vec3(5, 0, 1)), (_p: Vec3) -> f32: 0, [], 1 / 60)
    g.steps += 1
```

`drawn_cloths(g.flags, g.who, g.look)` is what `draw_scene` wants, with `cloth_look()` made once.

- **A cloth is points and links.** `cloth` makes one from its four corners, with a point about
  every `step` metres, and `cloth_of` one from any mesh. `points`, `speed`, `on` and the rest
  are there to read and change.
- **Hold it where you like.** `hold` keeps a point at a place, and `let_loose` lets go. `fasten`
  says where on something a point sits, and `carry` where that something is now: a mast that
  sways, a ship, a chest.
- **The wind is a function**, asked for a place. `breeze` has gusts and whirls that go along
  with it, which is what makes a flag wave. `pull` in a cloth is how hard the wind takes in it,
  in newton: that is what drives the boat in `examples/windy`.
- **It goes round what is hard**: balls, bars and boxes with round corners, `hard_ball`,
  `hard_bar` and `hard_box`. Those for all are handed to `move_cloths`, and those for one are in its
  `near`. `went` gives them speed, so that they take the cloth along.
- **It tears** where it is stretched by more than the `tears` of its fabric, and `slash` cuts it
  along a blade. What comes loose falls and blows away. `touched` finds what a finger points at.
- **The answer is the same every time**, on one core, on all of them and in a page, as long as
  `dt` is the same. A `Column<Cloth>` is a value: `kept = g` keeps the moment.

| | |
|---|---|
| to make one | `cloth` `cloak` `cloth_of` |
| fabrics | `linen` `wool` `canvas` `silk`, or a `Fabric` of your own |
| to hold it | `hold` `fasten` `carry` `let_loose` `point_near` `slip` |
| a step of time | `move_cloths` `breeze` |
| what it lies against | `hard_ball` `hard_bar` `hard_box` `went`, and for other things made of points `hard_near` `push_out` |
| to break it | `slash` `touched`, and `tears` in its fabric |
| to draw it | `cloth_look` `drawn_cloths` `dye`, with `plain` `stripes` `bands` `checks` `cross_on` `disc` |
| as one mesh | `sew` |

## A cloak

`cloak` is a cloth that is fastened round two shoulders. For somebody from [`motion`](../motion):

```orion
all = skeletons(crowd, bodies, who)
edit c = cloaks.items[slot]
carry(edit c, all.joints[wearer].shoulders, all.poses[wearer].chest)
c.near = went(body_of_wearer, c.near, dt)
cloaks.items[slot] = c
```

`body_of_wearer` is a `hard_box` for each bone: a `Bone` has the place, the turn and the size it
asks for. Let `round` be nearly half of how thick the bone is. `dress` in
`examples/windy/windy.or` is all of it.

## How long it takes

On a cloud machine a flag of 135 points takes 0.12 ms for a step on one core, 0.15 ms in a page, and
twenty of them 1.4 ms on four cores. `turns` is how many small steps a step is split in, 6 to begin
with. 3 takes half as long, stretches a little more, and is enough for what is far away. `step`
says most: twice as far between the points is a quarter as many.

## What it does not do

- Notice itself: two layers of the same cloth, or two cloths, go through each other.
- Push back: a ball goes through a sheet and takes it along, but is not slowed by it.
- See the lee of a wall. The wind is what the function says it is.
- Meet the triangles or the hulls of `physics`: give it bars and boxes, and the ground as a height.
- Tear between the points: the edge of a tear follows them.
