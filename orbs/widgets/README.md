# widgets

What most games show, ready made from the parts of `ui`. Each is a function from the game's own
data to a `Part`: change the data and the screen follows. None of them knows the rules of a game,
a colour, or a word in any language.

```orion
menu([
    title("Bag"),
    row([
        grow(bag(g.things, g.chosen, (i: number) -> Wish: take(i), (i: number) -> Wish: put_in(i)), least: 230),
        item_card(g.things[g.chosen], worn: some(g.sword), below: [button("Sell", sell)])
    ])
], back: [close])
```

| | |
|---|---|
| things | `Item` `Stat`, `bag` (places to drag between, as many beside each other as there is room for), `item_card` (compares with what is worn), `item_row`, `stat_row`, `item_slot`, `empty_slot` |
| while one plays | `meter`, `ability_slot` (key and a clock until it is ready), `boss_bar`, `nameplate`, `compass`, `task_list`, `notices`, `banner` |
| talk | `talk` (letter by letter, answers below), `subtitle`, `sure` (asks before what cannot be undone, and may have to be held) |
| settings | `settings_form` makes a menu of a list of `Setting`, and `setting_after` gives the one that was changed. `a_key` shows a key to choose anew: see [`steer`](../steer) |

Icons go by the names given to `add_icons`. `examples/looks` uses nearly all of them, in four looks. What is in a bag, a task or
a talk comes from [`inventory`](../inventory), [`quest`](../quest) and [`dialogue`](../dialogue), or from the game itself: `examples/errand`.

## Windowless example

The bag takes a list of `maybe Item` values. Use `none` for an empty place.

<!-- game-parts-example -->

```orion
use widgets
use ui

type Wish: take(number), put_in(number)

define main() -> number:
    things: list of maybe Item = [none, none]
    view = menu([bag(things, 0, (i: number) -> Wish: take(i), (i: number) -> Wish: put_in(i))])
    print_line(read_out(view))
    0
```
