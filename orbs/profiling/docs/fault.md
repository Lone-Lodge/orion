# fault

When a game stops by a mistake where somebody plays it, whoever makes it gets to know why, and the last
ten to twenty seconds, to play again until it stops in the same place.

```orion
define step(before: Island, s: Screen) -> Island:
    remember_step(before, s)                        # first in the step
    ...

define main():
    if play_asked_fault(new_island(), step): return
    watch_faults("Island", "1.2")
    show("Island", 1280, 800, begin, frame)
```

When the game is started again:

```orion
choose fault_left("Island"):
    some(it) then ask_to_send(fault_words(it))      # then send_fault(it, "https://my.own.address/fault")
    none then play()
```

The one who makes it plays it again, also what comes from a page or another kind of computer:

```sh
ORION_FAULT=fault-1.save orbit run island.or
```

**A game made with `engine` needs none of this.** `start_game`, and so every game without a `main`, keeps watch by itself: when it stops, the report is in
the player's folder of saved games, as `Island-faults/last.save`, and the next start says so once, beside the menu's button and in the menu, with where the
file is. It says why, the way there and what was pressed, and has the last seconds in it: *Copy the fault* in the menu copies them, and they are seen again
as [`moment`](../../engine/docs/moment.md) says.

`orbit way fault-1.save` says where in the code it was, function by function, when it was asked for beside the `dist` that
the game was packaged in: the report has only addresses, and `orbit package` keeps what they mean in `dist/kept`.

- **It is for a step that is a function**: the game before and what happened gives the game after. That is
  how `play`, `players` and `tester` have it too. What a step fetches from elsewhere is not in the report.
- **Nothing is sent by itself.** It is kept on the player's computer until the game asks them.
- **What it costs**: the whole game is written down in memory each ten seconds, and each step is some
  tens of bytes. On the disk nothing is written until it stops.
- **`remember("came to the cave")`** leaves a word among the last forty, for whoever reads.
- It sees `require`, a list read outside its ends, numbers too large, a call that never ends, memory that
  was not there, and in a page a graphics card that goes away.

| | |
|---|---|
| keep watch | `watch_faults` `remember_step` `remember` |
| what is left | `fault_left` `fault_untold` `fault_place` `fault_words` `read_fault` `forget_fault` |
| to the maker | `send_fault` |
| play it again | `play_fault` `play_asked_fault` |

## Watch out for

- **The report has the whole game in it**, and with it the names a player has written or of viewers.
  What is typed is kept as `x`, but what the game saved of it is there. Say so when you ask.
- A game that has another shape since cannot be played again: keep the source of what you gave away.
- A program that is ended from outside, or a computer that loses its power, leaves nothing.
- Going back in time with `live_link` breaks the row of steps until the next whole game is written down.

## What there was already

`orbit debug` shows the way to a mistake on the maker's own computer, [`inspect`](../../editor/docs/inspect.md) what stands in
a running game, [`live_link`](../../live_link/docs/live_link.md) changes it and goes back in time, `orbit run --times` and the meter
tell what is slow. A game made with `orbit package` for Windows writes a log and shows a box.
