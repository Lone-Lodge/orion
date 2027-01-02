# inventory

What somebody carries, wears, makes, finds, buys and sells. The things are a text; a bag is a
value that `save` keeps as it is. It shows nothing: `widgets` does.

## In a game of components

`use inventory`, and the things are the `.goods` files beside the program.

```
thing hero:
    carries = 12                # a bag with so many places
thing coin:
    pickup = {"coin": 1}        # goes into the bag of whoever has `carries` and comes near
thing chest:
    holds_goods = {"oil": 2}    # into the bag of whoever presses `use` beside it
    finds = "cellar"            # or a `find` of the file, once
    opens_with = "key"          # and nothing until that is in the bag: then `Locked` is heard
```

`PutGoods` `Make` `Buy` `Wear` `Undress` `OpenChest` are sent, `Got` `Worn` `NoRoom` are heard. What the player carries are facts by the names of the
goods, so a quest or a talk asks for them, and what they give goes into the bag. With `ability` a worn thing `puts` its states.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use inventory

define main() -> number:
    choose read_goods("goods oil:\n    stack = 2\n"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit b = new_bag(1)
            require put_goods(edit b, book, "oil", 3) is 1
            require take_goods(edit b, "oil", 5) is 2
    0
```

A direct insert fills what fits and returns the remainder. A direct removal returns the
number actually taken. Both treat nonpositive counts as zero. For an all-or-nothing
exchange use `add_goods` and check `.done`. Negative entries there mean removals.
For `move_stack` and `give_over`, zero means the whole stack. Negative counts fail.

## In a game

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

goods stick
goods rope
goods torch
goods shell
goods coin

recipe make_torch:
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
    error(why) then ...             # "`make_torch` - there are no goods `stik`"

edit bag = new_bag(20, carries: 40)              # 20 places, 40 in weight; `only` limits what goes in
left = put_goods(edit bag, book, "oil", 3)       # how many had no room
```

| | |
|---|---|
| in and out | `put_goods`, `take_goods`, `put_stack` for one with things of its own (`Stack.own`: how worn it is), `count_goods`, `room_in_bag`, `bag_weight` |
| moved by hand | `move_stack` in a bag, `give_over` between two, `tidy_bag` |
| worn | `wear_stack`, `undress`, `worn_in_place`, `stats_worn` (all of them together), `states_worn` for `put_on` in `ability` |
| made | `recipes_with`, `lacks_for`, `make_goods`: all of it happens or none |
| found | `found_goods(book, "beach", seed)`: the same seed finds the same |
| bought | `buy_goods(buyer, seller, book, name)`: a shop is a bag with coins in it. `times` is what it costs more or less |
| all at once | `add_goods(edit bag, book, {"oil": -3, "coin": 5, "hero": 1})`: what is no goods comes back in `rest` |

- A failed purchase leaves both bags unchanged.
- `add_goods` takes what a quest or a talk `adds`, and `rest` is what the game writes down itself.
- `goods_faults(book)` is for a book that has been put together in another way than `read_goods`.
