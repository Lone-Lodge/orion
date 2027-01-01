# mason

Walls, houses, roads and all else that is drawn along lines, as things of a scene, and the tool **Build** that draws them
in the [`editor`](editor.md). It knows no kinds of its own: a game says what it builds with, once, before it starts.
`use town` says all of this by itself. With rules of your own:

```orion
use engine
use editor
use town

define before_start():
    ground = (_p: Vec3) -> f32: 0
    stands = (lines: list of Line) -> list of Line: town_stands(lines, ground)
    along = (lines: list of Line, id: number) -> list of number: town_riders(stands(lines), id, ground)
    handles = (lines: list of Line, id: number) -> list of Handle: town_handles(lines, id, ground)
    build_with(Masonry{..plain_masonry(town_pens(), town_rules), ground: ground, stands: stands, along: along, handles: handles, puts: town_puts, parts: town_parts, looks: town_looks})
```

Then a thing in the scene's file may have a `line`, for a game on [`engine`](../../engine/docs/engine.md):

```
thing wall:
    at = (4, 0, 2)
    line = (kind: "wall", points: [(-4, 0, 0), (4, 0, 0)])
```

`points` are from the place of the thing, so it is moved, turned, copied and taken away as any other. What is not said is
as the pen of its kind has it. `style` is how its parts look, `{"roof": "slate"}`, `shape` how far its handles
are pulled, `{"jut": 0.6}`, and `fittings` what is put on it by hand.
The same words give the same stones on every machine.

Each pen has a picture of what it builds, made with the rules themselves, so a new pen has one at once
([`miniature`](miniature.md)). For one that the rules build nothing of, as a hill, `shows` in `Masonry` says what it is of.

**In the editor**: press Space in the picture and the pens come where the mouse is, in the editor's ring, or take one in Build, and draw. What is near answers while the hand pulls: a road through a wall
is a gate, and a house on a house stands on it. What was drawn last is chosen, with small white arrows where it can be pulled, and
with `Pull` anything is taken by any place on it. A window or a lamp is seen in its place before the press, and a house as the beams
that `frames` in `Masonry` gives; R turns it. What the hand does is heard, and each piece
that is laid, as `sounds` in `Masonry` says, and `beside` puts a ring by what belongs to a place, as the goods by a door; `engine` calls `hear_masonry`. The ring round it has `Another`, the
same line with other chance in it, and `Style`, with the colours that `samples` in `Masonry` tells of. One pull is one change to undo.

| | |
|---|---|
| what a game builds with | `Masonry` `plain_masonry` `build_with` `build_on` `has_masonry` |
| in the scene's file | `MasonLine` |
| for what draws the game | `MasonLaid` `lay_masonry` `mason_box` `built_box` `MasonDrawn` `new_mason_drawn` `masonry_drawn` `masonry_lines` `masonry_ground` `show_masonry_as` |
| to know what stands there | `MasonStands` `new_mason_stands` `stand_masonry` `masonry_parts` |
| the tool | `mason_tool` `hear_masonry` |
| for an AI | `masonry_told`: the pens and looks there are, in words |

## Watch out for

- `stand_masonry` with a number at the end builds no more lines than that: call it again until it has nothing to tell.
- **Order is height**: of two houses in the same place the later one in the file stands on the other. The tool sees to it.
- The ground may be shaped by lines too: say `build_on` instead, as [`acre`](acre.md) does for hills and rivers.
- It is drawn and pressed. In a game on the engine it is solid by itself; elsewhere [`firm`](../../physics/docs/firm.md) makes solid pieces of it.
