# mind

Figures that understand the world they are in. They see and hear, remember what was where and
who did what, tell each other, work out from the rules of [`ability`](../../gameplay/docs/ability.md) what would
help, find good places to stand, and share the work. Nobody writes how a fire is put out: the rules say that water takes fire and that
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

In a game of components `use ai` is all: what has `mind = "villager"` in the scene is led by that mind in the `.minds` files beside the program,
goes by the rules of `ability` (`use ai` takes them in), and finds its way with `path` when it has a `walk_speed`. With a number `speed` in the rules it
goes as fast as that says, so who is slowed goes slowly.

```
thing alva:
    states = ["person"]
    team = 1
    mind = "villager"
    walk_speed = 1.6
    places = {"home": [(0, 0, 0)]}      # for `own("home")`
    band = "bakers"                     # those with the same act together
```

`thoughts(thinking, rules, me, name)` is why it does what it does, a line for each step, and `MakeSound{word, at}` is heard by those who `notice` it.
The files are read again when they are saved while the game runs. A program with a `main` does the same itself:

```orion
villagers = read_minds(read_file("village.minds") or "", book)     # a result, with what is wrong and where
give_mind(edit g.minds, villagers, g.who, alva, "villager")

run_effects(edit g.fx, book, g.who, g.at, dt)
think(edit g.minds, villagers, edit g.fx, book, g.who, g.at, (a: Vec3, b: Vec3) -> truth: sees_past(a, b), dt)
mind = g.minds.all.items[alva.slot]       # mind.doing, mind.goes_to, mind.within
```

`think` belongs right after `run_effects`. It uses the abilities by itself, and only tells
where somebody means to go: the game walks them there, with `path`, `motion` or a line of its
own. Before each step, tell `facing`, the way it looks.

## What the text says

| `notice` | a mark worth talking about, by its name or as `mark` |
|---|---|
| `far` | metres it is seen from, when that is more than `sees` |
| `blame`, `thanks` | how one feels, up to 100, about who began it, and who ended it |
| `forgets` | seconds until it is forgotten, and until the feelings have faded (60) |
| `takes` | seconds to be sure of what one sees, at the edge of sight; less close by (0) |
| `loud` | makes it a sound, heard from so many metres |

What the rules say can give somebody something, such as a well, is noticed without a word.

| `want` | something to make true |
|---|---|
| `about` | whom or what, see below |
| `make` | what is to come true of it, see below |
| `hands` | no more than so many at a time about the same one |
| `waits` | begins when so many are in place, or after 8 seconds |
| `only`, `spares` | marks that whom it is about has to have, or not have |
| `side` | `foes`, `friends` or `anyone` (`anyone`) |
| `if_little`, `if_much` | a number of its own: matters the more, the less or more it has |
| `hours` | `[22, 6]`: only then, by `minds.hour` |
| `from` | a `spot` to do it from |
| `stays` | seconds at each place |

| `about` | |
|---|---|
| `me`, `my_leader` | oneself, or who leads the band |
| `marked("fire")` | each one known to have it |
| `glimpsed("thief")` | one that it is not sure of yet, with `takes` |
| `lost("thief")` | one that is no longer where it was seen |
| `heard("shot")` | where a sound came from |
| `disliked(40)`, `liked(20)` | everybody that it feels so about |
| `own("home")` | its own place, from `give_places`; several are gone round in turn |

| `make` | |
|---|---|
| `rid("fire")`, `get("wet")` | a mark taken away, or given |
| `lower("health")`, `raise("health")` | a number of the rules |
| `away(2)`, `near(2)` | metres from it |
| `be_at("cover")` | in a `spot` of that sort |

| `mind` | a sort of figure |
|---|---|
| `sees`, `around` | metres (20), and degrees that it sees (200) |
| `hears` | metres to somebody who talks (10) |
| `wants` | what it cares about, and how much |
| `unless` | marks that keep it from everything, such as being asleep |

| `spot` | a sort of place, found anew where they are |
|---|---|
| `round` | `myself`, or `them`: whom the want is about (`myself`) |
| `least`, `most` | metres from there (0, 12) |
| `must` | what it has to be |
| `likes` | what makes it better, and how much |

A spot can be `hidden` from those it is up against or `seen` by them, `unseen` from where one
stands now, `beside` or `behind` whom it is about, `close` to walk to, `high` up, and `apart`
from the others.

| `band` | those who act together |
|---|---|
| `tasks` | wants, and how many are to have each |
| `least` | with fewer than so many left, each acts for itself (1) |
| `hears` | metres that they tell each other over (40) |

A name that the rules do not have, or a want that nothing in them can bring about, is told
of with its line.

## What they do

- **See** what is within sight. `clear` is the game's: a ray in `physics`, or just `true`.
- **Remember.** What was seen is believed until it is seen to be otherwise, or forgotten.
  Somebody who saw a fire may run to one that is out.
- **Know who did it**, when they saw both the one and the deed. It counts through all that
  comes of it: who lit the hay is blamed for the roof as well. Then feelings follow.
- **Doubt.** With `takes` they are sure only after a while, sooner the closer it is. What they
  glimpse can be a want of its own, and so can what they have lost sight of.
- **Listen.** What the rules `tell` is a sound if there is a `notice` with `loud` for it, and
  `make_sound` is for the game's own: steps, a door.
- **Tell** what they know to those who hear them. `minds.said` has what was said in this step.
- **Plan** up to four things ahead: to get rid of fire takes water, which takes a full bucket,
  which takes a well. The nearest way that does no harm is chosen.
- **Share.** With `hands` full they look for something else to do, and who has a full bucket
  hands it to somebody on the way to fetch one, so many become a chain.
- **Pick a place.** Cover, a corner to look behind, the other side of somebody: places all
  around are tried against what the `spot` says, and none that another has taken.

## Where one can stand

`think` asks two things of the game: `clear`, whether one can see from one place to another,
and `ground`, where the eyes are of one who stands at a place, or nothing if nobody can come
there. Without it everywhere will do. With [`path`](path.md):

```orion
think(edit g.minds, villagers, edit g.fx, book, g.who, g.at, (a: Vec3, b: Vec3) -> truth: sees_past(a, b), dt, (from: Vec3, to: Vec3) -> maybe Vec3: eyes_at(g.paths, from, to))

define eyes_at(paths: Paths, from: Vec3, to: Vec3) -> maybe Vec3:
    choose foot_at(paths, from, to):
        some(p) then some(add(p, vec3(0, 1.6, 0)))
        none then none
```

## A band

```
band watch:
    hears = 26
    tasks = {"catch": 2, "cut_off": 2}
```

```orion
watch = new_band(edit g.minds, villagers, "watch")
join_band(edit g.minds, watch, alva)
```

What one of them knows, all within `hears` soon know. Against the same one, two go straight at
it and two go round, each where it has the shortest way. The first who joined leads; when one
falls the tasks are shared out again.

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

`story_of` has the last twelve times that it turned to something, with what it nearly did
instead, and `turn_words` writes one. `passed_over` is the other question: all that it knows of
and does nothing about now, and why, such as `enough_hands`, `wrong_hour` or `no_way`.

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
all in the same step. Without walls, on one core in the cloud:

| | a step | all in a fight, with spots |
|---|---|---|
| 100 | 0.2 ms | |
| 300 | 0.5 ms | 1.8 ms |
| 1,000 | 2.3 ms | |
| 1,000, with `watched` | 1.7 ms | 5.2 ms |

The rays of `clear` come on top of it. Set `minds.watched` to where the players are, and those
who are more than `minds.full` metres away (40) look and choose half as often, then a fourth,
and an eighth. They still do all that they would have done, a little later.

## What it does not do

Each remembers at most 28 things and 10 deeds. A plan uses marks and the numbers that run out,
not places: nobody works out that a barrel can be rolled, or that a wall can be built. They
do not lie, and they do not guess what others are up to: how many are already on something is
known to all. A spot is tried at up to 112 places, so a small gap can be missed, and what is
`hidden` is judged by the eyes alone: legs may stick out.
