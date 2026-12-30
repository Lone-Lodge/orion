# darkwood

A film that goes round, 80 seconds long: a ride through an old wood, deer that wolves come upon, the look-out over the valley, a battle
against the horde in a glade, and a town at dusk. The same way each time, so that one version of the engine can be held against another.

```orion
use darkwood

edit coming = new_darkwood()
edit made: list of Darkwood = []
choose darkwood_there(edit coming):                    # once a picture: it is made on other cores
    some(it) then made = [it]
    none then _ = 0
darkwood_on(edit made[0], 1 / 60)                      # a step
seen = darkwood_seen(edit made[0], edit r, view)       # what there is, with its eye and light
draw_scene(edit r, seen.view, seen.copies)
```

- `darkwood_to(edit w, 41)` goes to a second of the film. `film_shots` says what is seen when.
- `new_darkwood(coarse: true)` has smaller pictures and fewer plants. `people` and `foes` are how many there are.
- It is made of [`oldwood`](../oldwood/README.md), [`vale`](../vale/README.md), [`fair`](../fair/README.md), [`villagers`](../villagers/README.md),
  [`saddled`](../saddled/README.md), [`wildlife`](../wildlife/README.md) and [`horde`](../horde/README.md).
