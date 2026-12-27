# inventory

What somebody carries, wears, makes, finds, buys and sells. The things are a text; a bag is a
value that `save` keeps as it is. It shows nothing: `widgets` does.

```
# things.goods
goods oil:
    says = "Lamp oil"
    about = "Smells of whale and burns for long."
    icon = "drop"
    sort = "Supplies"
    stack = 5                       # as many as lie in one place; 1 if nothing is said
    weight = 1
    price = 6
goods sword:
    says = "Sword"
    worn = "hand"                   # where on the body it goes
    puts = ["armed"]                # the states of `ability` one is in while it is worn
    stats = {"Strike": 12}
    marks = ["iron"]                # words of your own, for your own questions
    rank = 2                        # how rare

recipe torch:
    needs = {"stick": 2, "rope": 1}
    makes = {"torch": 1}
    at = "fire"                     # where one has to be; leave it out for anywhere

find beach:
    always = {"stick": 1}
    chances = {"shell": 0.8, "coin": 0.4}       # each by itself
    one_of = {"oil": 1, "nothing": 3}           # one of these, by weight
    rolls = 1                                   # how many times `one_of` is asked
```

```orion
choose read_goods(embed "things.goods"):
    ok(book) then ...
    error(why) then ...             # "`torch` - there are no goods `stik`"

edit bag = new_bag(20, carries: 40)              # 20 places, 40 in weight; `only` limits what goes in
left = put_goods(edit bag, book, "oil", 3)       # how many had no room
```

| | |
|---|---|
| in and out | `put_goods`, `take_goods`, `put_stack` for one with things of its own (`Stack.own`: how worn it is), `count_goods`, `room_in_bag`, `bag_weight` |
| moved by hand | `move_stack` in a bag, `give_over` between two, `tidy_bag` |
| worn | `wear_stack`, `undress`, `worn_at`, `stats_worn` (all of them together), `states_worn` for `put_on` in `ability` |
| made | `recipes_with`, `lacks_for`, `make_goods`: all of it happens or none |
| found | `found_goods(book, "beach", seed)`: the same seed finds the same |
| bought | `buy_goods(buyer, seller, book, name)`: a shop is a bag with coins in it. `times` is what it costs more or less |
| all at once | `add_goods(edit bag, book, {"oil": -3, "coin": 5, "hero": 1})`: what is no goods comes back in `rest` |

- **Nothing is half done.** What there is no room or no coins for leaves both bags as they were.
- `add_goods` takes what a quest or a talk `adds`, and `rest` is what the game writes down itself.
- `goods_faults(book)` is for a book that has been put together in another way than `read_goods`.

`examples/errand` uses all of it.

## Windowless example

A bag has a fixed number of places. Additions return the number that did not fit;
removals return the number actually taken. Nonpositive counts leave the bag unchanged.

<!-- game-parts-example -->

```orion
use inventory

define main() -> number:
    choose read_goods("goods oil"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit bag = new_bag(1)
            _ = put_goods(edit bag, book, "oil", 2)
            print_line(take_goods(edit bag, "oil", 3))
    0
```
