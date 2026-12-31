# handwork

Whatever is made of lines, made by hand: pick a pen and draw, pull what is there, put a door or a lamp on it, rub it
out, choose several, and keep it all as text. It lies between [`craft`](craft.md), which is the hand, and
[`rules`](rules.md), which build what stands along a line, and it knows no kinds of its own.

```orion
use town

pens = town_pens() + land_pens()
edit h = new_hand(work_with([]), plain_around(pens, []))

# In each step: `built` is what the lines have become, `sees` where a look meets the ground.
a = HandAround{pens: pens, built: built, ground: ground, sees: sees, puts: town_puts, riders: riders, handles: town_handles, runs: runs}
left = hand_turn(edit h, screen, looker(eye.from, eye.at, eye.fov, screen.width, screen.height), a)
_ = rebuild(edit built, town_stands(h.craft.now.lines, ground), ground, town_rules)
```

- **`h.pen` is a number in the list of pens**, or -1 to pull what is there. Each `Pen` has a name and a group, so a row
  of buttons is made from the list, and a new kit is in it as soon as its pens are.
- **`h.craft.now.lines` is what to build**, also while the hand is still pulling. When the hand lets go it is one step
  for `undo(edit h.craft)`.
- **What the rules have handles for can be pulled too**, as the ridge of a roof: `handles` in `HandAround` answers with those of a line.
- **What was drawn last is chosen**, so that it can be pulled at once.
- **Anything is pulled where one takes hold of it**, chosen or not: a house by its wall, its roof by the ridge, a river
  near its middle. Nothing lies over the picture to look for. `hand_signs(h, screen, looker, a)` are the small white arrows that
  show what the hand can do where it is, for `draw_signs` in [`signs`](../../editor/docs/signs.md).
- **What comes near something is joined to it**, with both its ends: a wall to a wall or into a house, a road to a road, a
  house against a house. How near is near depends on how far off one looks, and a finger is given more room than a mouse.
  [`joins`](joins.md) has how it is done.
- **What a press would give is known before the press**: `h.offers` is all that is made with it, so that a window sits in the wall while
  the hand moves over it. Build it, but give `HandAround` what is built without it. A pen that `ends`, as a house, has `offered_line(h)`, for a
  sign of what comes, and `hand_lines` draws where it would stand. R turns it, Shift and R the other way. A press on one that is there
  gives another of the same kind (`varied`).
- **With Ctrl nothing takes hold of anything.**
- **What a hand meets is what was there before it came.** A hill does not lift the hand that lifts it, and what is rubbed
  out does not open the way to what is behind it.
- **`left` is what nobody took hold of**, for the camera.

## Pens

| `PenWay` | |
|---|---|
| `draws` | a line from one end to the other |
| `goes_round` | the same, closed: a lake, a wood |
| `heaves` | a rise in the land, a mound or a mountain by how long the line is. On one that is there the hand takes hold of the slope: up and down for how high, also under the ground, and to the sides for how gentle. With Ctrl a new one is drawn over it |
| `strokes` | over the ground, as often as one likes. It has no grips afterwards |
| `sets` | one thing where the hand lets go: a door, a lamp |
| `dots` | one wherever it passes: windows |
| `bites` | takes away what it passes, and leaves a ruin |

They come from what makes the lines: `town_pens` in [`town`](../../../kits/town), `land_pens` in [`terrain`](../../terrain/docs/terrain.md). One of
your own is `pen("Hedge", "Build", PenWay.draws, drawn(0, "hedge", [], 2, 1))`.

## What the buttons do

Each gives what is made as it would be, and `hand_does` makes it so, as one step to undo:

```orion
hand_does(edit h, doubled(h.craft.now, h.picked))
```

## As text

`work_text` writes all that is made to a millimetre, and `work_from` reads it. The same lines give the same stones on
every machine, so this is all there is to save, and somebody else, or an AI, can write it.

| | |
|---|---|
| the hand | `new_hand` `hand_turn` `hand_does` |
| what is made | `work_with` `worked` `work_without` `doubled` `turned_by` `raised` `lines_dressed` `like_first` |
| around it | `plain_around` `line_met` `line_under` `grips_of` `hand_signs` `hand_lines` `over_chalk` `high_chalk` `link_chalk` `out_sign` `near_enough` `reach_line` `pulled_out` |
| text | `work_text` `work_from` |
