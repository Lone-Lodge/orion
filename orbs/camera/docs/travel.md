# travel

Things in a scene that go by themselves: a cart on a road, a boat on a lake, a lamp that swings past, a lift.
The way is drawn by hand in the picture, and is a line in the scene's file.

```
thing cart:
    at = (0, 0.4, 5)
    form = block((0.9, 0.5, 1.4))
    goes = (over: 6, how: back_and_forth, ahead: true, stops: [(when: 0, at: (0, 0, 0)), (when: 6, at: (9, 0, 0))])
```

A game on [`engine`](../../engine/docs/engine.md) lets them go with one line in its step, and what stands on them goes along:

```orion
things_go(edit g.things, t.step)
```

| in `goes` | |
|---|---|
| `over` | how many seconds from one end to the other, or once round |
| `how` | `back_and_forth`, which is the usual, `round_and_round` or `just_once` |
| `ahead` | true for one that turns to where it is going. Ahead is along -z |
| `stops` | `when` it is there, in seconds, and where `at` is from the place the thing has. `turned` is for one that does not look ahead |

It goes softly through its stops. Two of them in the same place are a wait. As the stops are counted from the thing's own
`at`, all of the way goes along when the thing is moved.

## Timeline

The tool on the editor's desk. Choose a thing, press **Draw its way** there or in the ring round it, and draw in the picture. It keeps its height over what it goes
over, and a line that ends where it began goes round. While the pen is in the hand the stops can be pulled about in the picture.

In the tool the stops are stars on a line of time. Pull one to another time, and the thing goes faster on one side of it and slower
on the other; **Wait a second here** lets it stand. Pull the line itself and everything that goes is seen where it is then, also while the
game stands still. Whatever else goes in the scene has a line of its own below, to press.

| | |
|---|---|
| in a scene | `Travel` `TravelStop` `TravelHow` |
| where it is | `travel_at` `Travelled` |
| to make one | `travel_drawn` from places, `travel_timed` with another speed |
| the tool | `travel_tool` `TravelGround` `Traveller`, `travel_seen` for the way in the picture |
| the time | `travel_clock` `TravelClock` `travel_told` |

In the plane a game with [`flat`](../../flat/docs/flat.md) has all of this by itself. The way goes through the middle of the picture, the last number of each `at` is 0,
and nothing is turned until one asks for `ahead`, which turns its right side to where it goes.

## Watch out for

- **Walls, houses and roads stay where they are.** They are built where they stand, see [`mason`](../../editor/docs/mason.md).
- **It is no solid thing by itself.** One who is to stand on a lift needs a body in `physics` that is moved to `place_in` in every step.
- A game that moves the same thing with `move_thing` takes turns with its way. Let one of them do it.
