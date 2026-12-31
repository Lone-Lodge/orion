# samples

What something can be made of, as small round samples in an arc round the thing itself. One presses on a house, and its
walls, its roof and its wood stand round it. The house wears the one under the hand at once, and keeps it when it is pressed.
There is no colour wheel: whoever makes the kit chooses what goes together, and nothing one can press is ugly.

```orion
use building
use math
use editor
use window

define main():
    s = Screen{width: 1280, height: 720, scale: 1, time: 0, step: 1 / 60, events: [], down: [], mouse_x: 0, mouse_y: 0}
    l = looker(vec3(0, 4, 30), vec3(0, 0, 0), 0.8, 1280, 720)
    edit f = new_fan()
    open_fan(edit f, vec3(0, 2, 0), 4, [sample("roof", "slate", vec3(0.3, 0.36, 0.44), as_tiles, on: true), sample("roof", "straw", vec3(0.76, 0.62, 0.34), as_straw)])
    _ = fan_turn(edit f, s, l)
    print_line("{length(f.places)} samples, the first at {f.places[0].at}")
```

In a game that builds with [`town`](../../../kits/town), in each step:

```orion
edit left = fan_turn(edit fan, screen, looker)
choose fan_near(fan):
    some(it) then shown = styled(line, it.part, it.look)      # worn as long as the hand is there
    none then shown = line
choose fan_picked(fan):
    some(it) then hand_does(edit hand, dressed(hand.craft.now, [line.id], it.part, it.look))      # one step to undo
    none then _ = 0
```

- **`open_fan(edit f, at, round, samples)`** opens it round a place in the world, `round` metres to its sides. It follows the
  place when the camera moves, stays in the picture whatever is pressed, and goes in two arcs where one has no room.
- **`fan_turn`** answers with the screen without what was for the samples, so a press beside them is the game's: open it
  round another house, or `close_fan`.
- **A finger** that slides over them tries one after the other, and takes the one where it lets go.
- **`draw_fan(edit f, screen)`** draws them last in the game's own `draw`, also for a moment after it is closed. The hand is
  a painter's palette in the colour that is on.
- **`refill_fan`** gives the same samples with another of them on, after one was taken or undone.
- `town_samples(line)` in [`town`](../../../kits/town) are all of them for a wall, a house, a road or a fence. One of your own is
  `sample("part", "name", paint, weave)`, where the `Weave` says how it is laid: bricks, planks, tiles, straw.

| | |
|---|---|
| what there is | `Sample` `sample` `Weave` |
| the arc | `Fan` `new_fan` `open_fan` `refill_fan` `close_fan` `fan_turn` `fan_near` `fan_picked` `draw_fan` |
| where they stand | `FanPlace` `fan_places` |
