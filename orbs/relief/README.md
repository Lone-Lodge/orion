# relief

A land shaped by hand from above. It begins as an empty sea, and what the hand draws is what the
land is *like*: how high it lies, how much mountain there is, how warm and how wet. `terrain` makes
the rest out of that: coasts that wind, crests and gullies, snow, trees and rivers.

```orion
edit r = new_relief(4096)
swiped(edit r, swipe(ReliefAct.land, [vec3(-600, 0, 0), vec3(500, 0, 200)], 700, 14))
swiped(edit r, swipe(ReliefAct.peak, [vec3(-300, 0, 0), vec3(200, 0, 100)], 300, 180))
land = with_relief(new_terrain(7), r)
```

- **The swipes are all there is to save.** `all_swiped` makes the same land of them on every machine
  and in a page.
- **`swipe_on` goes on with the last one** while the hand still draws, and ends up exactly as if it
  had been drawn whole.
- **Taking back is keeping what was.** A `Relief` is a value, and two that follow each other share
  every square that is the same. `changed_between` says where they are not, for `changed_in` in `vista`.
- **Mountains pile up** swipe by swipe, but not by going twice over the same place in one.
- **`dreamt(seed, wide)`** is a whole continent as swipes that somebody could have drawn.

| what a swipe does | `much` |
|---|---|
| `land` lifts land out of the sea | metres over it |
| `sea` lets the sea in | metres deep |
| `peak` piles up mountains | metres more |
| `even` wears down what is steep | 0 to 1 |
| `warm` `wet` the climate, which gives the biome | 0 to 1 |
| `desert` `frost` both at once | 0 to 1 |
| `fire` a volcano where the swipe ends | metres high |

| | |
|---|---|
| the land | `new_relief` `swipe` `swiped` `swipe_on` `all_swiped` |
| by itself | `dreamt` |
| to ask | `spot_at` `has_place` `touched_by` `stamp_between` `changed_between` |

`examples/continent` is one to draw. For a single cliff with overhangs, see [`clay`](../clay).

## What it does not do

- One height in each place: no caves and no overhangs.
- What is narrower than some steps (8 metres each, if nothing else is said) is not kept.
