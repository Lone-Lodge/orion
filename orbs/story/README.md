# story

What happens with the things of a scene, said on the thing itself, in words: a door that opens with a key, a chest with something in it,
somebody with an errand, a place to reach. There is no code to write, and no boxes with threads between them.

```
thing gate:
    story = (rules: [(needs: {"brass_key": 1}, does: [opens], otherwise: "It is locked.")])
thing chest:
    story = (rules: [(does: [gives("brass_key", 1), speaks("Under the lid lies a key.")], once: true)])
thing tower:
    story = (rules: [(on: comes_near(3), does: [is_goal])])
thing rut:
    story = (called: "Rut", says: [(says: "Good day.")], errand: (asks: "Bring me two shells.", of: "shell", count: 2, adds: {"coin": 5}, thanks: "How they shine."))
```

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use story

define main() -> number:
    door = StoryRule{on: none, needs: some({"key": 1}), lacks: none, does: [opens], once: none, otherwise: some("It is locked.")}
    chest = StoryRule{on: none, needs: none, lacks: none, does: [gives("key", 1)], once: some(true), otherwise: none}
    book = story_book([
        StoryThing{path: "door", tells: StoryOf{..nothing_told(), rules: some([door])}},
        StoryThing{path: "chest", tells: StoryOf{..nothing_told(), rules: some([chest])}}])
    edit s = new_story(book)
    _ = story_uses(edit s, book, "door")
    require not is_open_now(s, "door")
    _ = story_uses(edit s, book, "chest")
    _ = story_uses(edit s, book, "door")
    require is_open_now(s, "door")
    0
```

## What can be said

| a rule | |
|---|---|
| `on` | `is_used`, when the key is pressed beside it (so if nothing is said), or `comes_near(3)`, within so many metres |
| `needs`, `lacks` | what one must have, or must not, by name and how many |
| `does` | what comes of it, one or more of those below |
| `once` | only the first time |
| `otherwise` | what one is told when it does not hold |

| `does` | |
|---|---|
| `opens` | it opens, and is shut the next time. Its key is asked for only once |
| `gives("shell", 1)`, `takes_away("shell", 1)` | goods come and go. Goods are there by being given somewhere |
| `speaks("It creaks.")` | a line to read |
| `talks` | begins what the one has to say. Without it, a press on somebody who has something to say does so |
| `is_goal` | the place is reached, told as `goal_is_met` with the name of the place in `says` |
| `notes("bell", 1)` | a number of your own is remembered |

`errand` is one thing that somebody wants: what they say when they ask (`asks`), what it is `of` and how many (`count`), what one gets for it (`adds`) and
what they say then (`thanks`). `says` is what they say besides, each with `needs`, `lacks` and `once` of its own.

**Names that can be asked for**: goods, what is noted, and for each thing `gate.opened`, `tower.reached`, `rut.begun` and `rut.done`. So a gate can need an errand that is done:
`needs: {"rut.done": 1}`. A thing in another, as `house.door`, is `house_door` here.

## What cannot be meant

`book.faults` tells it with the thing: a name that nothing gives, and also **a game that cannot be finished**, as when the key lies behind its own door. It is worked out from the
rules each time they change, so it is seen at once by whoever writes them, a person or an AI. The rest of the game goes on meanwhile. How many there are of each is not counted, and nor is `lacks`.

## In a game

```orion
book = story_book(things)                                   # when the rules have changed
loop n in story_uses(edit g.story, book, path): ...          # the key is pressed beside it
loop n in story_near(edit g.story, book, places, at): ...    # once a step, where the player is
loop n in story_step(edit g.story, book, s.step): ...        # once a step, for the errands
```

`StoryNews` is what came of it: `it_opens` and `it_shuts` are for the game to show, and the rest is to be read. `story_offers` is what the key does just now, `story_said` who talks and what
can be answered, `story_goals` what one has set out to do, and `is_open_now` whether a door stands open.

## Chosen by hand

```orion
loop c in story_choices(book, tells, able): ...              # what a ring round the thing can hold: "Opens with brass key", "Gives coin"
tells = story_chosen(book, tells, able, "Gives coin")         # with it, or without it when it was so already
tells = story_rewritten(tells, "asks", "Have you seen my hat?")   # what somebody says, written over
```

`able` is what the thing can do at all: `StoryAble{opens: true, talks: false}` for a door. What somebody asks for and nobody gives comes first among what can be given,
so a missing key is one press away.

`Story` is a value: `save` keeps it, and one goes back to it with the rest of the game. `story_text` writes it all as above.

It is made of [`inventory`](../inventory/README.md), [`quest`](../quest/README.md) and [`dialogue`](../dialogue/README.md). For talks with many ways to go, and errands with many goals, use those.
