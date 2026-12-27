# castle

Draw a line, and there is a castle, stone by stone: round towers under pointed roofs, a hall with
tall windows and buttresses, walls with teeth, a gatehouse, and a viaduct over the water. Rules for
[`rules`](../../orbs/rules), so all of it follows while the game runs.

```orion
use castle
use rules

edit lines = [
    draw_castle(1, "hall", [vec3(-14, 0, 0), vec3(8, 0, 0)]),
    draw_castle(2, "spire", [vec3(-17, 0, -6), vec3(0, 0, 20)], high: 27, wide: 8)
]
edit castle = build(lines, ground, castle_kit)
stones = pieces(castle, Form.stone)
```

It is a kit: `use castle` brings it in, and it never comes by itself.

## The kinds

| kind | the line is | what it becomes |
|---|---|---|
| `spire` | where it stands, and a place it faces | a round tower with a pointed roof |
| `drum` | the same | a low round tower with teeth |
| `hall` | from gable to gable | a house with tall windows, buttresses and a steep roof |
| `rampart` | a stretch for each two places | a wall with teeth, and a pier where it turns |
| `gatehouse` | the outside, then the inside | two slender towers with an arch and a grating between |
| `viaduct` | the first place says how high the deck lies | a level way on arches |

`high` and `wide` are metres. Walls go down to the ground however it slopes.

## What else it knows

- `is_pane` and `is_slate` say which finished parts are windows and roof, for a look of their own.
- `castle_met` answers what a look meets, without going through each stone. `grow_vine` in
  [`vine`](../../orbs/vine) takes it, and ivy climbs the walls and leaves the windows free.
- `tips_of` says where the roofs of the towers end, for flags.
