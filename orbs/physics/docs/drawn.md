# drawn

What is drawn is what one walks into: the mesh of a whole town as boxes no larger than what is seen.

```orion
use physics

firm = drawn_firm(town, low, high, ground)           # once, when the town is made
near = things_under(edit walk, near, (p: Vec3) -> list of Body: drawn_boxes(firm, p, 6), goes: 4)
if is_drawn_near(firm, ahead, 0.3): turns_aside()    # a horse goes round it by itself
```

- `ground` says how high one stands at a place. What is from 0.35 to 1.5 metres over that is in the way: a step is stepped on, and an awning is gone under.
- The squares are 0.125 metres, or as large as `cell` says, and a box is as high as what is drawn in it. A chest is as high as a chest.
- It is laid out once and takes 8 bytes for each square. The boxes about a figure in a full street take about 0.1 ms to find.
