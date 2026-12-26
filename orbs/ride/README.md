# ride

A horse, and somebody on it. The horse goes where it is asked over uneven ground, jumps what
it dares, goes round a post and stops short at what is too high. The rider gets on, sways with
every start, stop and turn, and is thrown when that is too much or the horse falls. Both are
figures of [`motion`](../motion) among bodies of [`physics`](../physics).

```orion
type Game: who: World, bodies: Column<Body>, space: Space, crowd: Crowd, steeds: Column<Steed>, riders: Column<Rider>

put(edit g.crowd.figures, g.who, red, figure(horse(1.6), vec3(0, 0, 0), vec3(0, 0, 1)))
put(edit g.steeds, g.who, red, new_steed())
_ = mount(edit g.riders, edit g.steeds, g.crowd, g.who, red, anna)

reins_to(edit g.steeds, g.who, red, Reins{way: vec3(0, 0, 1), fast: 6, jump: false})
move_steeds(edit g.steeds, edit g.riders, edit g.crowd, edit g.bodies, edit g.space, edit g.who, ground, 1 / 60)
lead(edit g.crowd, edit g.bodies, g.who, ground, 1 / 60)
simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
catch_up(edit g.crowd, edit g.bodies, edit g.space, edit g.who, 1 / 60)
```

- **It is told by its reins.** `way` is a direction in the world and `fast` metres a second: 1.6
  is a walk, 3.8 a trot, 6 a canter and 10 a gallop. Who holds them does not matter, so a horse
  without a rider goes the same way.
- **It has a will of its own.** Rays tell what is before it and how high that is. Up to `dares`
  it hurries on and jumps by itself, just high enough. A post a little to one side it goes
  round. For anything else it stops short. `sees` is how high what it has before it is.
- **Nobody is glued to it.** The rider is a weight on a spring, `lean`, that the horse's own
  starts, stops, turns and leaps push at. Beyond what one can hold it is a falling figure in
  `physics` with the speed it had, that gets up again and can `mount` once more.
- **`mount`** answers whether it began: the horse has to be close and stand still. The rider walks up
  to its left side, takes hold of the mane, steps up and swings the right leg over. **`get_off`** asks the horse to stop first, so call it until
  it answers true.
- **A `hero` rides** when its `rides` is `is_riding(..)`; `ride` knows nothing of `hero`.
- **Draw it** from `steed_bones`: 19 places with their turns, for a model of one's own.
  `examples/saddle/horse.py` makes one, and says where each bone is at rest.

## On a horse of another kind

`rides_on` holds a rider on any back, and knows nothing of what moves it:

```orion
r = gets_on(crowd.held.items[me.slot])                           # who stands at `beside_horse(s)`

# every step, when the horse has taken its own
s = saddle_on(back.at, back.turned, speed, strides, ground)      # where its back is now
p = rides_on(edit r, build, s, dt)                               # up, and then in the saddle
carry_rider(edit crowd, edit bodies, who, me, p, s)

r = gets_off(r, build, s)                                        # when it stands still
if is_down(r): set_down(edit crowd, edit bodies, who, me)
```

The rider sits deep in a walk, rises in a trot, rocks in a canter and stands in the stirrups in a gallop, by the
strides and the speed that `saddle_on` is told. Up takes 2.6 seconds, and down as long.

| | |
|---|---|
| make one | `new_steed` |
| what it is asked for | `no_reins` `reins_to` |
| a step of time, before `lead` | `move_steeds` |
| on and off | `mount` `get_off` `throw_off` |
| on another horse | `saddle_on` `beside_horse` `gets_on` `rides_on` `carry_rider` `gets_off` `is_down` `set_down` |
| how it is | `is_riding` `rider_on` `steed_bones` |

`examples/saddle` is a yard in the snow to try it in.

## What it does not do

- Rear, buck, back or go sideways, swim, or draw a cart.
- Two on one horse, or fighting from it.
- Find its way: ask [`path`](../path), and give the answer as `way`.
