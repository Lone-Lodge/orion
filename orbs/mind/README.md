# mind

Figures that understand the world they are in. They see and hear, remember what was where and
who did what, tell each other, and work out from the rules of [`ability`](../ability) what
would help. Nobody writes how a fire is put out: the rules say that water takes fire and that
a well fills a bucket, and that is enough. Change the rules while the game runs, and they do
something else. No model and no network is needed, and it goes the same way every time.

```
# village.minds
notice fire:
    far = 45
    blame = 60
    thanks = 12
    forgets = 240

want put_out:
    about = marked("fire")
    make = rid("fire")
    hands = 8
want scold:
    about = disliked(40)
    make = get("ashamed")

mind villager:
    sees = 26
    around = 220
    hears = 9
    wants = {"put_out": 100, "scold": 14}
```

```orion
villagers = read_minds(file_read("village.minds"), book)     # a result, with what is wrong and where
give_mind(edit g.minds, villagers, g.who, alva, "villager")

run_effects(edit g.fx, book, g.who, g.at, dt)
think(edit g.minds, villagers, edit g.fx, book, g.who, g.at, (a: Vec3, b: Vec3) -> truth: sees_past(a, b), dt)
mind = g.minds.all.items[alva.slot]       # mind.doing, mind.goes_to, mind.within
```

`think` belongs right after `run_effects`. It uses the abilities by itself, and only tells
where somebody means to go: the game walks them there, with `path`, `motion` or a line of its
own. Before each step, tell `facing`, the way it looks. `examples/neighbours` is a village.

## What the text says

| `notice` | a mark worth talking about, by its name or as `mark` |
|---|---|
| `far` | metres it is seen from, when that is more than `sees` |
| `blame`, `thanks` | how one feels, up to 100, about who began it, and who ended it |
| `forgets` | seconds until it is forgotten, and until the feelings have faded (60) |

What the rules say can give somebody something, such as a well, is noticed without a word.

| `want` | something to make true |
|---|---|
| `about` | `me`, `marked("fire")`: each one known to have it, `disliked(40)`, `liked(20)` |
| `make` | `rid("fire")`, `get("wet")`, `away(2)` or `near(2)` metres |
| `hands` | no more than so many at a time about the same one |
| `only`, `spares` | marks that whom it is about has to have, or not have |

| `mind` | a sort of figure |
|---|---|
| `sees`, `around` | metres (20), and degrees that it sees (200) |
| `hears` | metres to somebody who talks (10) |
| `wants` | what it cares about, and how much |
| `unless` | marks that keep it from everything, such as being asleep |

A name that the rules do not have, or a want that nothing in them can bring about, is told
of with its line.

## What they do

- **See** what is within sight. `clear` is the game's: a ray in `physics`, or just `true`.
- **Remember.** What was seen is believed until it is seen to be otherwise, or forgotten.
  Somebody who saw a fire may run to one that is out.
- **Know who did it**, when they saw both the one and the deed. It counts through all that
  comes of it: who lit the hay is blamed for the roof as well. Then feelings follow.
- **Tell** what they know to those who hear them. `minds.said` has what was said in this step.
- **Plan** up to four things ahead: to get rid of fire takes water, which takes a full bucket,
  which takes a well. The nearest way that does no harm is chosen.
- **Share.** With `hands` full they look for something else to do, and who has a full bucket
  hands it to somebody on the way to fetch one, so many become a chain.

## Why

`reasons_for` gives what lies behind what somebody does, step by step, and `reason_words`
makes a line of it:

```
wants `put_out` for the roof
means to use `splash`
first needs `full`, from the well
heard from Alva of `fire` at the roof 3 s ago
heard from Alva that Rut began `fire` 3 s ago
```

`feeling_for`, `facts_of` and `deeds_of` tell the rest. `Minds` is a value: keep it and go
back to it with the rest of the game.

## Somebody else who chooses

`choices_of` is all that somebody can do now, each with the numbers it was weighed by (how
much it matters, metres, feeling, how many are on it). With `led` set on a mind it chooses
nothing by itself, and `take_up` gives it one of them. That is the place for a player, or for
a small neural net later on: it picks, and the rules still see to it that it can be done.

`cannot_reach` tells that there is no way there; it then tries something else for a while.
`change_minds` goes over to another text while the game runs.

## How long it takes

Everybody looks 6 times a second at 60 steps, chooses 4 times and talks about once, and not
all in the same step. With a fire for each 40 and no walls, on one core in the cloud:

| | a step |
|---|---|
| 100 | 0.15 ms |
| 300 | 0.5 ms |
| 1,000 | 3.5 ms |

The rays of `clear` come on top of it. For more than that, let those far away share a mind.

## What it does not do

Each remembers at most 28 things and 10 deeds. A plan uses marks and the numbers that run out,
not places: nobody works out that a barrel can be rolled, or that a wall can be built. They
do not lie, and they do not guess what others are up to: how many are already on something is
known to all.
