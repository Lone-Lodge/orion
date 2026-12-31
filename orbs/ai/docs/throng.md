# throng

Thousands of people at once, who walk where they are going, keep apart, flee and scare each
other. On top of [`motion`](../../motion/docs/motion.md) and, to be seen, [`render`](../../render/docs/render.md).

```orion
type Game: people: Throng, close: Close

edit t = new_throng(floor_of(vec3(-50, 0, -50), vec3(50, 0, 50), 0.8, ground))
square = add_place(edit t, CrowdPlace{..place(vec3(0, 0, 0), 12), act: cheers})
street = add_place(edit t, crowd_place(vec3(45, 0, 0), 4))
loop i in 0 until 5000: _ = enter(edit t, vec3(i % 90 - 45, 0, i // 90 - 25), i % 2)

stroll(edit t, 1 / 60)
```

`ground` answers how high the ground is at a place, and `no_floor` where nobody can stand.
`stroll` is a step of time.

- **Say where, not how.** Everybody is on the way to a `CrowdPlace`, stays there for a while, does
  what one does there (`stands`, `talks`, `cheers`, `looks_up`) and goes on to another.
  `send_walker` tells one of them where to go, and `draws: 0` is a place nobody goes to unasked.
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
| where | `floor_of` `floor_again` `crowd_place` `add_place` `change_place` `way_at` |
| who | `person_kinds` `new_throng` `enter` `keep_first` `send_walker` `scare` |
| a step of time | `stroll` |
| something to do | `works_of` `more_spots` `comes_to_work` `at_work` `busy_with` `keep_working` `nearest_one` `may_do` `called_to` `rains` `under_roofs` |
| where one can walk | `floor_among` |
| out and back | `as_figure` `take_back` |
| to draw | `new_wardrobe` `new_close` `come_close` `dressed_up` `dressed_figures` |

## Something to do

```orion
edit t = new_throng(floor_among(houses, vec3(-26, 0, -30), vec3(26, 0, 26), 0.4))
edit w = works_of(edit t, [CrowdSpot{at: vec3(3, 0, 2), ahead: vec3(0, 0, 1), does: "sit", high: 0.47, stay: 50}, ..])
who = comes_to_work(edit t, edit w, ["sit", "buy", "watch"])

stroll(edit t, dt)
at_work(edit t, edit w, dt)
busy_with(w, who)                  # "sit", or "" on the way
```

- **The place says what can be done there.** Each looks for a `CrowdSpot` that is free and that it can use, goes there round
  what is in the way, turns the right way, stays a while and finds another. Nobody shares one.
- **Who has come costs next to nothing**: the others see it, but it only looks up now and then. So there can be thousands.
- **Outside the floor** they go straight between spots that are near each other, for fields without walls.
- **`w.guests`** is who the game moves itself. Those near look at it, and step out of its way and back, farther from one with a drawn sword (`armed`).
- **Indoors.** At a spot with `inside` they go in and are gone, until they may do something else (`may_do`). `rains(edit w, true)` sends
  those under the open sky to spots with a `roof`; `under_roofs` finds out which have one.
- **`called_to`** sends one to a certain spot. What they do with each other there is [`company`](../../company).
- **`floor_among`** finds where one can walk in any mesh: where nothing is between knee and head.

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
are then.

## How long it takes

A step for 5,000 people is about a millisecond on four cores of a cloud machine, and a page,
that has one, takes 2.3 ms for 3,000. Half of them look around in each step. Where it is very
crowded it takes longer: everybody has more people to mind.

## What it does not do

- More than one floor over each other: there is one height for each square. `path` has that.
- Animals, and other clothes than those in the wardrobe.
- Hold hands or stand in line.
