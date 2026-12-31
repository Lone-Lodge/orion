# overture

The menu that lies over the game itself. What one sees goes soft and nearly black behind the words, with a few faint
stars, and is itself again when one goes on. Nothing is loaded and nothing is left: one is in the game all the time.

**With [`engine`](../../engine/docs/engine.md) there is nothing to do**: the menu of every game is this one. `ways_to_begin()` in the game are the ways
to begin a new one, see [Orion Engine](../../../docs/ENGINE.md). `first = "menu"` in `game.config` shows it before the game, while the world is
made ready: see [`loading`](loading.md).

In a program of one's own that draws with [`render`](../../render/docs/render.md):

```orion
use ui
use window

type Wish: go_on, begin(text)

define main():
    s = Screen{width: 1280, height: 720, scale: 1, time: 0, step: 1, events: [], down: [], mouse_x: 0, mouse_y: 0}
    edit o = new_overture()
    edit words_ui = new_ui(theme: overture_theme())
    dress_overture(edit words_ui)
    overture_turn(edit o, s, true)
    page = overture_view(o, words_ui, s, "New", "your game is saved", [entry("Winter", begin("Winter")), entry("Back", go_on)], [go_on])
    print_line("{length(ask_words(edit words_ui, s, page))} done, and the picture is {o.open * 100} % dark")
```

- **`overture_turn(edit o, screen, is_open)`** in every picture: it grows dark behind the words, and light again. Beside them
  one sees into the game. With `whole: true` all of the picture is dark, for a page that needs the room.
- **`overture_view`** is the page: a name, a line below it and what there is to choose. What is chosen has a leaf on each side, and `keys` are told at the foot.
  An `entry` that `is_small` stands at the foot, and one with `held` has to be held down.
- **`ask_words`** is `ask` in [`ui`](ui.md) without a frame round what the keys have chosen. A page with settings on it uses
  `ask`, and `overture_theme(words_only: false)`.
- **`draw_overture(edit o, edit words_ui, screen)`** comes last, after `draw_scene`. With `draw_dusk` alone the picture is
  itself again while the menu is gone already.
- A game that is not drawn by `render` has no picture to make soft, and goes darker behind the words.

The letters are Itim by Cadson Demak, under the SIL Open Font License: `assets/Itim.OFL.txt`.

| | |
|---|---|
| the way there | `Overture` `new_overture` `overture_turn` |
| the words | `Entry` `entry` `overture_view` `ask_words` `is_chosen` `overture_theme` `dress_overture` |
| what is behind them | `draw_overture` `draw_dusk` |
