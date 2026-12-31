# castle

Draw a line, and there is a castle, stone by stone: round towers under pointed roofs, a hall with
tall windows and buttresses, walls with teeth, a gatehouse, and a viaduct over the water. Rules for
[`rules`](../../orbs/building), so all of it follows while the game runs.

```orion
use castle
use building

edit lines = [
    draw_castle(1, "hall", [vec3(-14, 0, 0), vec3(8, 0, 0)]),
    draw_tower(2, "spire", vec3(-17, 0, -6), vec3(0, 0, 1), 27, 8)
]
edit castle = build(lines, ground, castle_kit)
stones = pieces(castle, Form.stone)
```

It is a kit: `use castle` brings it in, and it never comes by itself.

## The kinds

| kind | the line is | what it becomes |
|---|---|---|
| `spire` | from one side of it to the other | a round tower with a pointed roof |
| `drum` | the same | a low round tower with teeth |
| `hall` | from gable to gable | a house with tall windows, buttresses and a steep roof |
| `rampart` | a stretch for each two places | a wall with teeth, a pier where it turns, and a gate where one is put |
| `gatehouse` | the outside, then the inside | two slender towers with an arch and a grating between |
| `viaduct` | from shore to shore, `high` over the higher of them | a level way on arches |

`high` and `wide` are metres. `draw_tower(id, kind, at, faces, high, wide)` makes a tower from its middle. Walls go down to the ground however it slopes.

## By hand

`castle_pens()` and `castle_puts` are what [`handwork`](../../orbs/building) needs: Tower, Turret, Hall, Wall,
Gatehouse and Bridge are drawn, Gate opens a wall where it is pressed, and Ruin lets fall what it is rubbed over.
`games/bramblewick` is a whole game's use of them.
`castle_frame` is a line as beams, and `castle_foot` where it stands: what is shown before the press.
What is drawn with `bare` from [`rules`](../../orbs/building) has only its walls and roof, and `fit` puts windows, doors, dormers, lamps and banners on
it: `castle_fittings` says what each kind takes, `castle_parts`, `castle_looks` and `castle_samples` what can be painted. A look may be a colour, `(1, 0.7, 0.3)`, and with
`styled(line, "roof surface", "rough 0.2, metal 1")` the roof is of gold: such a piece says so in `wears`, and `castle_surface` reads it for what draws. The
same goes for "stone surface" and "paint surface". A road that
goes through a wall opens it. `castle_opened_up` turns the windows that a line has by itself into such things.
`castle_solid` is what a hand and an ivy meet of a part: round where the tower is round, and as far out as its stones.

A hall with a door in it is hollow, with floor, table and lanterns. `castle_doors(built)` tells of the doors that have a room behind them and `leaf_open(door, 0.5)`
gives the leaf as it stands then, for a game that has them open. What `is_of_room` wears is drawn by itself, and `castle_rooms` is what stands still of it.

## What else it knows

- `castle_feet` is where the walls stand, `off_walls` how far a place is from them, and `along_walls` gives places at
  the foot of a line, for grass and trees that make room and flowers that come up beside.

- `is_pane` and `is_slate` say which finished parts are windows and roof, for a look of their own.
- `castle_panes` gives the panes of all that is built, dark glass by themselves: a game puts the sky in them by day and a light behind them by night.
- `castle_met` answers what a look meets, without going through each stone. `grow_vine` in
  [`vine`](../../orbs/foliage) takes it, and ivy climbs the walls and leaves the windows free.
- `tips_of` says where the roofs of the towers end, for flags.
