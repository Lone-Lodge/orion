# town

Draw a line, and there is a wall with towers, teeth and gates, a house with wings, windows, a door and
a roof of tiles, or a cobbled road. Rules for [`rules`](../../orbs/rules), so it all follows
while the game runs.

```orion
use rules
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
- A square has a well in the middle, and stalls where no road goes over it.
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
on what is told by [`pile`](../../orbs/pile). `town_riders` are those to be moved along with one.

## Your own on top

`with_rule` puts a rule of yours in the place of one, or beside them: other windows, another roof, a fence.

```orion
define my_rules(site: Site) -> list of Rule:
    with_rule(town_rules(site), "fence", fence)
```

On the ground of [`terrain`](../../orbs/terrain) roads get bridges: `land_rules(land, town_rules)`.
A whole town at once is a hundred thousand pieces, so what is far away is made of a handful each:

```orion
_ = rebuild_near(edit town, lines, ground, town_rules, plain_rules, eye, 70, 3, town_minds)
```

| | |
|---|---|
| kinds | `"wall"` `"house"` `"road"` `"square"` `"keep"`, a round tower by itself, `"lantern"` |
| | `draw_town` `town_stands` `town_riders` `town_rules` `plain_rules` `town_minds` |

[`plan`](../plan) puts them together to a town of its own accord.

- Only a terrace just over the ground gets a stair. From one higher up there is none.
- A house is not aware of a slope other than by its foundation, and roofs of wings go
  through one another rather than being joined.
