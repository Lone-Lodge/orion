# play

A whole game in one call: a window, a scene from a file, sixty steps a second, and pictures.
While you work on it, it never has to be started again.

```orion
define main():
    play_game(
        title: "The bay",
        scene: embed "bay.scene" as Scene<Parts>,
        file: "bay.scene",
        fresh: new_game,
        stand: stand,
        step: step,
        prepare: prepare,
        draw: picture_of)
```

| | |
|---|---|
| `title` | what the window is called |
| `scene`, `file` | the scene as it was when the game was built, and the file it came from |
| `fresh() -> Game` | a game with nothing in it |
| `stand(game, scene) -> Game` | puts the scene in the game: at the start, and each time the file changes |
| `step(game, screen) -> Game` | a sixtieth of a second; keys and mouse are in `screen` |
| `prepare(screen) -> Art` | puts models and pictures on the graphics card, once |
| `draw(game, art, screen) -> Art` | one picture |
| `has_now(game, path) -> maybe Parts` | what the thing with that path has now. It may be left out; then `orbit ask see` and `save` know only what the file says |
| `settings` | what `embed "game.config" as Settings` gives, from [`settings`](../../ui/docs/settings.md). It may be left out |

A game with steering, a menu, settings and saving
starts with [`engine`](engine.md), which is made of this.

## While it runs

```sh
orbit run bay.or             # in a window
orbit run --page bay.or      # in a web page, at http://127.0.0.1:4180
```

- **Change the code and save.** The game goes on from where it was, with the new code, in a few seconds
  for a small game and up to half a minute for a large one. `stand` is only called again when it, or the scene, has become another. With a fault in the code it goes on as it was, and the fault is told in the
  terminal, over the page, and by `orbit ask state`.
- **Change the scene and save.** It is in the game a tenth of a second later.
- **Ask it, from another terminal:** `orbit ask see red`, `orbit ask change red speed 12`,
  `orbit ask save red`, `orbit ask pause`, `orbit ask back 120`, `orbit ask picture`. What is
  changed is written in the scene's file. [`live_link`](../../live_link/docs/live_link.md) has all of it.

- **Turn and measure it.** F2, or the button `Tools`, finds every [`dial`](../../live_link/docs/dial.md) in the code, what takes time and
  the log, and compares the values of a dial in turns: [`palette`](../../editor/docs/palette.md).
- **Look inside it.** With `play_open` from [`inspect`](../../editor/docs/inspect.md) in place of `play_game`, F1
  shows its things as a tree, to press, move and change.

None of this is in a game that is built to be handed over.

## When nobody looks

A window that is minimised or covered has fifteen turns a second. The steps go on as before, and `nobody_looks()` is true: leave out
what is only to be looked at, and say `no_picture()` from `gpu`. `orbit ask picture` wakes it, and gets its picture when ten are drawn.

## Watch out for

- **All that changes is in `Game`, and only data.** It is kept for going back in time, and
  handed to the next version of the code, so it cannot hold a function, and nothing from the
  graphics card: models and pictures belong in `Art`.
- **A changed type keeps what it can.** A new field is 0, `""` or `false` in the game that
  runs, and `orbit ask back` does not reach to before the change.
- Every step is just as long, so the same keys give the same game. When the computer
  cannot take more than five steps for a picture, the game slows down instead.
- A function of your own called `draw` hides the one in `gpu`, so call it something else.

| | |
|---|---|
| the game | `play_game` |
| with something around it | `play_with` `Play` `Around` `Sight`, as [`inspect`](../../editor/docs/inspect.md) does |
| for a loop of your own | `pace_of` |
