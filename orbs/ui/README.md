# ui

Menus, buttons and what stands on the screen in a game: for mouse, finger, keys and pads,
in a window and in a page.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use ui
use window

type Wish: play, quit

define main() -> number:
    edit u = new_ui()
    s = Screen{width: 800, height: 600, scale: 1, time: 0, step: 0.1, events: [], down: [], mouse_x: 0, mouse_y: 0}
    view: Part<Wish> = menu([button("Play", play), button("Quit", quit)])
    enter = Event{what: "key_down", key: "enter", x: 0, y: 0}
    hits = ask(edit u, screen_after(s, [Event{..enter, key: "down"}, enter]), view)
    require length(hits) is 1 and hits[0].what is play
    0
```

Use `screen_after` from `window` to feed events without opening a window. With no focus, the first arrow or Enter selects a control. The next Enter activates it. A button
returns its wish in `did.what`. Use `cut_short(u)` after `ask` to check the layout.

## In a game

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
  (toggle, tick box), `did.pick` (choice, dropdown, radio), `did.written` (field, day, colour) and `did.place`
  (`slider_between`: x the lower, y the higher).
- **`rest_of(ui, s)`** is the screen without what was meant for the menus, so nobody walks
  while there is a menu or shoots when a button is pressed. Use it for the rest of the game.
- **Everything finds its place.** Text breaks, rows go on below, and what is higher than the
  window scrolls. `size` in `Ui` makes it all larger, for the one who needs it.

| | |
|---|---|
| to choose in | `button` `card` (a button with anything in it) `prompt` `toggle` `tick_box` `radio` `choice` `dropdown` `pick_several` `tabs` `slot` `word_link` |
| to set | `slider` `slider_between` `amount` `stepper` `date_field` `colour_field` |
| to write in | `field` `long_field`, made more of with `hinted` `secret_field` `locked_field` `field_fault` `on_enter` |
| that open | `menu_button` `opens_menu` `menu_bar` `foldout` `popup` `toast` |
| to look at | `title` `words` `flowing` `copyable` `spelled` `icon` `bar` `ring` `spinner` `image` `patch` `divider` |
| to place | `menu` `panel` `column` `row` `grid` `tiles` `side_by_side` `split_view` `sideways` `padded` `in_shape` `screen` `pinned` `over` `gap` `space` `pane` `popup` `round_menu` `layers` `stands` `long_list` `branch` `region` |
| the same, a little different | `off` `tip` `aligned` `spread_out` `in_bold` `right_sided` `cut_after` `toned` `tinted` `over_picture` `small` `centred` `sized` `grow` `broad` `also` `drag` `drop_on` `drop_beside` `ready_to_write` `pointed` `keyed` `hold_for` `when_read` `ranked` `badged` `recharging` `arriving` `quiet` `starred` `shows` |

The orb [`controls`](../controls/README.md) has what programs and tools need made out of these: tables that sort, trees,
pages, dialogs, notes. The orb `widgets` has what most games need made out of these: a bag, a talk, meters, tasks,
a settings menu.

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

## To write and choose in

**Fields.** `long_field("Story", g.story, wrote, rows: 6)` has as many lines as are written, and scrolls. In every field ctrl
and Z goes back, ctrl and the arrows go by words, two presses mark a word and three all of it. What is said of a field is put
around it, the fault outermost: `field_fault(hinted(secret_field(field("Password", g.password, wrote)), "8 letters or more"), why)`.

**What opens** remembers by itself that it is open, and shuts at a press beside it or escape:

```orion
dropdown("Engine", engines, g.engine, chose)                  # did.pick; write to find among many
pick_several("Wanted", places, g.wanted, wants)               # did.pick is which, did.on whether it is chosen now
date_field("Day", "2026-12-28", day)                          # did.written
colour_field("Colour", g.colour, paint)                       # colour_from(did.written, g.colour)
menu_bar([menu_button("File", [keyed(button("Save", save), "ctrl s"), menu_button("Open latest", latest)])])
```

`toast(edit ui, "Saved")` says something at the bottom of the window for a moment.

**Room.** `split_view("tools", list, picture, at: 0.3)` has an edge between the two that is dragged, `sideways("strip", row([...]))`
scrolls to the side, `foldout("More", [...])` hides what is seldom needed. `aligned(row([...]), right)` and `spread_out(row([...]))`
say where things stand in a row or a column.

`orbit run tests/page/parts.or` shows every part.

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
on its way. For a list that is put in order by hand, `drop_beside(drop_on(drag(row, item(i)), into(i)))` shows a line where it would
land, and `dropped_at(did)` is -1 before it, 0 in it and 1 after it.

**Windows in the game** are `pane("Harbour", [...], back: [shut])`: moved by the title, in
front when pressed, always within reach, and closed by a cross that says `back`. The title is
the name, so two may not have the same. With `resizes: true` its corner is pulled.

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

## How it looks

All of the look is one `Theme`: colours, corners, frame, surface, shadow, room, letters and how
things move. No part has a colour or a size of its own, so another theme is another game. It
can lie in a file beside the program, and the compiler checks it:

```orion
edit ui = new_ui(theme: embed "stone.theme" as Theme)
add_font(edit ui, "cinzel", load_font_blob(embed "cinzel.ttf"))   # titles = "cinzel"
add_icons(edit ui, embed "game.icons" as Icons)                   # icon("sword")
```

`night()` and `day_theme()` are themes to begin from: `Theme{..night(), accent: vec4(0.4, 0.8, 1, 1)}`.

**Tools have a look of their own**, `tool_theme()`, and `for_finger(tool_theme())` where they are touched: grey surfaces, and
thin controls with nothing behind them (`controls: thin_controls` in any theme). `branch(head, inside)` draws what belongs
together as a constellation, `starred` lights the star of one, `quiet` is a button that is seen when it is pointed at, `region`
a surface with a place of its own, and `icon` has `"=star"`, `"=undo"`, `"=pause"`, `"=go"`, `"=step"`, `"=back"`, `"=pin"`,
`"=compare"`, `"=cross"`, `"=tick"`, `"=more"`, `"=less"`, `"=stop"`, `"=camera"`, `"=fog"`, `"=held"`, `"=free"`, `"=sun"` and `"=compass"` from the start. Parts whose words are of different types stand in
one view with `heard_as`; the orb [`editor`](../editor/README.md) is made so.

| | |
|---|---|
| colours | `panel` `control` `track` `ink` `faint` `accent` `on_accent` `good` `bad` `warning` `veil` `ranks`; `_low` is the same at its lower edge |
| shape | `corners` rounded, sliced or notched, `corner` `control_corner` `line`, `frame` plain, double, bracket or lip |
| surface | `finish` smooth_finish, stone_finish, paper_finish or line_finish (as a screen), and `finish_much`; `shadow` `glow` |
| room | `gap` `pad` `control_high` `bar_high` `parts` (a bar in so many pieces) |
| letters | `letters` `titles` `text_size` `title_size` `small_size` `spread` `capitals` `centred_titles` |
| movement | `arrival` appears, rises, slides, unfolds or pops, `quick` and `bounce` |

- **Say what a colour means**: `toned(words("-9"), bad_tint)` follows the theme, `tinted` with a
  colour of your own does not.
- **`theme_faults(theme)`** lists what cannot be read: text with too little contrast, controls too small for a finger.
- **What the player decides**: `ui.size` makes all of it larger, `ui.calm` takes the movement
  away, `ui.margin` keeps it from the edges of a television, and `clearer(theme)` is the same
  look with stronger colours and no patterns.
- The fonts that come with it have the letters of western Europe. A sign that a font lacks is
  shown as a box.

## It makes room by itself

Nothing is given a place in pixels. A button that is too long goes on below, a name stands over
its control when they have no room side by side, `tiles(68, ...)` puts as many beside each other
as there is room for, and `side_by_side(200, ...)` becomes a column on a telephone. `cut_short(ui)`
lists what had no room all the same: ask it in a test with every language and a narrow window.

`arriving(part, name, later: 0.1)` lets a part come and go as the theme moves, and glide to its
new place when the list it is in changes order.

## Keys on the screen

`keyed(card(...), "1", "west")` is pressed with that key or that button of a pad, and shows the
one of what the player has in their hands, or none with a finger. `hands_on(ui)` tells which.
`hold_for(button(...), 0.8)` has to be held, for what cannot be undone.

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

- Slanted letters: no font of the orb's own has them.
- Tell a screen reader what it shows. `read_out` has the words for it, but nobody hands them on.
- Signs that change places or join in other ways than Arabic, as in Hindi and Khmer.

## For tools

`watch_parts(true)` keeps every part with its box, and `parts_seen()` answers with them. `try_part` shows one with other text, letters or
room without a word being changed in the program, and `put_parts_back()` ends that. [`devtools`](../devtools/README.md), F12 in
every program, is made of these.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
