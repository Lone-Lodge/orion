# joins

What is pulled close to something is joined to it: end to end, a wall to the middle of another, a wall into a house, a
house against a house. [`handwork`](../../editor/docs/handwork.md) uses it for all that a hand draws and pulls, and it can be used without
a hand, for lines that a program or an AI has written almost right.

```orion
others = mates(wall, lines, built)
wall = ends_joined(wall, others, 1.5)
house = carry(house, carry_to_join(house, others, 1.5))
```

- **It knows no kinds.** A line is joined to those of its own kind, and to whatever is built and stands a metre or higher.
  A wall does not go to a river, and a river does to a river.
- **An end goes before the way between the ends**, as it is what one most often wants to come to.
- **What is stiff, as a house, is met on its outside.** What comes there goes a little in under it, and further when it
  comes askew, so that no light is seen in the joint.
- **A house that comes against a house** is turned the little that it is askew, up to 16 degrees, and is flush with the
  other where it nearly is. Pulled further in, it is left where the hand has it.
- A ring has no ends, and nothing becomes shorter than a metre by being joined.

| | |
|---|---|
| | `mates` `brought_to` `ends_joined` `corner_joined` `carry_to_join` |
