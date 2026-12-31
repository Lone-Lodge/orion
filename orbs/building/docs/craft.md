# craft

Make things by hand while the game runs: draw them, pull them by knobs, let them snap to each other, see what it
becomes before letting go, and undo and redo as far back as one likes. It does not know what is made.

```orion
type Garden: stones: list of Vec3
type Hold: stone(number)

define moved(g: Garden, t: Tug<Hold>) -> Garden:
    choose t.mark:
        some(m) then Garden{stones: loop i, s in g.stones: collect if stone(i) is m then t.to else s}
        none then Garden{stones: append(g.stones, t.to)}

edit c = new_craft(Garden{stones: []}, stone(0))

# In each step:
knobs = loop i, s in c.now.stones: collect knob(stone(i), s)
left = craft_turn(edit c, screen, looker(eye.from, eye.at, eye.fov, screen.width, screen.height), knobs, ground, moved)
```

- **The game hands over one value with all that is made**, the knobs there are to take hold of, and a function that says
  what a pull does to the value. `c.now` is what to draw, also while the hand is still pulling.
- **A pull is always worked out from what there was before the hand came.** So what one sees is the answer itself, nothing
  gathers up on the way, and to let go of it (escape, or a second finger) is only to forget it.
- **Undo is all of it at once**, whatever was done: every moment is a whole value, and what is the same in two of them is
  shared. `craft_set` is for what a button does, and is a moment too.
- **What nobody took hold of is given back**: the answer of `craft_turn` is the screen with what is left, for the camera.
  With `draws: false` a hand beside the knobs is always for the camera.

| a knob slides | |
|---|---|
| `over_ground` | where `ground` says, which gets a place and a way and answers what is met there |
| `slides_along(axis)` | up and down, or any other way |
| `on_a_level(axis)` | on the level that the axis stands on |
| `turns_round(axis)` | `t.turned` is how far, in parts of a whole turn, and may be many turns |

`t.mark` is the knob, and none when the hand draws; `t.path` is then the way it went. `t.done` is true once, when it lets go.

## Snapping

`Snap{..no_snap(), points: .., lines: .., step: 1, turns: 16}`: places win over lines, and lines over the net of `step`. How
near one has to be is counted on the screen, so it feels the same from near and far. A knob that slides along an axis is
caught by how high the places are, wherever they stand. A line that is drawn back to where it began is caught there, and
`t.caught` is `by_point`.

## Several at once

`chosen(list, mark, more)` is the list of what is chosen after a press: that one alone, or with `more` one more, or one less
if it was there. `in_frame(looker, a, b, knobs)` gives the marks of all knobs in a frame drawn over the screen.

## A stroke over a surface

`dabs(path, 0.3)` lays a stroke out in touches that are as far from each other however fast the hand went. A `Dab` is a
place, the way the surface faces there and how hard. What it becomes is the caller's: a mark, a plant, a lift of the
ground. Where the hand passed an edge to something far behind, the stroke is broken.

| | |
|---|---|
| the work | `new_craft` `craft_turn` `craft_set` `undo` `redo` `can_undo` `can_redo` `let_go` `held_mark` `is_crafting` `held_place` |
| what is pulled | `knob` `Knob` `Slide` `Tug` |
| snapping | `no_snap` `snapped` `Snap` `Caught` |
| strokes | `Dab` `dabs` |
| several | `chosen` `in_frame` |
| from the screen to the world | `looker` `way_through` `place_seen` `knob_wide` `met_level` `met_axis` `turned_about` |

## Watch out for

- **`ground` is the one from before the hand came** if it is the ground that is made. Otherwise a hill lifts the hand that
  lifts it.
- `c.near` is the knob under the mouse and `c.pressed` the last one that was pressed and not pulled: to choose by.
- It draws nothing. `place_seen` says where a knob is on the screen, and `knob_wide` how large it is in the world to
  look as large from everywhere.
- Undo has no key of its own: the game knows which keys are free.
- 400 moments are kept, and the oldest goes first.
