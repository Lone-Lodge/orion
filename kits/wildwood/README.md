# wildwood

A film that goes round, 80 seconds long: a ride through an old wood, deer that wolves come upon, the look-out over the valley, a battle
against the horde in a glade, and a town at dusk. The same way each time, so that one version of the engine can be held against another.

```orion
use wildwood

edit coming = new_wildwood()
edit made: list of Wildwood = []
choose wildwood_there(edit coming):                    # once a picture: it is made on other cores
    some(it) then made = [it]
    none then _ = 0
wildwood_on(edit made[0], 1 / 60)                      # a step
seen = wildwood_seen(edit made[0], edit r, view)       # what there is, with its eye and light
draw_scene(edit r, seen.view, seen.copies)
```

- `wildwood_to(edit w, 41)` goes to a second of the film. `film_shots` says what is seen when.
- `wildwood_ride(edit w, -520)` puts one in the saddle, and `wildwood_rides(edit w, WoodReins{go: .., turned: ..}, dt)` rides as one wants. The horse goes
  round trees and people by itself, over trunks and fences when it is in haste, and keeps to the path at a gallop. Who fights in its way is shoved aside,
  or ridden down at a gallop: `w.rode_down` says who. `wildwood_frightens(edit w, 0.3)` takes from its nerve, and without any left it rears.
- `WoodReins{leaps: ..}` counts how often one has asked for a leap. `wildwood_gets_off` asks one to get off, in a trot as well as standing,
  and `wildwood_gets_on(edit w, stands, turned, runs: true)` is up in one leap from either side.
- `wildwood_calls(edit w)` whistles for the horse, and `wildwood_is_called(w)` is true until it is there.
- `wildwood_stand(edit w, -196, 5)` puts one on one's feet instead, and `wildwood_walks(edit w, WoodWalker{at: .., eye: ..}, dt)` lets the world go on round who walks there.
  `wood_ground` and `wildwood_firm` are the land and what stands firm on it, for [`adventure`](../../orbs/character/docs/adventure.md).
- `w.hour` is what o'clock it is when one rides or walks: `wood_hour_after` counts it on, and `wood_night_at` says how much of a night it is.
- `wood_underfoot(at)` is what one treads on there, and `w.treads` where the hooves came down since somebody emptied it.
- `wood_place("bell ringer")` is a place that stays where it is when the rest is made over, for what a game puts there.
- `new_wildwood(coarse: true)` has smaller pictures and fewer plants. `people` and `foes` are how many there are.
- It is made of [`oldwood`](../oldwood/README.md), [`peaks`](../peaks/README.md), [`vale`](../vale/README.md), [`fair`](../fair/README.md), [`bulwark`](../bulwark/README.md), [`kings`](../kings/README.md), [`villagers`](../villagers/README.md),
  [`saddled`](../saddled/README.md), [`wildlife`](../wildlife/README.md) and [`horde`](../horde/README.md).
