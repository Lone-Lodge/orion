# town

**In a game without `main`** `use town` is enough: what has a `line` in the scene is built, firm for one who walks, and the editor has the tool Build.

```
thing wall:
    line = (kind: "wall", points: [(-12, 0, 12), (0, 0, 15), (12, 0, 11)])
```

Draw a line, and there is a wall with towers, teeth and gates, a house with wings, windows, a door and
a roof of tiles, or a cobbled road. Rules for [`rules`](../../orbs/building), so it all follows
while the game runs. In a program with a drawing of its own:

```orion
use building
use town

edit lines = [
    draw_town(1, "wall", [vec3(-20, 0, 0), vec3(20, 0, 0)]),
    draw_town(2, "road", [vec3(0, 0, -10), vec3(0, 0, 10)])
]
edit town = build(lines, ground, town_rules)
stones = pieces(town, Form.stone)
```

It is a kit: `use town` brings it in, and it never comes by itself.

## What the lines know about each other

- A wall has a tower in each end, in sharp corners and where it meets another wall, and
  two walls share the one where they meet.
- A road through a wall gets a gate, and the wall is raised if the gate needs it.
- A house gets a wing for each straight stretch. Its only door is where a road is
  nearest, and no window looks into a wall or another house.
- A wall that goes into a house stops there.
- A fence opens where a road goes through it.
- Bunting hangs from post to post, and is tied to a house or a wall where it comes to one.
  Its flags have the form `flag`: hand each of `pieces(built, Form.flag)` to `swung` in `rules` with the wind, and they blow.
- Where a road is steep it goes up in steps of stone.
- **Stairs** are one line as well: up from the ground, level as a bridge as high as the line is, and down again, with a curb
  on each side and on arches where there is room under it. An end by a wall or a terrace goes up to it: the teeth of the wall
  or the rail leave room, and the terrace has no wooden stair then. A corner whose y is not 0 is gone over that high. A short
  one is lower, and a road goes under in an arch of its own.
- On a land of [`terrain`](../../orbs/terrain) the cobbles of roads and squares lie in the ground itself, as `vista` draws it.
- A square has a well in the middle, and stalls where no road goes over it.
- Along the walls of a house stand the things of kit [`goods`](../goods): pots by the door, barrels, firewood and a bench. They keep off
  roads, doors, stairs and other houses, and stay where they are when the other end is pulled. The look "yard" says what there is.
- Courses of stone are level however the ground slopes, and walls go down to it.

## A house on a house

Hand the lines through `town_stands`, and a house that is drawn over another stands on it:

```orion
lines = town_stands(lines, ground)
_ = rebuild(edit town, lines, ground, town_rules)
```

The lower one gets a terrace for a roof, with a rail wherever one could fall, and the upper one a door out to it. A
stair goes down to the ground the shortest way that is free, past no door and no wall. Where the upper one hangs out there
are posts under it, and a road goes between them. One that
covers all of the lower has no terrace to step out on, and gets a balcony where there is room. Those drawn first are the lowest. What stands
on what is told by [`pile`](../../orbs/physics). `town_riders` are those to be moved along with one.

## Chosen by hand

What nobody chooses the rules choose. The rest is told line by line, with `styled` and `fit` of `rules`:

```orion
lines[0] = styled(styled(lines[0], "roof", "slate"), "corners", "stone")
lines[0] = fit(lines[0], "window", vec3(2, 1.5, 4), 1, ground)
```

- `town_parts(kind)` says which parts of a wall, house, road or fence can have a look, and `town_looks(part)` which looks
  there are. A colour such as `"#7a8c5e"` is a look too.
- `town_fittings(kind)` says what can be put on it: `"window"` `"door"` `"blank"` `"lamp"` `"banner"` `"chimney"` `"dormer"` `"gate"` `"gone"`.
- Windows side by side become one wide window, one by the floor is a door, and a door high up gets a balcony. In a wall they
  are arched openings and gates. A house with a chimney by hand has none of its own.
- A dormer stands in the slope as near to where it was put as there is room for, with its own roof below the ridge.
  A window put on a roof is one.
- **A house is shaped by pulling.** `town_handles(lines, id, ground)` are what `handwork` shows: `"roof"` is how high it is
  for each metre of width (0.6, and flat it is a terrace), `"sag"` how much it curves in between ridge and eaves (up to
  0.7), `"hip"` how far the ridge is drawn in from the ends, `"jut"` how far the storeys above the lowest stand out on
  their braces. In code: `shaped(line, "jut", 0.6)`.
- A door, a window or a gate is pulled by its upper corner, higher and wider, and the wall goes up over a gate that is
  higher than it. A window that is wide has no shutters.
- **Smoke** is for the game to draw: `town_smoke(built)` are the tops of the chimneys, for `smoke` in [`vfx`](../../orbs/effects).
- **What would come there**: `town_frame(line, ground)` are the beams of a house, to be shown where the hand is before it says yes,
  and `town_foot` where its corners stand.
- **Light in the windows** too: `town_lit(built)` are the panes with somebody at home and the lamps, to be given a glow when it is
  dark.
- `"gone"` is a bite out of it, and a ruin is left.

## Your own on top

`with_rule` puts a rule of yours in the place of one, or beside them: other windows, another roof, a hedge.

```orion
define my_rules(site: Site) -> list of Rule:
    with_rule(town_rules(site), "hedge", hedge)
```

On the ground of [`terrain`](../../orbs/terrain) roads get bridges: `land_rules(land, town_rules)`.
A whole town at once is a hundred thousand pieces, so what is far away is made of a handful each:

```orion
_ = rebuild_near(edit town, lines, ground, town_rules, plain_rules, eye, 70, 3, town_minds)
```

| | |
|---|---|
| | `draw_town` `town_pens` `town_puts` `town_handles` `town_smoke` `town_lit` `town_sounds` `town_beside` `town_frame` `town_foot` `town_parts` `town_looks` `town_samples` `town_fittings` `town_stands` `town_riders` `town_rules` `plain_rules` `town_minds` |
| kinds | `"wall"` `"house"` `"road"` `"stairs"` `"fence"` `"bunting"` `"square"` `"keep"`, a round house with a pointed roof, `"lantern"` |

[`plan`](../plan) puts them together to a town of its own accord.

- Only a terrace just over the ground gets a stair. From one higher up there is none.
- A house is not aware of a slope other than by its foundation, and roofs of wings go
  through one another rather than being joined.
