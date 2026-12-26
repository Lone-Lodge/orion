# players

Several players in the same world. The game is written as for one: a world that is a value,
and a step that makes the next one out of it. The orb lets everybody take the same steps.

```orion
type Hand: x: f32, z: f32, hops: truth

define stepped(before: Game, moves: list of Move<Hand>) -> Game:
    edit g = before
    loop m in moves:
        if m.came: add_figure(edit g, m.seat)
        if m.left: remove_figure(edit g, m.seat)
        else: walk(edit g, m.seat, m.hand, m.hand.hops and not m.was.hops)
    simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
    g

edit t = host_game("harbour 1", new_game(), still)       # or join_game with the same
edit w = open_wire(4200)                                 # or wire_to("192.168.1.20:4200")

# or edit m = invite(4200), and a friend anywhere comes by its code: see orbs/meet

# each turn of the program's loop
carry(edit w, edit t)
play_on(edit t, s.step, hand_now(s), stepped)
draw(t.now)
```

- **Only the hands are sent.** Everybody works out the whole world, so a thousand falling
  stones cost the net nothing. A player who does nothing costs some hundred bytes a step.
- **What you do is seen at once.** The others are thought to go on as they did. When their
  hands come and it was wrong, the world is turned back to there and the steps are taken
  again, before the next picture.
- **Letters may be late, lost, come twice or in another order.** Each one says all that is
  not known to have come.
- **Nobody waits for the slowest.** The host settles a step when all are heard, or after
  `patience` steps, 12, and then the guess stands. Who has a bad line loses some of their own
  presses, and nobody else notices.
- **A stranger gets nothing sent.** Anybody can put another's address on a letter, so the host
  sends no world to a place before somebody there has answered it.
- **One can come and go at any time.** Who comes gets the world as it is. Who is not heard
  for five seconds is let go, and comes in again by itself when the line is mended.
- **It is checked.** Every other second each makes a number of its whole world. One whose
  number is not the host's gets the host's world, and `strayed` counts it.
- **It is the same on Windows, Linux, Mac and in a page**, so they can play together.

| | |
|---|---|
| to begin | `host_game` `join_game` `leave_game` |
| each turn | `carry` `play_on` |
| how it is | `who_plays` `is_waiting` |
| with a wire of your own | `letters_out` `letter_in` |

What there is to read in a `Together`: `now` the world, `turn` how many steps it has taken,
`seat` which player this is, `is_in`, `is_over` and `why`, `round_ms` there and back to the
host, `rewound` steps taken again. To set: `delay`, how many steps a hand waits before it
acts, 2; more hides more of a slow line, and is felt. `mail_every` and `part_bytes` are for
a wire that takes few or small letters.

## What a step must hold to

- **Only what it is given**: the world and the moves. No clock, no `rand`, nothing out of a
  `slot`. Chance is a number in the world.
- **No `sin`, `cos`, `pow` or other sums that differ from machine to machine.** `+ - * /` and
  `sqrt` are the same everywhere, and so are the orbs `world`, `physics` and `fracture`.
- **A hand says what is held**, not what was pressed: `hand.hops and not was.hops` is a press.
- **A hand is something a stranger says.** It can be any number, also one that is none, so
  hold it within bounds before it is used. That is also all a cheat can do: nobody can say
  where they are or what they have hit.
- **So is the world, for who joins**: it is what the host sent. A step that must not stop asks
  whether a seat or an `Id` in it is there.
- **A sound or a splash** that a step asks for may be asked for again, or turn out never to
  have been. Put it in the world, and play what has become older than `settled`.

A figure that was guessed wrong is suddenly somewhere else. Draw it where it was and let it
slide there: `examples/marbles` does, in `played`.

## What it does not do

- **Hide anything.** Everybody has the whole world, and so what one player should not see.
- **Go on when the host goes away.** The game is over then. `plays: false` is a host that
  nobody sits at.
- **Take many players or a slow step.** A wrong guess costs as many steps as the way is long:
  at 100 ms there and back about eight, so a step of 5 ms is then 40 ms at once. It has
  been tried with four players.
- **Keep secrets.** Letters are not encrypted. Play with those you know, or over a line that is.
