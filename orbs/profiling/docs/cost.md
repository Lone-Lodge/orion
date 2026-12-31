# cost

What each part of a game takes of a picture, on the card and in the program. A tool on the desk of [`editor`](../../editor/docs/editor.md).

A game on [`engine`](../../engine/docs/engine.md) has it by itself while it is worked on. It says first whether the game holds **60** and **120**
pictures a second, and with how much to spare. Press one of them, and the line under each part is as long as its share of the time
there is for such a picture. What alone takes a quarter of that is yellow.

- **The program** is every `measure "name":` in it, those that lie in another moved in, and every system of the game by its name.
  So what you want to see is one line of your own: [`log`](../../log/README.md) tells how.
- **The card** is told in groups, as Light, Shadows and Water, the dearest first. Press one to see the shaders in it. Which shader is in which group
  is in `passes.told`; one that is not there comes under Other. **Between the works** is what the card took besides, as when one work waits for another. A Mac tells nothing.
- F12, Worst, has the same with the file and line of each ([`blame`](blame.md)).
- It measures only while somebody looks at it, so it costs nothing when it is put away.

The card and the program work at the same time, so it is the slower of the two that decides how many pictures there are.

A game that does not run on `engine` puts `cost_tool(live)` among its tools, and calls `cost_turn(seconds)` once a picture.

| | |
|---|---|
| the tool | `cost_tool` `cost_turn` |
