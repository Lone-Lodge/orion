# throng

Thousands of people at once, who walk where they are going, keep apart, flee and scare each
other. On top of [`motion`](../motion) and, to be seen, [`render`](../render).

```orion
type Game: people: Throng, close: Close

edit t = new_throng(floor_of(vec3(-50, 0, -50), vec3(50, 0, 50), 0.8, ground))
square = add_place(edit t, Place{..place(vec3(0, 0, 0), 12), act: cheers})
street = add_place(edit t, place(vec3(45, 0, 0), 4))
loop i in 0 until 5000: _ = enter(edit t, vec3(i % 90 - 45, 0, i // 90 - 25), i % 2)

stroll(edit t, 1 / 60)
```

`ground` answers how high the ground is at a place, and `no_floor` where nobody can stand.
`stroll` is a step of time.

- **Say where, not how.** Everybody is on the way to a `Place`, stays there for a while, does
  what one does there (`stands`, `talks`, `cheers`, `looks_up`) and goes on to another.
  `send` tells one of them where to go, and `draws: 0` is a place nobody goes to unasked.
- **One map for each place, and not a way for each person.** It says from every square which
  way it is there, round all that is in the way. A thousand more people cost no more ways.
- **What is built or falls** is told with `floor_again`. The maps are made anew a little in
  each step, so nothing stops for it.
- **They keep apart**: they turn aside for who they are about to meet, step out of each
  other's way, and nobody stands in somebody else.
- **`scare(edit t, at, 10)`** and all within ten metres run to the best `shelter` away from it.
  Who sees somebody run is scared too, a little less, so it goes through a crowd as a wave.
- **The answer is the same every time**, on one core, on all of them and on the web, as long as
  `dt` is the same. A `Throng` is a value: `kept = t` keeps the moment.

| | |
|---|---|
| where | `floor_of` `floor_again` `place` `add_place` `change_place` `way_at` |
| who | `person_kinds` `new_throng` `enter` `keep_first` `send` `scare` |
| a step of time | `stroll` |
| out and back | `as_figure` `take_back` |
| to draw | `new_wardrobe` `new_close` `come_close` `dressed_up` `dressed_figures` |

## To draw them

```orion
w = new_wardrobe()

come_close(edit g.close, g.people, eye.from, ground, 1 / 60)
loop c in dressed_up(w, g.people, g.close, eye.from): scene = append(scene, c)
```

`come_close` goes after each `stroll`. Those within eleven metres of the eye are whole figures
of `motion`, whose feet stand still on the ground. The others are drawn by the card alone,
from strides recorded when the wardrobe was made, by letting the same figures walk. From
seven metres to eleven each is held partly as the one and partly as the other, in the same
moment of the same stride, so there is nothing to see where one takes over. Farther away they
have fewer corners too (`whole_until` and `plain_from`, in metres).

The eye changes nothing in the throng. What somebody wears comes from its `seed`.

## Those who matter

`as_figure` takes somebody out of the throng as a `Figure`, just as it stands: to be hit by
something in `physics`, or to get a mind of its own. `dressed_figures` draws those with the
same clothes on, also when they lie on the ground, and `take_back` puts them back where they
are then. `examples/market` does it with those a firecracker throws.

## How long it takes

A step for 5,000 people is about a millisecond on four cores of a cloud machine, and a page,
that has one, takes 2.3 ms for 3,000. Half of them look around in each step. Where it is very
crowded it takes longer: everybody has more people to mind.

## What it does not do

- More than one floor over each other: there is one height for each square. `path` has that.
- Animals, and other clothes than those in the wardrobe.
- Hold hands, stand in line, or sit down.
