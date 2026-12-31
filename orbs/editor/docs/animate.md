# animate

A figure's moves in the hand, while the game runs. See a hand that misses the ledge, hold time, pull the hand to the ledge, and it is so from
then on. A game with [`adventure`](../../character/docs/adventure.md) has the tool by itself, in the editor that F1 opens.

- **Pull a part** of the figure in the picture: a hand, a foot, an elbow, a knee, the hips or the head. Nothing is taken first, and time stands still while the hand pulls. A hand or a foot
  that comes near a wall lies flat on it; **Ctrl** lets it go past. **Shift** turns it instead of moving it. The head and the back are only turned. One who is far away is only chosen.
- **The line under it** goes back through the last seconds. Beside it are **New move**, and **Fine tune** for the window with all the rest.
- **Watch** in the ring that Space opens shows a move on the spot, over and over: walk, run, jump, swim. What is known only where it is done, as to climb,
  is done in the game, and the line goes back to it.

In the window:

- **Only here** makes what is pulled so just at that moment of the move, and a star on the line says where. Without it, it is so all through the move.
- **Both sides** gives the other hand or foot the same, half a stride later.
- **Mix in** puts something of another move in this one, in the arms alone or in all but the legs.
- What is pulled is one change to undo, with **Ctrl Z**. **As it was** takes away all that was put right about a part in a move.

It is written as `posture` on the thing in the scene, which [`posture`](../../motion/docs/posture.md) describes, so an AI can write it as well.

## The window

**Animate** at the lower edge shows the figure by itself on a floor of its own while the game goes on: who is chosen, or the first who walks.
Its moves are in a row beside it, with the line of time over them. A pull beside it turns it and the wheel brings it nearer, and a hand,
a foot or another part is pulled there as in the game, but past what stands in its way. In a game with nobody who walks it is the engine's own
figure, to look at moves with.

## A move of your own

**New move** under the figure, in its ring or in the window makes one by hand, from what is seen just then: the engine's walk, a recording, or somebody who stands.

- **In the picture**: pull a hand, roll the **wheel** while you hold it to go on in time, and pull it further. The way it goes is drawn as a white line with a star for each key, and a star
  is pulled right there. The tick has the figure do it in the game, and the cross leaves it.
- **Pull the line** to a moment and then a hand, a foot, a knee or the head. That is a key, and a star on the line. A part goes softly from key to key and never past them, and
  after the last back to the first. **Pull a star** to have it earlier or later.
- **Seconds** makes all of it longer or shorter, **Goes on top of** changes what lies under it, and a hand that was pulled can be closed. **Both sides** gives the other hand or foot
  the same key. **Undo**, **Redo** and Ctrl Z are for the move while it is shown.
- **Curves** opens a graph of how the part goes: **Place**, **Turn** and, for a hand, **Bend**, one coloured line for each way. Pull a star up, down or along, and the figure follows. The chosen one
  has an end on both sides, for how steep it is there; with Ctrl only one of them is pulled. "To the next star" it goes softly, straight, or is still until then.
- **Says here** has the game told something at that moment, as "hit" when a sword strikes: `system struck(it: MoveSays)` hears `it.from` and `it.says`.
- It lies in `moves/my move.move`, as text an AI can write too, and whoever has two legs can do it: it is in the ring round them, and `moves = "my move"` or
  `PlayMove` has them do it. See [`movebook`](../../motion/docs/movebook.md).

## Several at once

With somebody chosen and **As in the game** lit there is a row for what they do, and **One more on top** lays another there: with all of the body, the arms, one arm, the head or the legs, and as much
of it as you say. It is `moves = "dance + wave on left arm at 0.5"` in the scene.

## In a game of your own

```orion
# In what draws the figure, last of all:
pose = animated("hero", figure, pose, how, worn, in_editor(), step, meets)
```

`how` is the `Posture` of the thing, `worn` where it is in its moves, and `meets` what a look meets in the world, as a `FigureMet`.
Then `animate_tool` among the game's `editor_tools()`. Without the editor open it only does what `held_so` does.

| | |
|---|---|
| the tool | `animate_tool` |
| each picture | `animated` `FigureMet` |
| by itself | `figure_alone` |

## Watch out for

- It changes how a figure is drawn and not where it is. How fast it walks or how high it jumps is in [`hero`](../../character/docs/hero.md).
- For two legs only.
