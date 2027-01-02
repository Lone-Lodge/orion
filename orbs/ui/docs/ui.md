# ui

Menus, buttons and what stands on the screen in a game: for mouse, finger, keys and pads,
in a window and in a page.

## In a game

What is on the screen is said in files of its own, in the folder `ui` beside the game, as the world is in `scenes`:

```
# ui/purse.ui
title purse:
    at = top
    hidden = purse.coins is 0
    says = purse.coins

panel shop:
    at = right
    hidden = not shop.is_open
    words:
        says = "You have {purse.coins} coins"
    row:
        each = item in shop.items
        words:
            says = item.name
        button:
            says = "Buy for {item.price}"
            sends = Bought{what: item.name}
            off = item.price > purse.coins
    button:
        says = "Close"
        sends = ShopLeft
```

That is all of it. No system shows it, no code asks what was pressed, and the file is named nowhere: it is in the game by lying
there. Save it while the game runs under `orbit run`: another text, size, edge, tone or colour is seen at once,
and all else some seconds later, with the game where it was.

- **What it can read** is every `singleton` by its name in small letters (`singleton Purse` is `purse`), `now`, `view` (`view.wide`), and the
  things of the world: `all(coin, at)` are those that have both. Functions and values of the game too, a function when it is `public`.
- **What was done is an event.** `sends = Bought{what: "axe"}` sends it, and a system hears it: `system bought(it: Bought, edit purse: Purse)`.
  What a slider, a toggle, a choice or a field says comes along in the event's `value`, `on`, `pick` or `written`:
  `event Louder: value: f32 = 0`.
- **It costs what has changed.** Each part that stands outermost is laid out and painted again only when something in it is another than
  before, so a shop that nobody touches costs next to nothing, however much there is in it.
- **What is wrong is told when it is built**, with its file and line: a part or a field there is none of, an event nobody has declared, a value of the wrong type.
- **`ui/shop.ui` belongs to `shop.or`**, when there is one: without `use shop` neither is in the game, and `enable(edit g, "shop", false)` rests both.

A part is a line with what it is, and a name if it needs one. What it has stands under it, four spaces in, and then the parts that are in it.

| | what it needs, and what else it has |
|---|---|
| `title` `words` | `says`, a text or anything that can be one |
| `spelled` | `says` letter by letter, `speed` |
| `hint` | what one can do now: `action` and `says`; `stays` |
| `icon` | `picture`, the name of an icon |
| `image` | `picture = "shield.png"`, a .png or .jpg that lies in `ui`. With `wide` or `tall` the other follows, with neither it is as large as the file |
| `button` | `says` `sends`, `main = true` for the one that matters most |
| `toggle` `tick_box` | `says` `on` `sends` |
| `slider` `amount` `stepper` | `value` `sends`, `says` `low` `high` `step`, and for a slider `shows`, what it says instead of the number |
| `choice` `dropdown` | `options` `pick` `sends`, `says` |
| `radio` `tabs` | `options` `pick` `sends` |
| `field` `long_field` `date_field` | `written` `sends`, `says`, and for the first two `most` letters and a `hint`, for the second `rows` |
| `bar` `ring` | `value` from 0 to 1, `says` |
| `spinner` `divider` `space` `gap` `patch` `trace` | nothing |
| `panel` `slot` | a box with parts in it |
| `column` `row` `grid` `tiles` `side_by_side` | parts in order: `gap`, `across` for a grid, `least` for the last two |
| `list` | a name, and one part with an `each`: a list that scrolls, `tall` with rows of `row_tall`. Only the rows that are seen are made, so there may be ten thousand |
| `card` | `sends`: a button with parts in it, `on` when it is the chosen one |
| `foldout` | `says`, parts that are seen when it is opened, `open` |
| `pane` | `says` `back`: a window to move about, and the event of its cross. `tall` `resizes` |
| `menu` `popup` | in front of the rest: `back` is the event of escape, `dim` how dark it is behind a menu |
| `region` | `tall`, `x` `y`: a surface with a place of its own |
| `parts` | `from`, a `list of Part<Event>` out of a `public` function: for what there is no word for here |

| every part can have | |
|---|---|
| `hidden` | it is not there while this is so |
| `each = item in bag.items` | one for each, `where` some of them. `each = i, item in ...` counts too, `each = i in 0 until 3` only counts |
| `at` | for what stands outermost: where on the screen, `top_left` `top` `top_right` `left` `centre` `right` `bottom_left` `bottom` `bottom_right`, with `margin` to the edge |
| `over` `above` `stays` | for what stands outermost, instead of `at`: it hangs over a thing in the world, `above` metres up, at the size words have. With `stays` it stands at the edge of the picture while the thing is outside it |
| `takes` | for what stands outermost: `mouse`, which is then free to point with and does not go to the game, or `all`, so that the keys do not either. Escape is its `back`. On a pad both take all. It is given back when the part is gone. A `menu` always takes all |
| `wide` `size` `grow` | how much room it takes |
| `tone` | `quiet` `accent` `good` `bad` `warning`, colours of the theme. `colour` is one of your own |
| `small` `centred` `off` | `true`, or what decides it |
| `tip` | what is said when one points at it (not for what one writes in) |
| `arrives` | it comes and goes softly; it needs a name |

| and some | |
|---|---|
| `bold` | `title` `words` `spelled` |
| `align` | `panel` `column` `row`: where what is in it stands |
| `action` | `button` `card` `slot`: it is pressed with what does that action, and shows it |
| `key` `pad` `hold` | `button` `card` `slot`: the key and the button of a pad that press it, and for how many seconds |
| `drags` | the same: it can be dragged, and this is what is dragged, as `drags = item.name`. With keys and a pad it is picked up and put down |
| `drops` | the same, and `panel`: the event of what is dropped there. It has a `dragged: text` that says what it was |
| `also_sends` | the same: the event of the right button |
| `badge` `rank` `left` | the same: a number at its corner, how rare it is, and how much is left until it can be used again |

**A bag** whose things are dragged to a belt, where `event PutOn: slot: number, dragged: text = ""` tells what came where:

```
list bag:
    at = left
    tall = 300
    button:
        each = item in bag.items
        says = item.name
        sends = Used{what: item.name}
        drags = item.name

row belt:
    at = bottom
    slot:
        each = i, name in belt.names
        drops = PutOn{slot: i}
        words:
            says = name
```

**A sign over a thing** is a part with `over`, one for each thing with `each`, in 3D and in the plane:

```
panel goal:
    each = it in all(goal, at)
    over = it.at
    above = 2.4
    stays = true
    words:
        says = "The ring"
```

**On a large screen** a game's words are larger by themselves, so that they look alike on 1600x900 and on 4K (`fit_of`). The player's own
"Size of words" comes on top of it.

**Sounds** come by themselves in a game of the engine: pointing, pressing, sliding, opening and shutting, from the orb [`buttons`](buttons.md).
What a game does in its own way it says with `hear_in_ui("press")`, and `heard_in_ui()` is what there is to be heard since the last time.

**What one can do now** is a `hint`, and all of them look the same in every game. They stand outermost, in whichever file knows of it, and come
together in one row at the bottom of the screen. Say with `hidden` when it cannot be done. A hint goes away when it has been there for 12
seconds, and comes back when it can be done anew; one that `stays` is there all the while. While a page takes the keys there are none.

```
hint:
    action = "mounts"
    says = "Get off"
    hidden = afoot.goes
```

**What one presses** is said by the name of the action, and not by a key: `[jump]` in the text of `words` is the key that jumps, drawn as
it looks on the keyboard, the mouse or the pad, whichever is in use, and the one that was chosen in the menu. `[go]` is all four ways,
`[sideways]` left and right. With fingers there is none, and in a game that says `touch = true` a prompt, `[talk] Talk`, is itself what one presses:
`key_button("Talk", "e")` is such a button, and `rest_of` gives the game its key. `action = "jump"` on a `button`, `card` or `slot` has it pressed with that key too:

```
panel how:
    at = bottom
    words:
        says = "[go] walk     [jump] jump     hold [feed] to light a beacon"
```

Every menu hears `[menu choose]`, `[menu back]` and, on a pad, `[menu tabs]`. `key_hints(ui, [("menu choose", "Choose"), ("menu back", "Back")])` is
the line for the foot of a menu that says so: what has no key on what the person has in their hands is left out.

**A template** is a part to use again, in all the files of `ui`. What is said where it is used goes before what the template says:

```
template buys like button:
    small = true
    tone = good

panel shop:
    buys:
        says = "Axe"
        sends = Bought{what: "axe"}
```

The tests of a game read the screen without a window: `read_out(screen(every_part(g.now.game)))` is all the words on it, and
[`ten_coins`](../../examples/ten_coins), [`greenhouse`](../../examples/greenhouse) and [`showcase`](../../examples/showcase) are games with a `ui`.

## The parts as functions

What stands in a `.ui` file is made of functions with the same names, and there are more of them than there are words above. A game calls them for
`parts`, and in a system `-> list of Part`. A program or a tool that has a `main` and no engine makes all of its view of them:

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

Here `screen_after` from `window` feeds it events without opening a window. With no focus, the first arrow or enter selects a control, and
the next enter presses it. In a window the program asks once in every picture, and draws:

```orion
loop did in ask(edit g.ui, s, start(g)):
    choose did.what:
        play then:
            g.playing = true
        volume then:
            g.volume = did.value
draw_world(g, rest_of(g.ui, s))
draw_ui(edit g.ui, s)
```

- **A view is a value**, made from what the program knows. There is nothing to open, close or keep in step: what is not in the
  value is not on the screen.
- **What the person did comes back as your own words.** `ask` answers with a list of `Did`,
  and `did.what` is what you gave the button, `buy(3)` too. A word that `choose` forgets is
  refused when the program is built. What it is now stands in `did.value` (slider, amount), `did.on`
  (toggle, tick box), `did.pick` (choice, dropdown, radio), `did.written` (field, day, colour) and `did.place`
  (`slider_between`: x the lower, y the higher).
- **`ask_kept(edit kept, edit ui, s, view)`** answers the same and draws the same, and lays out and paints only what is another than in the
  picture before. `kept` is a `Kept<Wish>` from `new_kept()` that the program holds on to. It is what the engine uses, and what a large view needs.
- **`rest_of(ui, s)`** is the screen without what was meant for the menus, so nobody walks
  while there is a menu or shoots when a button is pressed. Use it for the rest of the game.
- **A window beside the first** (`window_beside` in [`window`](../../window/docs/window.md)) has its part of the same view, as far to the right as its
  `from` says. `tell_beside(edit ui, places)` before `ask`, so that menus open in it, and `draw_ui_beside(edit ui, s, from)` onto a picture for it.
- **Everything finds its place.** Text breaks, rows go on below, and what is higher than the
  window scrolls. `size` in `Ui` makes it all larger, for the one who needs it.

| | |
|---|---|
| to choose in | `button` `card` (a button with anything in it) `prompt` `toggle` `tick_box` `radio` `choice` `dropdown` `pick_several` `tabs` `slot` `word_link` |
| to set | `slider` `slider_between` `amount` `stepper` `date_field` `colour_field` |
| to write in | `field` `long_field` `code_field`, made more of with `hinted` `secret_field` `locked_field` `field_fault` `on_enter` `on_escape` |
| that open | `menu_button` `opens_menu` `menu_bar` `foldout` `popup` `toast` |
| to look at | `title` `words` `flowing` `code_page` `copyable` `spelled` `icon` `bar` `ring` `spinner` `image` `patch` `trace` `divider` |
| to place | `menu` `panel` `column` `row` `grid` `tiles` `side_by_side` `split_view` `sideways` `padded` `in_shape` `screen` `pinned` `over` `gap` `space` `pane` `popup` `round_menu` `layers` `stands` `long_list` `branch` `region` |
| the same, a little different | `off` `tip` `aligned` `spread_out` `in_bold` `right_sided` `cut_after` `toned` `tinted` `over_picture` `small` `centred` `sized` `grow` `broad` `also` `drag` `drop_on` `drop_beside` `ready_to_write` `pointed` `keyed` `hold_for` `when_read` `ranked` `badged` `recharging` `arriving` `quiet` `circular` `starred` `shows` |

The orb [`controls`](controls.md) has what programs and tools need made out of these: tables that sort, trees,
pages, dialogs, notes. The orb `ui` has what most games need made out of these: a bag, a talk, meters, tasks,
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

**Maps and the like**: `pointed(image(...), map)` says where it was pressed in `did.place` and `did.on` when the press began, with `turns: true` the wheel in `did.value` too, and
`layers(wide, tall, [...])` puts marks over it with `stands(x, y, part)`. An `image` with a `corner` of half its width is round.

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
together as a constellation, `starred` lights the star of one, `quiet` is a button that is seen when it is pointed at, `circular` a round one, `region`
a surface with a place of its own, and `icon` has `"=star"`, `"=undo"`, `"=pause"`, `"=go"`, `"=step"`, `"=back"`, `"=pin"`,
`"=compare"`, `"=cross"`, `"=tick"`, `"=more"`, `"=less"`, `"=stop"`, `"=camera"`, `"=fog"`, `"=held"`, `"=free"`, `"=sun"` and `"=compass"` from the start. Parts whose words are of different types stand in
one view with `heard_as`; the orb [`editor`](../../editor/docs/editor.md) is made so.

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

The words come from the orb [`language`](../../language), and since the view is made of what the game knows, all of it
changes language in the next picture:

```orion
choose_language(edit g.lines, "ar")
g.ui.mirrored = goes_left(g.lines)
```

- **`give_font(name, font)`** gives a font to every `Ui` there is, also the menu and hints that the engine makes. In a game of the engine the files in
  `fonts/` are given by themselves, by the names they have. A sign that such a font lacks is from the orb's own.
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
at every size and nothing is made anew when they grow.

What stands outermost in a view, the parts of a `screen`, is kept from one picture to the next. On one core in the cloud a
view of 448 parts took 1.5 ms to lay out and paint, 0.15 ms when nothing in it changed and 0.3 ms when one of its panels did.
So let what changes all the time, a clock or a bar, stand in a panel of its own beside the large ones.

## What it does not do

- Slanted letters: no font of the orb's own has them.
- Tell a screen reader what it shows. `read_out` has the words for it, but nobody hands them on.
- Signs that change places or join in other ways than Arabic, as in Hindi and Khmer.

## For tools

`watch_parts(true)` keeps every part with its box, and `parts_seen()` answers with them. `try_part` shows one with other text, letters or
room without a word being changed in the program, and `put_parts_back()` ends that. [`devtools`](../../profiling/docs/devtools.md), F12 in
every program, is made of these.

A program under `orbit run` knows where each part of a `.ui` file is said. After `watch_told(true)`, `told_parts()` is the view of the last
picture, and `told_part_at(parts, x, y)` the innermost part under a point, with its box and in `told` its file, line and kind. `edge_at` is the
edge a thing is let go at. What it has and how it is written there is in [`ui_live`](ui_live.md).

`tools/screen_test.sh` looks at what it draws, natively and in a page.
