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
| settings | `settings_view` makes a page of a list of `Setting`: the categories as tabs at the top, the headings of the one that is open to the left, what is told of the one that is pointed at, a mark at those that are changed and a way back to how it usually is. `settings_search` is the place to search, for the line with the name of the page. `settings_moved` says where one is after what was done, `setting_after` what the setting became, and `held_written` and `held_read` keep it. [`engine`](../../engine/docs/engine.md) does all this for its games |

Icons go by the names given to `add_icons`. What is in a bag, a task or
a talk comes from [`inventory`](../../gameplay/docs/inventory.md), [`quest`](../../gameplay/docs/quest.md) and [`dialogue`](../../gameplay/docs/dialogue.md), or from the game itself.
