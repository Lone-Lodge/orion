# tracks

What somebody leaves behind who walks there: grass that lies down, prints of feet in snow and sand, and
bushes that swing back. The same for one hero and for a crowd.

```orion
edit t = new_tracks()
# For each picture:
tracks_on(edit t, s.step)
goes_by(edit t, 0, hero.at, 0.3)                          # through what grows, by a number of its own
steps_on(edit t, foot, hero.ahead, 0.28)                  # when a foot comes down
follow_tracks(edit seen, edit t)                          # `scenery`: its ground, lawn and flowers read them
```

With the figure of [`adventure`](../../character/docs/adventure.md), `leaves_tracks` says the two in the middle.

- **Grass lies down the way one went** and rises again in two minutes. A print is there for seven. `tracks_on(edit t, dt, 10)`
  is ten times as fast, for falling snow.
- **Snow, sand and bare earth take prints**, with a low rim, and grass and bare stone take none. Snow on a stone does,
  and a print is only on the floor one went on, and not on what is under or over it.
- **A wave takes them**: `wash_tracks` smooths a place, and `wash_where` all prints where water stands now.
- **Bushes give way**: `nudges_in(t)` goes to `standing` in [`flora`](flora.md) or `woods_in` in [`woodland`](woodland.md).

| | |
|---|---|
| each picture | `Tracks` `new_tracks` `tracks_on` |
| what presses | `goes_by` `steps_on` |
| what takes them away | `wash_tracks` `wash_where` |
| for the program | `lain_at` `sunk_at` |
| in a look of your own | `tracks_given` `untrodden` `idle_tracks` `forget_tracks` `trodden_grass` `trodden_ground` `TrackCell` `TracksNow` |
| what gives way | `Nudge` `nudges_in` `nudged` `no_nudge` |

## How it works

A cell of the ground remembers when it was pressed, and the card works out from the clock what is left of that. So a trail costs
nothing while it heals, only the cells under a foot are sent, and before anybody has trodden the looks leave all of it out (`idle_tracks`).

## What it does not do

- The nets are 32 metres wide and begin again after that. An old trail goes when somebody treads the same cell of another place.
- No more than 16 push bushes aside at once, the latest ones.
- The ground is not made lower: a print is light and shade.
