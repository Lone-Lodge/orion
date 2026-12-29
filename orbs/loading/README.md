# loading

What is seen while a game is made ready: Orion's mark, whose star goes round it while the way is lit as
things come, or a screen of the game's own. The game
comes into sight when all that its first picture asked for is there, so nothing pops in afterwards.

Every game on [`engine`](../engine/README.md) has it, and nothing needs to be said. To have another:

```orion
use engine
use loading

define loading_screen() -> LoadingScreen:
    LoadingScreen{..orion_loading(),
        picture: embed "castle.jpg",                     # fills the window, and the mark stands small in a corner
        tips: ["Hold the wall to pull it higher."]}      # one at a time, six seconds each
```

| `LoadingScreen` | |
|---|---|
| `picture` | the bytes of a .jpg, or `""` |
| `ground` `ink` `accent` | the colours behind, of the mark and what is written, and of the star |
| `tips` | lines to read below the name |
| `mark` | whether Orion's mark is there |
| `draw` | a function that draws all of it instead, from a `Loading` and the `Screen`, and answers `true` |

`draw` gets how far it has come as `share`, from 0 to 1, and `open`, which goes from 0 to 1 as the game comes into sight.

## What it waits for

What [`pending`](../pending/README.md) is told of: shaders, what `soon` makes on another core, files of `stream` and `assets`, land of
`roam`, scenes that come in pieces, and light that goes from wall to wall in `render`. Then some forty pictures more, in which light and edges are gathered. Meanwhile the game
is drawn under the screen, stands still and is not heard. Something of your own that takes several pictures says `note_pending()`
in each of them until it is there.

What never comes keeps nobody out: after 20 seconds with nothing new, or 90 in all, the game begins and the log says so. What is
far away in a large world comes as one walks there, as always.

- **Another place in the same game**: call `load_again()` when it goes there. The screen comes back only if there is something to
  wait for. The menu's "Begin again", "New" and "Open" do it by themselves.
- **In a window** the screen is there before the game is made. While `prepare` works it stands still, so what is heavy is
  better made with [`soon`](../soon/README.md).
- **In a page** the same mark is there while the program is fetched, drawn by the page itself: `orionLoading` in
  `runtime/orion_screen.js`. This goes for every program with a window, also without `engine`. A page of your own has the colours in
  `--orion-ground`, `--orion-ink` and `--orion-accent`, and `data-loading="none"` on the canvas is without it.
- **A new version of the code**, while it is worked on, comes without it.

| | |
|---|---|
| what it looks like | `LoadingScreen` `orion_loading` |
| for who has no `engine` | `Loading` `new_loading` `loading_turn` `is_loading` `covers` `draw_loading` `loading_look` |
| going elsewhere | `load_again` |
