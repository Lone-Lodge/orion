# talents

Trees of what a figure can learn, written in a text file: experience, levels, points, and what each talent changes.

## In a game of components

`use gameplay`, and the trees are the `.talents` files beside the program. They are read again when they are saved while the game runs.

- Experience comes from what a quest, a talk or a rule gives under the name `experience`. `LevelReached` tells each new level.
- `Learn{name}` spends a point, and `ForgetTalents` gives all of them back.
- `learning.gives` is what the talents do with the numbers of the game.
- `level` and `talent.biting` are facts that quests, talks and rules can ask for.

## The file

```
growth warden:
    first = 100          # experience from level 1 to 2
    more = 60            # and so much more for each level after
    points = 1           # for each level
    most = 30

branch sword:
    says = "The blade"
    talent stance:
        says = "Warden's stance"
        at = (3, 0)      # its column, and how high up, 0 for the root
        known = true
    talent keen_edge:
        says = "Keen edge"
        gives = "+10 % harm"
        at = (1, 1)
        after = ["stance"]
        ranks = 3
        times = {"blows.harm": 1.1}
```

`times` and `adds` name numbers that only the game knows, and `opens` what cannot be used before. A name that is not there is told with its line.

## Try it without a window

```orion
use gameplay

define main() -> number:
    choose read_talents("growth all:\n    first = 100\n    points = 1\nbranch sword:\n    talent keen:\n        at = (0, 0)\n        times = \{\"harm\": 1.5\}\n"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit mine = new_talents()
            require add_experience(edit mine, book, 120) is 1
            require learn_talent(edit mine, book, "keen")
            require talents_give(mine, book).times["harm"] is 1.5
    0
```

`talent_tree` draws a branch and `talent_card` tells of one talent, for a page of your own. Orion Tech Demo has both on [its pages](../../games/darkwood/folio.or).
