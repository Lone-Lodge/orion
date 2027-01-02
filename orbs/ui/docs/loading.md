# loading

What is seen while a game is made ready: Orion's mark on a dark ground, with a star that goes round it, or a screen of the game's own.
Nothing is written there. After five seconds a hair below the mark shows how much has come. The game
comes into sight when all that its first picture asked for is there, so nothing pops in afterwards.

Every game on [`engine`](../../engine/docs/engine.md) has it, and nothing needs to be said. To have another:

```orion
use engine
use ui

define loading_screen() -> LoadingScreen:
    LoadingScreen{..orion_loading(),
        picture: embed "castle.jpg",                     # fills the window, and the mark stands small in a corner
        tips: ["Hold the wall to pull it higher."]}      # one at a time, six seconds each
```

| `LoadingScreen` | |
|---|---|
| `picture` | the bytes of a .jpg, or `""` |
| `ground` `ink` `accent` | the colours behind, of the mark and the tips, and of the star |
| `tips` | lines to read below the mark |
| `mark` | whether Orion's mark is there |
| `draw` | a function that draws all of it instead, from a `Loading` and the `Screen`, and answers `true` |

`draw` gets how far it has come as `share`, from 0 to 1, and `open`, which goes from 0 to 1 as the game comes into sight.

## The menu first

With `first = "menu"` under `screen` in `game.config` a game on `engine` shows the mark for a moment and then its name and menu, while
the world is made ready behind them. Who chooses to play before that sees this screen, for what is left and no longer. Without it the
game itself comes first. The menu moves also while `fresh`, `prepare` and the first picture work: each time the program hands
something to the card (`breathe` in [`gpu`](../../gpu/docs/gpu.md)), a picture is shown if it is time for one. A long stretch that only counts holds it up, and belongs
in [`soon`](../../gpu/docs/soon.md) or gets a `breathe()` of its own. In a browser where a program cannot wait (Safari before 27) the menu comes when the world is made. A program that `orbit run` has started goes straight into the game, and a page shows the menu also with the editor in it.

## What a game begins with

Marks, first settings and the game's name, from a few lines in `game.config`:

```
opening:
    marks = ["My studio", "orion"]
    says = "Made in the north"                 # a line under the first of them
    asks = ["language", "size", "bright", "loud"]
    waits = true
    letters = "carved"                         # or "plain", or a file in `fonts/`; left out, the menu's own hand
    ground = [0.01, 0.014, 0.02]
    ink = [0.84, 0.9, 0.97]
    accent = [0.36, 0.55, 0.78]
```

A name is written out, or is the picture `marks/My studio.png`. `marks/My studio.tune` has a `sound mark:` that is heard with it. `orion` is
Orion's own, which a page leaves out, for it was there while the program was fetched. Any key passes a mark. When the world is there the one that stands
goes and those left are passed over, so they make no start longer. What is under `asks` comes once for each player, and with `waits` the
game's name then stands over the world until a key is pressed. `opening` brings the menu first by itself.

## What it waits for

What [`pending`](../../tasks/docs/pending.md) is told of: shaders, what `soon` makes on another core, files of `stream` and `assets`, land of
`roam` that is near, scenes that come in pieces, and light that goes from wall to wall in `render`. Then some forty pictures more, in which light and edges are gathered. Meanwhile the game
is drawn under the screen, stands still and is not heard. Something of your own that takes several pictures says `note_pending()`
in each of them until it is there, or `note_working()` when it is being made and is sure to come.

What is being made is waited for however long it takes. What never comes keeps nobody out: after 20 seconds with nothing new, or 90 in all, the game begins and the log says so. What is
far away in a large world comes as one walks there, as always.

- **Another place in the same game**: call `load_again()` when it goes there. The screen comes back only if there is something to
  wait for. The menu's "Begin again", "New" and "Open" do it by themselves.
- **In a window** the screen is there before the game is made, and moves on each time something is handed to the card. What only
  counts for long is better made with [`soon`](../../gpu/docs/soon.md).
- **In a page** the same mark is there while the program is fetched, drawn by the page itself: `orionLoading` in
  `runtime/orion_screen.js`. This goes for every program with a window, also without `engine`. A page of your own has the colours in
  `--orion-ground`, `--orion-ink` and `--orion-accent`, and `data-loading="none"` on the canvas is without it.
- **A new version of the code**, while it is worked on, comes without it.

| | |
|---|---|
| what it looks like | `LoadingScreen` `orion_loading` |
| the marks | `OpeningMark` `Opening` `new_opening` `opening_turn` `is_shown_out` `mark_now` `draw_opening` |
| for who has no `engine` | `Loading` `new_loading` `loading_turn` `is_loading` `covers` `draw_loading` `loading_look` |
| going elsewhere | `load_again` |
