# poser

The moves of a figure of [`cutout`](../../flat/docs/cutout.md) in the hand, while the game runs. A game with the kit [`arches`](../../../kits/arches/README.md) has
it by itself, in the editor that F1 opens.

- **Press the figure** and take **Pose** in the ring. Time stands still, and one looks from near. **Moves** in the same ring begins with a move that goes.
- **Pull a hand or a foot**, and the arm or the leg follows, bent the way it always bends. The hips lift all of it while the feet stand still, and everything
  else turns about its joint. **Shift** turns a hand too. Press the same place again for what lies behind.
- **Where the hand has pulled there is a key**, a star on the line of time. Pull the line to another moment, and pull the figure there. It stops at a star when it comes near.
- **At** moves the key in time, **Seconds** says how long the move takes, and **Take the key away** does.
- **Mix in** gives the move something of another: who runs waves meanwhile. **From** says which part does it, and what hangs on that goes along.
- **As it was** takes back all that was done to the move. Each thing is one change to undo, with **Ctrl Z**.

It is written on the figure's thing in the scene, so an AI can write it as well:

```
thing hero:
    moves = {"wave": (lasts: 1, again: true, planted: true, keys: [{"near_upper_arm": -90}, {"near_upper_arm": -150}], at: [0, 0.3])}
    mixes = [(move: "run", with: "wave", from: "near_upper_arm", much: 1)]
```

## In a game of your own

```orion
# In what draws the figure. `moves` and `mixes` are what the scene says, and `figure` is without them:
pose = choose poser_pose("hero", figure, acting, feet, 1.45, 1, moves, mixes, in_editor()):
    some(held) then some(held)
    none then acting.pose
```

What goes in the game itself is `act_on` with `figure_with("hero", figure, moves, mixes)`. Then `poser_tool` among its `editor_tools()`, or a kit's `kit_tools()`.

| | |
|---|---|
| the tool | `poser_tool` |
| each picture | `poser_pose` |

## Watch out for

- A move that is changed is written whole in the scene, and the figure's own file stays as it is.
- It changes how a figure is drawn, and not where it is.
- How fast the legs go when it runs is for the game: `Seconds` is seen for moves that go by the clock.
