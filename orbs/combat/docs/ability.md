# ability

What one can do to another, and what then happens: fire that spreads and is put out, a
shock that jumps between those who are wet, a barrel that goes off, a troll that is slowed.
All of it is rules in a text, that a person or an AI puts together, and none of it is code.
On top of [`world`](../../world/docs/world.md) and [`config`](../../data/docs/config.md).

## In a game of components

`use combat`, and what has `states` in the scene is one that the rules are about. The rules are the `.rules` files beside the program, all of
them together. Under `orbit run` a file that is saved holds in the running game at once, with everybody's numbers and states kept; what is wrong is
logged with its file and line, and the rules before it hold.

```
thing wolf:
    states = ["beast"]
    team = 2
```

```orion
system bites(it: Pressed, _player, me, edit world) when it.action is "bite": send(edit world, Cast{to: me, ability: "bite"})
system health_seen(_player, me, rules: Rules) -> list of Part: [pinned(ui.Edge.bottom_left, bar(share(rules, me, "health"), "Health"))]
system cries(it: Happened, at, edit world): if it.sort is altered and it.what is "health" and it.amount < 0: send(edit world, Hurt{at})
```

| | |
|---|---|
| in the scene | `states` (`[]` for one that has only the numbers), `team` |
| send | `Cast{to, ability, aim}` `Alter{to, number, by, from}` `Give{to, state, from}` `Take{to, mark}` `BreakOff{to}` |
| hear | `Happened{to, by, sort, what, amount, at, way, serial}`, all that the rules did, and `Refused{to, ability, why}` |
| ask | `amount(rules, me, "speed")` `share(rules, me, "health")` `is_state(rules, me, "wet")`, with `rules: Rules` among the parameters |

`do = [destroy]` takes away the thing, `spawn("coin")` puts the thing `coin` of the scene where it was, and `note("wolf slain", 1)` is a fact that quests
and talks go by. What flies looks like the thing that `look` names.
`move = "strike"` is what one who uses it is seen to do, out of `moves/strike.move`, and with `cast_time = 0.35` it takes hold when the blow is there.
Who is hit answers with a rule in a state it has: `when = loses("health")` and `do = [move("flinch")]`.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use combat
use math
use world

define main() -> number:
    choose read_book("ability ping:\n    wait = 2\n    do = [tell(\"ping\")]\n"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit w = new_world()
            id = create(edit w)
            edit at: Column<Vec3> = new_column()
            put(edit at, w, id, vec3(0, 0, 0))
            edit fx = new_effects()
            take_part(edit fx, book, w, id, 1, [])
            require use_ability(edit fx, book, w, at, id, "ping", at_me) is ready
            run_effects(edit fx, book, w, at, 0.1)
    0
```

Register both caster and target with `take_part`. Check the result of `use_ability`
before granting rewards. A second cast during cooldown returns `waits(seconds)`.
A removed target returns `not_here`. Call `run_effects` before reading the news.

## In a game

```
# magic.rules
number speed:
    start = 1

number health:
    start = 100
    most = 100

state burning:
    marks = ["fire"]
    lasts = 6
    times = {"speed": 2}
    rule hurts:
        when = every(0.5)
        do = [alter("health", -6)]
    rule spreads:
        when = every(0.8)
        who = near(2)
        spares = ["burning"]
        do = [give("burning")]

state wet:
    lasts = 9
    ends = ["fire"]
    blocks = ["fire"]

ability fireball:
    wait = 2
    reach = 20
    flies = 12
    side = foes
    do = [alter("health", -10), give("burning")]
```

```orion
type Game: who: World, at: Column<Vec3>, fx: AbilityEffects, book: Book

take_part(edit g.fx, g.book, g.who, goblin, 2, [])
_ = use_ability(edit g.fx, g.book, g.who, g.at, wizard, "fireball", at_one(goblin))

run_effects(edit g.fx, g.book, g.who, g.at, 1 / 60)
loop h in news(g.fx): ...
```

`run_effects` is a step of time.

- **Rules meet by what things are, not by who made them.** A state has `marks`, and other
  rules go by them. Whoever adds `lava` with the mark `fire` has it put out by water, and
  sets off barrels, without a line about lava anywhere else.
- **There is one thing to learn.** What somebody is (`goblin`, `barrel`), what happens to it
  (`burning`) and a place that does something (`pond`) are all states with rules in them.
- **It can be asked why.** Everything that happens knows what led to it: `why_happened(fx, serial)`
  goes from a goblin that lost health back to who threw the ball, and `in_words` says it.
- **What cannot be right is told when the book is read**: `` `burning.spreads` - there is no
  state `burnin` ``. Nothing is left without effect in silence.
- **The book can change while the game runs.** `change_book` keeps everybody's numbers and
  states by name.
- **The answer is the same every time**, on one core, on all of them and on the web, as long as
  `dt` is the same. `AbilityEffects` is a value: `kept = fx` keeps the moment, and a game or an AI
  can try an ability on a copy, look at what came of it, and throw the copy away.

## What stands in a book

**`number`**: `start`, `least` (0), `most`, `up_to` (another number that is the top of this
one, as `max_health`), `grows` (each second).

**`state`**

| | |
|---|---|
| `lasts` | seconds; for ever if it is not said |
| `marks` | what it counts as. Its own name is one of them |
| `times`, `plus` | what it makes of numbers while it lasts: `{"speed": 0.5}`. First all `plus`, then all `times` |
| `stacks` | how many times over it can be had, and each counts |
| `ends`, `blocks` | states with these marks are over when it begins, and cannot begin while it lasts |
| `takes` | how much is felt of what has a mark: `{"fire": 0.5}` is half |

**`rule`** in a state, and **`ability`**, which is a rule for when it is used, and can hold more of
them if it does different things to different ones

| | |
|---|---|
| `when` | in a state: `begins`, `ends`, `every(0.5)`, `gets("fire")`, `loses("health")`, `empty("health")`, `hits("blow")` when an ability of its own with that name or mark comes to somebody, and `blocks("fire")` when a state is kept out by `blocks` or an ability made less by `takes`. `who = them` is the other one |
| `who` | `me`, `them` (whom it is aimed at, or who caused the state) or `near(3)`: everybody else within so many metres |
| `side` | `friends`, `foes` or `anyone` |
| `only`, `spares` | for those who have all of these marks, and none of those |
| `needs`, `unless` | the same for the one who has the state or uses the ability |
| `chance` | from 0 to 1, for each time |
| `by` | a number of its own that `do` is as strong as |
| `do` | `alter("health", -5)`, `give("wet")`, `take("fire")`, `shove(6)`, `cast("explosion")`, `tell("boom")`, `move("flinch")` |

**`ability`** also: `marks`, `cost`, `wait` (seconds between), `reach` (metres), `flies` (metres a second; it is
there at once if it is not said) and `wide`: what flies hits the first one so near its way.
`cast_time` is how long it takes to begin, `look` what flies looks like, and `move` what one who uses it is seen to do.

`tell` and `shove` do nothing here. They are in the news, for the game to show a flash, make
a cloud or push a body. So are all the others, with who, by whom, where and how much.

| | |
|---|---|
| the book | `read_book` `book_of` `change_book` |
| who it is about | `new_effects` `take_part` `put_on` `take_off` `alter_by` |
| how it is with them | `amount_of` `is_in` `states_of` `taking_part` |
| use an ability | `can_use` `use_ability` `cooling` `shots_flying` `land_shot` |
| a step of time | `run_effects` |
| what happened | `news` `why_happened` `in_words` |

`can_use` says why not: `waits(1.5)`, `short_of("mana")`, `too_far(3)`, `held_back("stunned")`.
One who is removed from the world is gone from here too.

A file is read with `read_book(config_from("magic.rules"))`, and can `use` others.

## How long it takes

On one core of a cloud machine, where one in five has a state that lasts: 0.1 ms a step for
1,000, and 1 ms for 10,000. A step in which thousands look around them at once takes up to
30 ms, so with that many, let not all begin in the same step.

## What it does not do

- Know of walls for `near`: a blast goes through them. A shot stops, at what is `solid` and at the walls of the scene, half a metre over
  the feet. Without the engine, `stops` in `run_effects` says what is in the way, and `first_firm` in `physics` finds it among pieces.
- Go on without end: rules that set each other off more than 24 times over in one moment, or more than
  4,096 of them, are stopped, and the news says `cut_off`. At most 2,048 shots fly at once. So rules from
  a player's mod can make a mess of the game, but not stop it.
