# tester

Plays a game by itself, thousands of worlds without a picture. Say what should hold, and it
tells whether it does, the shortest way to make it go wrong, and what can be reached.

```orion
t = trial(new_game, one_step, 4, 600, [
    always("the bridge holds", (g: Game) -> truth: not g.bridge_broken),
    in_the_end("everybody got across", (g: Game) -> truth: g.across is 10)
])

report = play_worlds(t, 0, 1000)
print_line(report_in_words(t, report))
# the bridge holds: no, not in 4 of 1000 worlds. Soonest in world 17, after 214 steps
# everybody got across: yes, in all 1000 worlds
```

`new_game` makes the world of a seed, and `one_step` answers with the world after one move
and one step of time. A move is a number below the 4, and 0 should be to do nothing. A game
that plays itself has 1 move. Any value can be a world: a game with bodies in
[`physics`](../../physics/docs/physics.md), or two numbers.

- **The answer is the same every time**, on one core, on all of them and on the web, when the
  game's own steps are. World 17 is world 17, and going on from world 1,000 plays new ones.
- **Every core plays**, a world each. A small game is played about 20 million steps a second on
  four cores.
- **What went wrong can be seen.** `moves_in` has the moves of a world, `replay` the world as it
  was after them, and `simpler` takes out all that did not matter.

| | |
|---|---|
| what to play | `trial` |
| what to hope for | `always` `in_the_end` `some_time` |
| many worlds by chance | `play_worlds` `misses` `first_miss` `report_in_words` `most_that_hold` |
| one world again | `moves_in` `play_way` `replay` `simpler` |
| every state there is | `check_every_state` `checked_in_words` |
| all that can be reached | `search_in` `search` `search_way` `dead_ends` |
| the same moment in many ways | `futures` `best_future` |
| goals that are guarded | `new_guard` `keep_watch` `news_in_words` |

`Trial{..t, over: ..}` says when a world is over before its steps are, and `keeps` how many
steps the player keeps to a move, about. A world stops at the first goal it misses.

## How many does it hold?

```orion
most_that_hold(1, 40, 200, (people: number) -> Trial<Game>: bridge_with(people))
```

is the largest number that no world of 200 misses a goal with.

## Can one get there?

Chance does not find its way through a whole game. `search` remembers a moment from every
place it has been to, and goes on from those that have been tried the least:

```orion
edit s = search_in(t, 1, (g: Game) -> number: square(g.at) + (if g.has_key then 1000 else 0))
search(edit s, 100)
```

The function says where a world has got to, and those with the same number are taken to be
about the same. Then `s.found` has for each goal a way to where it was met, or for one that
should always hold, to where it was missed. `s.places` are all the places, `search_way` the soonest
way to one, and `dead_ends` those that nobody has come from to the goal, though it was tried:
the pit one cannot climb out of.

A way that was found is sure, as it can be played again. What was not found may only take a
longer search. The moments are kept, so many places in a large game take memory.

## Every state there is

```orion
found = check_every_state(t)
print_line(checked_in_words(t, found, (move: number) -> text: names[move]))
# a fork is held by one: yes, in all 12 states
# somebody eats: no, not after Ann takes, Bo takes
```

leaves nothing to chance: every move from every state, the nearest first, so a way to a fault is
the shortest there is, and a `yes` is sure. It is for what is small and must be right: a quest, a
door with a lock, who may write when. `always` holds in every state, `some_time` in one, and
`in_the_end` says that there is a way there from wherever one is, so what it finds is where one
gets stuck. Two states are the same when all in them is, so leave out what only counts. Past
`most` states (100,000) it stops and says so. `replay` gives the state that a way leads to.

## Several futures

```orion
all = futures(t, game, plan, seed, 48, 60, (g: Game) -> number: 0 - distance(g.at, goal))
best = all[best_future(all)]
```

goes on from the world as it is now in 48 ways, 60 steps far, on all cores, and gives each end
a score. The first is to keep to `plan`, the second to do nothing, and the others change the
plan or are quite new. `best_future` never takes one where a goal of `always` is missed when
there is one where none is.

This is also a player: do the first moves of the best, and ask again with the rest of them as
the plan. It needs nothing but the game's own step and a word on what is good. A
rocket lands that way among moving stones, and takes 0.2 milliseconds a step for it.

## Goals that are guarded

```orion
type Game: ..., guard: Guard<Bridge>          # new_guard(100): so many worlds for each change

loop n in keep_watch(edit g.guard, bridge_trial(g.strength), "{g.strength}", 4):
    print_line(news_in_words(n))
# The bridge holds ten people: no longer holds, in world 4 after 263 steps
```

Call `keep_watch` every turn. It plays 8 worlds a few steps further, on all cores, beside the
game, and answers only when there is something new: a goal that broke, or holds again. When
the text is another than before, such as when somebody drags a slider or a scene's file is
changed, all is tried again, and the worlds that went wrong the last time are the first. So it
is when `orbit run` puts changed code in a running game. The guard is only data: keep it in
the game, and it knows how the goals stood before the new code.

A goal of `always` or `in_the_end` is broken by one world. One of `some_time` holds when one
world of them all has met it.

## What it does not do

- Learn from one game to the next.
- Look at pictures or listen: goals ask the world itself.
