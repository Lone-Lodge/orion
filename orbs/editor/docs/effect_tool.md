# effect_tool

Fire, smoke and sparks in the engine's editor. A game on [`engine`](../../engine/docs/engine.md) that uses [`effects`](../../effects/docs/effects.md) has it by itself.

- **Space**, then *Effects*: one is put where the hand is.
- **Take hold of the flame** and pull, also one that is not chosen. At its foot it moves, at its edge it grows wider, and higher up it burns higher, or
  leans as in a wind when pulled aside. The wheel makes it faster or slower meanwhile. It is written when the hand lets go, and Esc gives it up.
- **Under a chosen one** lie its colours, slower, faster and *Fine tune*, which opens the sliders.
- **Press one that burns** with the right button, and the ring round it has *Effect* (another one in its place), *Mood* (calm, wild, tall, low, bright), *Parts* (without
  its smoke), *Tint*, and *Dials*, where a value is pulled out with the hand. The game shows each of them while it is only pointed at.
- **All sliders**, among the dials, opens them beside the thing, with one for each part.
- **A window** beside the ring, and over the sliders, shows the effect burning by itself. A pull turns it, and the wheel brings it nearer.
- **Keep effect** writes how it is now as a template in the scene, `my_fire`. It is then among *Things* in the ring that Space opens, and in
  the library, to be put out as often as one likes. Change the template in the file, and all that were made from it follow.

All of it is values in the scene's text, `effect = (name: "fire", high: 1.6)`, so undo, the file and an AI see the same as the hand.

| | |
|---|---|
| the tool | `effect_tool` |
