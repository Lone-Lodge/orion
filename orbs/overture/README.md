# overture

The menu that lies over the game itself. What one sees turns into strokes of a brush round the words, taken from the picture
as it is just then, and is itself again when one goes on. Nothing is loaded and nothing is left: one is in the game all the time.

**With [`engine`](../engine) there is nothing to do**: the menu of every game is this one. `ways_to_begin()` in the game are the ways
to begin a new one, see [Orion Engine](../../docs/ENGINE.md).

In a program of one's own that draws with [`render`](../render):

```orion
use overture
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
    print_line("{length(ask_words(edit words_ui, s, page))} done, and the picture is {o.open * 100} % paint")
```

- **`overture_turn(edit o, screen, is_open)`** in every picture: the strokes come from the words and the edges inwards, and go
  back the same way. With `whole: true` they take all of the picture, for a page that needs the room.
- **`overture_view`** is the page: a name, a line below it and what there is to choose. What is chosen has a leaf on each side.
  An `entry` that `is_small` stands at the foot, and one with `held` has to be held down.
- **`ask_words`** is `ask` in [`ui`](../ui) without a frame round what the keys have chosen. A page with settings on it uses
  `ask`, and `overture_theme(words_only: false)`.
- **`draw_overture(edit o, edit words_ui, screen)`** comes last, after `draw_scene`. With `draw_strokes` alone the picture is
  itself again while the menu is gone already.
- A game that is not drawn by `render` has no picture to paint with, and goes darker behind the words.

The letters are Itim by Cadson Demak, under the SIL Open Font License: `assets/Itim.OFL.txt`.

| | |
|---|---|
| the way there | `Overture` `new_overture` `overture_turn` |
| the words | `Entry` `entry` `overture_view` `ask_words` `is_chosen` `overture_theme` `dress_overture` |
| the strokes | `draw_overture` `draw_strokes` |
