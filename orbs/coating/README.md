# coating

What the surface of a thing is like, as the tool **Material** on the desk of [`editor`](../editor/README.md).

A game on [`engine`](../engine/README.md) has it by itself while it is worked on.

- **One palette of balls**, lit from where the mouse is. Drag one onto something in the picture, and it wears it while it is held there. Let go,
  and it stays. One Ctrl Z takes it back.
- **Surfaces**: matte, plastic, lacquer, clay, rubber, steel, chrome, iron, gold, copper, wax, glass, frosted and glowing, and those of the scene's own.
  A press gives it to what is chosen, or puts the ball in the hand when nothing is.
- **Wear**: moss, mud, dust, soot, cracks, water, blood and paint. Dropped, they leave one spot. Pressed, they are in the hand, and one paints with
  them. *Rub out* takes away what lies there. How the strokes are kept: [`brush`](../brush/README.md).
- **Colour** in a row under them, for the surface or for the paint in the hand.
- **Fine tune** is folded away until something is chosen or a brush is in the hand: rough, metal, glow and grain for what is solid, frosted and splits
  light for glass, size and strength for a brush.
- A thing that wears a material of the game, as from the [`library`](../library/README.md), says so, with a button to take it off. The colour tints it.

**In the ring round a thing** the same is there without the desk: *Material* (the fourteen), *Own*, *Colour*, *Finish* (rough, metal, glow and grain, each pulled
out with the hand, and *All of it* for the sliders beside the thing). The thing has each of them while it is only pointed at, and a press writes it.

- **Material brush** takes the surface of the thing in the hand: press on others, or pull over them, and they have it too. Esc puts it down.
- **A window beside the ring** shows the surface that is pointed at on a large ball, and the same ball lies over the sliders for what the thing
  has now. It is not there for a material of the game's own. The signs in the ring are the ready-made balls themselves.
- **What is built of parts**, as a tower of a castle, has a ring for each of them, *Walls*, *Roof* and *Banners*, and the panel the same. The game says
  which there are with `coat_parts`, and which of them the mouse is over, so a ball lands on the roof or on the wall. It is written in `line.style`: `"roof": "(1, 0.7, 0.3)"` and `"roof surface": "rough 0.2, metal 1"`.
- **Keep material** writes the surface as a template in the scene, `my_material`: a ball that wears it. It is under *Own* in the ring of every
  thing from then on, among *Things* in the ring that Space opens, and in the library. Any template that says how a surface is stands there.

It writes the same lines as a hand or an AI would: `paint`, `coat.rough`, `glass.rough`, `skin`, `wears`. So a game whose things have those has use for the tool.

| | |
|---|---|
| the tool | `coating_tool` |
| what is built of parts | `PartCoated` `coat_parts` |
| pictures of the ready-made, for what draws the game | `coating_asks` `show_coatings` |
