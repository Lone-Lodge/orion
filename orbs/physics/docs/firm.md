# firm

The things of a scene are solid. Walls, houses, stairs and fences that are drawn with **Build** in the editor, and all things
with a `form`, can be walked into and stood on. When the scene is changed they follow, while the game goes on.

```orion
use physics

# In what the game has: `walk: Adventure, things: Things<Mine>, firm: Firm`, with `new_firm()` to begin with.
define step(before: Game, t: Turn<Wish>) -> Game:
    edit g = before
    firm_up(edit g.firm, edit g.walk.who, edit g.walk.bodies, edit g.walk.space, g.things)
    go_by(edit g.walk, t.hands, t.step)
    g
```

`things` are those of [`engine`](../../engine/docs/engine.md), and the rest is from [`physics`](physics.md) and [`world`](../../world/docs/world.md): any game that
has bodies can use it, with [`adventure`](../../character/docs/adventure.md) or without.

| | |
|---|---|
| what stands there | `Firm` `new_firm` `firm_up` |
| who one has met | `firm_who(g.firm, "gate")` is the body of the thing with that path |

- **Every stone is there**, so one goes through a gate, up a stair and in where a wall has been erased. A thing of many stones
  costs a step as much as one body until somebody is near it. The village of the page "Orion Build", 3,000 stones, is made in 9 ms.
- **Only what was changed is made again**, and what only has something new beside it, as a wall that a road goes through.
  One line in a step, so that no step waits for all.
- What is thin in two ways, as window frames and flowers, is only to be seen.

## Watch out for

- A `tube` is a box as wide as to be between its corners and its sides. A thing with a `model` or a `plant` is not solid.
- A thing that is `hidden` is not there.
