# quest

What somebody has set out to do. A quest asks the game for numbers by name, and follows them:
nobody has to tell it that something happened.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use quest

define main() -> number:
    choose read_quests("quest lamp:\n    goal fuel:\n        of = \"oil\"\n"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit q = new_quests()
            require begin_quest(edit q, book, "lamp")
            _ = follow_quests(edit q, book, (n: text) -> number: if n is "oil" then 1 else 0)
            require quest_fact(q, "lamp.done") is 1
    0
```

A quest without conditions starts with `begin_quest`. Call `follow_quests` after the
facts change and apply rewards from its news once. A goal with `fresh` starts counting
when it opens. Other goals can use facts that already hold.

## In a game

```
# island.quests
quest lighthouse:
    says = "The dark lighthouse"
    about = "It has been dark for three nights."
    needs = {"promised": 1}         # begins by itself when this is so; `lacks` is the other way
    fails = {"rut.dead": 1}         # and is lost when this is
    within = 600                    # or when so many seconds have gone
    adds = {"coin": 25}             # what the game gives when it is done
    goal oil:
        says = "Get lamp oil"
        of = "oil"                  # what the game is asked for
        count = 3
        holds = true                # it is lost again if they are not there any more
    goal wolves:
        says = "Chase the wolves"
        of = "wolf"
        count = 2
        fresh = true                # counts from when this goal opens
    goal feed:
        says = "Or feed them"
        of = "wolf fed"
        instead_of = ["wolves"]     # one or the other
    goal light:
        says = "Light the lamp"
        of = "lit"
        after = ["oil", "wolves"]   # is not told before those are reached
```

`spare = true` is for a goal the quest can be done without, and `again = true` for a quest that
can be taken more than once. One with neither `needs` nor `lacks` waits for `begin_quest`.

```orion
loop n in follow_quests(edit g.quests, book, (name: text) -> number: known(g, name), s.step):
    choose n.what:
        quest_begins then ...
        goal_reached then ...
        goal_lost then ...
        quest_done then give(edit g, n.adds)
        quest_failed then ...

loop name in quests_now(g.quests):                      # newest first
    goals_now(g.quests, book, name, knows)              # says, count, all, met
```

- **What has been done is a fact too.** `quest_fact(quests, "lighthouse.done", other)` answers for
  `.begun`, `.done`, `.failed` and each goal, `lighthouse.oil`, so quests can need each other and
  `dialogue` can talk about them. `other` is the answer for every other name.
- **What is held may be used up.** When a goal that comes `after` it is reached, the oil may be gone.
- `quest_asks(book)` is every name the texts ask for and `quest_adds(book)` every name they give:
  a test that compares them finds the word that is misspelled.

## Windowless example

Create the quest state once. Pass a function that answers facts on each update.
Starting an already active or completed nonrepeatable quest returns false.

<!-- game-parts-example -->

```orion
use quest

define main() -> number:
    choose read_quests("quest lamp:\n    goal oil:\n        of = \"oil\""):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit quests = new_quests()
            _ = begin_quest(edit quests, book, "lamp")
            knows = (name: text) -> number: if name is "oil" then 1 else 0
            _ = follow_quests(edit quests, book, knows)
            print_line(quest_fact(quests, "lamp.done", 0))
    0
```
