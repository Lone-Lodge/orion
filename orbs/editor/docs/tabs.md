# tabs

Several scenes of a game open at once in the [`editor`](editor.md), as the tabs of a browser. A game on
[`engine`](../../engine/docs/engine.md) has it by itself while it is worked on: every file in `scenes` can be opened, and a new one is begun with a press: a floor, a sky, and whoever is played in the scene one comes from.

- Each has a game of its own, a [`live_link`](../../live_link/docs/live_link.md) of its own to its file, and so its own changes to undo. What is chosen, and from where one looks, stays with each.
- Only the one that is seen is drawn. The others rest exactly where they were left, or go on when they are told to: then their systems take as many steps as the
  one that is seen, and hear nothing of the hand.
- One that is shut is taken from the row. It is as it was when it is opened again, for as long as the program runs.
- `orbit ask`, and an AI over the bridge, speak with the scene that is seen.
- When the code changes under `orbit run`, the new version goes on with the scene that the game begins with, and the others are opened anew.
- What a player has saved is not touched by another scene that is tried here.

A game with a loop of its own calls `scenes_turn` once a picture, after `edit_turn`:

```orion
is_other = scenes_turn(edit game, edit live, edit desk, Opens{file: "scenes/start.scene", scenes: {}, fresh: fresh, stand: stand, step: step}, steps)
```

It is true when `game` and `live` are those of another scene than in the picture before: then nothing is to be drawn as on its way from the one to the other.

| | |
|---|---|
| once a picture | `scenes_turn` `Opens` |
| whether it is another than the first | `in_another_scene` |
| which one is seen | `scene_in_sight` |
