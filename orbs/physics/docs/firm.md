# firm

What [`building`](../../building/README.md) makes of its rules, as solid pieces.

```orion
pieces = loop p in parts: loop it in pieces_of(p): collect it
walls = standing_shape(edit space, pieces)
```

- A game on the engine needs none of it: the things of its scene are solid by themselves.
- What is thin in two ways, as window frames and flowers, is only to be seen. Cloth stops nobody.
