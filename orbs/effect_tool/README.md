# effect_tool

Fire, smoke and sparks in the engine's editor. A game on [`engine`](../engine/README.md) that uses [`effects`](../effects/README.md) has it by itself.

- **Space**, then *Effects*: one is put where the hand is.
- **Press one that burns**, and its ring has *Effect* (another one in its place), *Mood* (calm, wild, tall, low, bright, without its smoke),
  *Tint*, *Sliders* (beside the thing) and *Keep as own*.
- **Keep as own** writes how it is now as a template in the scene, `my_fire`. It is then among *Things* in the ring that Space opens, and in
  the library, to be put out as often as one likes. Change the template in the file, and all that were made from it follow.

All of it is values in the scene's text, `effect = (name: "fire", high: 1.6)`, so undo, the file and an AI see the same as the hand.

| | |
|---|---|
| the tool | `effect_tool` |
