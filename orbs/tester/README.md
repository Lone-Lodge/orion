# tester

Plays a game by itself, thousands of worlds without a picture. Say what should hold, and it
tells whether it does, the shortest way to make it go wrong, and what can be reached.

```orion
t = trial(new_game, one_step, 4, 600, [
    always("the bridge holds", (g: Game) -> truth: not g.bridge_broken),
    in_the_end("everybody got across", (g: Game) -> truth: g.across is 10)
])

report = play_worlds(t, 0, 1000)
print_line(in_words(t, report))
# the bridge holds: no, not in 4 of 1000 worlds. Soonest in world 17, after 214 steps
# everybody got across: yes, in all 1000 worlds
```

`new_game` makes the world of a seed, and `one_step` answers with the world after one move
and one step of time. A move is a number below the 4, and 0 should be to do nothing. A game
that plays itself has 1 move. Any value can be a world: a game with bodies in
[`physics`](../physics), or two numbers.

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
| many worlds by chance | `play_worlds` `misses` `first_miss` `in_words` `most_that_hold` |
| one world again | `moves_in` `play_way` `replay` `simpler` |
| all that can be reached | `search_in` `search` `way_to` `dead_ends` |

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
should always hold, to where it was missed. `s.places` are all the places, `way_to` the soonest
way to one, and `dead_ends` those that nobody has come from to the goal, though it was tried:
the pit one cannot climb out of.

A way that was found is sure, as it can be played again. What was not found may only take a
longer search. The moments are kept, so many places in a large game take memory.

## What it does not do

- Learn from one game to the next.
- Look at pictures or listen: goals ask the world itself.

`examples/playtest` tests a bridge with people on it, and a board to get through.
