# ui

Menus, buttons and what stands on the screen in a game: for mouse, finger, keys and pads,
in a window and in a page.

```orion
type Wish: play, volume, name, quit

define start(g: Game) -> Part<Wish>:
    menu([
        title("Island"),
        button("Play", play, main: true),
        slider("Sound", g.volume, volume),
        field("Name", g.name, name),
        button("Quit", quit)
    ])

define frame(it: Game, s: Screen) -> Game:
    edit g = it
    loop did in ask(edit g.ui, s, start(g)):
        choose did.what:
            play then:
                g.playing = true
            volume then:
                g.volume = did.value
            name then:
                g.name = did.written
            quit then:
                window_close()
    draw_world(g, rest_of(g.ui, s))
    draw_ui(edit g.ui, s)
    g
```

- **A menu is a value**, made anew for every picture from what the game knows. There is
  nothing to open, close or keep in step: what is not in the value is not on the screen.
- **What the person did comes back as your own words.** `ask` answers with a list of `Did`,
  and `did.what` is what you gave the button, `buy(3)` too. A word that `choose` forgets is
  refused when the program is built. What it is now stands in `did.value` (slider), `did.on`
  (toggle), `did.pick` (choice) and `did.written` (field).
- **`rest_of(ui, s)`** is the screen without what was meant for the menus, so nobody walks
  while there is a menu or shoots when a button is pressed. Use it for the rest of the game.
- **Everything finds its place.** Text breaks, rows go on below, and what is higher than the
  window scrolls. `size` in `Ui` makes it all larger, for the one who needs it.

| | |
|---|---|
| to choose in | `button` `card` (a button with anything in it) `toggle` `slider` `choice` `field` |
| to look at | `title` `words` `bar` `ring` `image` `divider` |
| to place | `menu` `panel` `column` `row` `grid` `screen` `pinned` `over` `gap` `space` |
| the same, a little different | `off` `tip` `tinted` `centred` `sized` `grow` |

**`menu` or `panel`?** A menu lies in front of all before it, dims it, and takes the keys and
the pad. A panel is a box to have there while one plays, for mouse and finger. Several things
go in a `screen`, and `screen([...], keys: true)` lets keys and pad steer in it without a menu,
for a game that does not use them itself:

```orion
screen([
    pinned(top_left, panel([bar(g.health, "Health")])),
    over(at.x, at.y, words("Fox")),
    menu([words("Really?"), button("Yes", quit), button("No", stay)], back: [stay])
])
```

**Keys**: arrows or tab move, enter or space press, left and right change a slider or a
choice, escape says what `back` holds. On a pad the ways, south and east do the same, and start goes
back too.

**For an AI and for tests**, without a window or a card: `read_out(view)` is all that is
shown as text, a line each, and `press(view, "Sound", value: 0.3)` answers with the `Did`
the game would have got, or with what there is to press.

**Colours and letters**: `night()` and `day_theme()` are records to change, `ui.theme =
Theme{..night(), accent: vec4(0.4, 0.8, 1, 1)}`. `with_fonts` takes other TrueType fonts; its
own have the letters of western Europe, and a sign they lack is shown as a box.

## How it is drawn

One draw for all of it, over what is there already. The outline of each letter lies on the
card as lines, and a pixel counts out exactly how much of it is inside, so letters are sharp
at every size and nothing is made anew when they grow. A menu over two panels,
237 letters and shapes, took at most a millisecond to ask and lay out on one core in the cloud.

## What it does not do

- Drag a thing from one place to another, mark or copy text in a field.
- Bring up a telephone's keyboard for a field.
- Text from right to left, and signs that join, as in Arabic.

`tools/screen_test.sh` looks at what it draws, natively and in a page. `examples/menu` has
the menus of a whole game.
