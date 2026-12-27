# coating

What the surface of a thing is like, as the tool **Material** on the desk of [`editor`](../editor/README.md).

A game on [`engine`](../engine/README.md) has it by itself while it is worked on.

- **Fourteen to begin from**: matte, plastic, lacquer, clay, rubber, steel, chrome, iron, gold, copper, wax, glass, frosted and glowing.
  Press one for the chosen thing, or drag it onto something in the picture, which has it while it is held there. One Ctrl Z takes it back.
- **Colour** by hue, strength and light as it looks on the screen, or one of ten patches. Those that are not metal keep the colour the thing had.
- **Rough, Metal, Glow, Grain** for what is solid, **Frosted** and **Splits light** for glass.
- A thing that wears a material of the game, as from the [`library`](../library/README.md), says so, with a button to take it off. The colour tints it.

It writes the same lines as a hand or an AI would: `paint`, `coat.rough`, `glass.rough`, `skin`, `wears`. So a game whose things have those has use for the tool.

| | |
|---|---|
| the tool | `coating_tool` |
| pictures of the ready-made, for what draws the game | `coating_asks` `show_coatings` |
