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
  refused when the program is built. What it is now stands in `did.value` (slider, amount), `did.on`
  (toggle), `did.pick` (choice) and `did.written` (field).
- **`rest_of(ui, s)`** is the screen without what was meant for the menus, so nobody walks
  while there is a menu or shoots when a button is pressed. Use it for the rest of the game.
- **Everything finds its place.** Text breaks, rows go on below, and what is higher than the
  window scrolls. `size` in `Ui` makes it all larger, for the one who needs it.

| | |
|---|---|
| to choose in | `button` `card` (a button with anything in it) `toggle` `slider` `amount` `choice` `field` `tabs` `slot` |
| to look at | `title` `words` `bar` `ring` `image` `patch` `divider` |
| to place | `menu` `panel` `column` `row` `grid` `screen` `pinned` `over` `gap` `space` `pane` `popup` `layers` `stands` `long_list` |
| the same, a little different | `off` `tip` `tinted` `centred` `sized` `grow` `broad` `also` `drag` `drop_on` `pointed` |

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
back too. L1 and r1 turn tabs, page up and page down go through what scrolls.

## Games with much to keep in order

**Dragging.** `drag` says what a thing is, `drop_on` what a place says when something lands
on it, and `did.carried` is then what was dropped:

```orion
grid(6, loop i in 0 until 12: collect drop_on(drag(slot([picture_of(bag[i])]), item(i)), into(i)))
...
into(to) then: loop w in did.carried: move(edit g, w, to)
```

With a finger or a mouse one drags. With keys space picks up and puts down, on a pad west,
and escape or east puts it back. What scrolls follows when one carries to its edge. A place
that will not have it just now is `drop_on(..., when: false)`, and `carrying(ui)` tells what is
on its way.

**Windows in the game** are `pane("Harbour", [...], back: [shut])`: moved by the title, in
front when pressed, always within reach, and closed by a cross that says `back`. The title is
the name, so two may not have the same.

**The right button**: `also(card(...), orders(n))` says `orders(n)`. A finger that stays does
the same, north on a pad, or shift and enter. Answer with a `popup([...], close)` in the
`screen`; it stands where one pressed, and a press beside it says `close`.

**Long lists**: `long_list(ui, "people", 10000, (i: number) -> Part<Wish>: person_row(i))`
makes only the rows that are seen, so ten thousand cost as much as ten. `show_row(edit ui,
"people", 712)` scrolls to one.

**Numbers without ends**: `amount("x", at.x, move_x, step: 0.1)` is dragged sideways, or pressed
and written in; `did.value` either way.

**Maps and the like**: `pointed(image(...), map)` says where it was pressed in `did.place`, and
`layers(wide, tall, [...])` puts marks over it with `stands(x, y, part)`.

**A rectangle over the game**: `screen([...], sweeps: true)`, and `swept(ui)` tells from where to
where, in pixels, and when it is `done`. A press without dragging is one with no size.

**Text in a field** is marked with shift, by dragging or by pressing twice, and ctrl (cmd on a
Mac) with A, C, X and V does what it does everywhere, to and from other programs. On a telephone
the keyboard comes up when a field is touched.

**For an AI and for tests**, without a window or a card: `read_out(view)` is all that is
shown as text, a line each, and `press(view, "Sound", value: 0.3)` answers with the `Did`
the game would have got, or with what there is to press. `carry(view, "Oil", "into(4)")` drags.

**Colours and letters**: `night()` and `day_theme()` are records to change, `ui.theme =
Theme{..night(), accent: vec4(0.4, 0.8, 1, 1)}`. `with_fonts` takes other TrueType fonts; its
own have the letters of western Europe, and a sign they lack is shown as a box.

## Other languages

The words come from the orb [`language`](../language), and since a menu is made anew for every picture, all of it
changes language in the next one:

```orion
choose_language(edit g.lines, "ar")
g.ui.mirrored = goes_left(g.lines)
```

- **`add_letters(edit ui, font)`** gives one more font, for the signs that the others lack. `python tools/font_for.py`
  makes one with just the letters a game's lines use. Arabic letters join, and marks stand on theirs.
- **`ui.mirrored`** is for a language written from right to left: rows, sliders, scrolling and `pinned` change sides,
  and the arrow keys with them. What does not: pictures, icons, `layers`, and what stands `over` a place in the game.
  An icon that means *forward* is chosen by the game, with `ui.mirrored`.
- A line can hold both directions, as an English name in Hebrew, and a field can be written in either.
- Chinese and Japanese break between the signs, but not before a full stop. Thai needs U+200B between its words.

## How it is drawn

One draw for all of it, over what is there already. The outline of each letter lies on the
card as lines, and a pixel counts out exactly how much of it is inside, so letters are sharp
at every size and nothing is made anew when they grow. A menu over two panels,
237 letters and shapes, took at most a millisecond to ask and lay out on one core in the cloud.

## What it does not do

- Write on more than one line in a field.
- Change the size of a `pane` by its corner.
- Signs that change places or join in other ways than Arabic, as in Hindi and Khmer.

`tools/screen_test.sh` looks at what it draws, natively and in a page. `examples/menu` has
the menus of a whole game, and `examples/harbours` is a small strategy game with the rest.
