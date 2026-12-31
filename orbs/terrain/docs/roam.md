# roam

A world far larger than memory. What is near somebody is made while they walk, a little for
each picture, and what they leave gives its place to what comes. There is nothing to load
and nothing to wait for.

```orion
edit trees: Roam<Wood> = new_roam(128, 1, 900, 300)
# For each picture:
roam_to(edit trees, home, eye, speed)
new = make_more(edit trees, 2, (s: Square) -> Wood: wood_in(land, s))
loop slot in trees.shown: draw_wood(trees.things[slot])
```

- **Never a hole.** The world is squares in squares. A large one is shown until all four
  that it is to be divided into are there, and the largest are made first.
- **Never a hitch.** `make_more` takes the milliseconds it is given, on every core, and goes
  on in the next picture with what is most urgent there and then. `speed` says where somebody
  is going, so what lies there is made before they come.
- **Not on a phone either.** `make_in_pieces` makes a large thing piece by piece, over several
  pictures when the machine is slow.
- **Best on other cores.** `make_aside` sends the most urgent squares away (orbs/tasks) and
  takes in those that are done, also in a web page. Use it where `helpers() > 0`, and with
  `waits` for a picture that may take its time.
- **Never more than there is room for.** `room` things are kept. The one that nobody has
  asked for the longest gives its place; whoever comes back gets the same again, since a
  thing may only depend on its square.
- **As exact far away as at home.** An `f32` has centimetres left a hundred kilometres out.
  So all places are counted from a `Home`, in whole metres, that moves along with
  `home_near`; `home_moved` says how much to add to what was counted from the old one.

`things` can hold anything: ground, woods, the people of a village, a cave.

| | |
|---|---|
| squares | `square_at` `low_of` `width_of` `name_of` `far_off` |
| the world | `new_roam` `roam_to` `make_more` `make_in_pieces` `nothing_begun` `make_aside` `nothing_sent` `waiting` `made_at` `look_again` `is_new_in` |
| far from the middle | `home_near` `home_moved` |

## What to look out for

- `room` has to hold all that is seen at once and what replaces it. When it is too small the
  world is shown coarser until it fits; `fits` says how fine it got, and `fine` is what was
  asked for.
- What somebody has changed is not in the square: keep it yourself, let `make` look at it,
  and say where with `look_again`.
