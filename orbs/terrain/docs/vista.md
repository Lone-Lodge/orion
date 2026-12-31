# vista

A country as far as one sees: the ground, the water and what grows of a
[`terrain`](terrain.md), made in the squares of [`roam`](roam.md) while somebody walks, and
drawn with [`render`](../../render/docs/render.md).

```orion
edit v = new_vista(12000)
# For each picture:
new = home_near(home, me)
if new is not home: move_picture(edit render, moved(home, new))
see(edit v, new, eye, speed, 3, (_s: Square) -> Terrain: land)
draw_scene(edit render, view, scenery(v) + houses + waters(v))
```

- **What the card holds is settled from the beginning.** The ground has `room` places of
  26 KB, and a new square is written into the place of an old one. Herbs and trees are kept
  the same way, in handfuls.
- **All that grows lies in four lists**: trees close by, trees far away, herbs and tufts.
  Trees as they are close by are laid out only for the squares within 160 metres.
- **Nothing pops up.** Each corner knows how high it will be when the ground gets coarser,
  and goes there little by little. Trees far away sink into the ground, which already has
  their colour.
- **Roads lie in the ground.** Where `ground_at(..).paved` in `terrain` says that there is a road or a square, the ground has
  cobbles: `cobble_at` gives each its own shape and colour, the edge is ragged, and what grows there comes in between the
  outermost. It costs no pieces, and only the pixels that show a road.
- **Waves roll in to the shore**, rise as it gets shallow, break, wash up and draw back, with foam, and the sand is dark and shiny after them. All of it is reckoned from place and time (`wash_at` in
  [`sea`](../../water/docs/sea.md)), so a program knows it too. `let_blow(edit v.sea, wind, rolls)` makes them higher (`beach_tall`), and lakes and rivers high up only lap.
  Where they come in close to the eye the net of the water is half a metre wide (`shore_faces`), so that `waters` may give one more list.
  Who is in the water leaves rings and a wake: tell `Vista.rings` with `stirs` and `wades` of [`sea`](../../water/docs/sea.md), and give `waters` the time.
  `washed_to` says how high the water stands now, with the wave that is there.
  `is_washed` says whether a wave stands over a place now: with `wash_where` in [`tracks`](../../foliage/docs/tracks.md) the waves take the prints in the sand, as in Bramblewick.
  Against what is steep or stands in the water (rocks, cliffs, piers) no wave rolls up: the surface rises and sinks there, and foam comes and goes.
- **With the eye under the surface** `waters` brings the colour of the water, light that plays on the bottom and the sky in a window overhead. Give clouds before it in the list.
- **Too steep for grass is rock**, split along flat sides.
- **Twelve kilometres in 900 metres.** `render` sees 900 metres. What is farther away than
  600 is drawn closer and smaller, so that it looks the same and the hills stand in the
  right order. `seen_far` does it with anything of your own: a village, a beacon.
- **The land may be many.** `land` is asked for each square, so each part of the world can
  have its own roads and houses. When they change, say so with `changed_in`; what was there
  is shown until the new is made, and then the ground glides there, all of it at once, so that
  a hill follows the hand that pulls it. With 200 `ms` or more in `see` it is there at once.

For a map that is seen from high above, `new_vista(far, room, fine, groves)`: `fine` is how detailed
the ground is, 2 as usual, and `groves` how far away a forest has trees that stand up out of it.

`Stock` holds copies on the card that come and go a few at a time, without the rest being
sent again.

| | |
|---|---|
| the country | `new_vista` `see` `scenery` `waters` `changed_in` `is_settled` `is_ground_new` |
| to stand on | `height_in` `water_in` |
| waves | `v.sea`, a `Sea` of [`sea`](../../water/docs/sea.md) that the game rolls: put it in before `scenery` in each picture. Still water until then |
| roads in the ground | `cobble_at` |
| things of a game | `new_stock` `put_things` `take_things` `seen_far` `far_look` |
| a look of its own | `LandStyle`, the last thing `new_vista` takes: pixels for ground, water and leaves, and the trees. `plain_style` is what it changes, `shedding` makes its trees drop their leaves as `Vista.bare` goes to 1 (`sheds` tells the pixels which are leaves), `leaving_out` leaves some of the trees to somebody else, as [`woodland`](../../foliage/docs/woodland.md), and `country_skin` `is_country_water` `country_water` `country_lake` are what those pixels begin with |

## Numbers

On four cores in the cloud: a square of ground 1.3 ms, made in 3
pieces, a square of woods 2.5 ms, made in 16. A trip of 70
kilometres at up to nine kilometres a second takes 3 ms for each picture. After
250 kilometres the program holds as much memory as after the first ten.

## What it does not do

- Light that bounces, mirrors and shadows end where `render` ends them, some 100 metres away.
- No caves under the ground, and no ground that hangs over: a place has one height.
