# cost

What each part of a game takes of a picture, on the card and in the program. A tool on the desk of [`editor`](../editor/README.md).

A game on [`engine`](../engine/README.md) has it by itself while it is worked on. **60** and **120** say how many pictures a second
you want: the first line tells what there is to spare, or how much too much it is, and each part has a line under it as
long as its share of the time there is. What alone takes a quarter of that is yellow.

- **The program** is every `measure "name":` in it, those that lie in another moved in, and every system of the game by its name.
  So what you want to see is one line of your own: [`log`](../log/README.md) tells how.
- **The card** is each look and each work by itself, the longest first. A Mac tells nothing.
- F12, Worst, has the same with the file and line of each ([`blame`](../blame/README.md)).
- It measures only while somebody looks at it, so it costs nothing when it is put away.

The card and the program work at the same time, so it is the slower of the two that decides how many pictures there are.

A game that does not run on `engine` puts `cost_tool(live)` among its tools, and calls `cost_turn(seconds)` once a picture.

| | |
|---|---|
| the tool | `cost_tool` `cost_turn` |
