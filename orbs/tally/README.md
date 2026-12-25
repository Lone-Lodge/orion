# tally

How a game is played, in numbers, for whoever makes it: how far people come, where they fall, how long
they stay. **Nothing is counted until the one who plays has said yes.**

```orion
edit tally = open_tally("Island", "1.2", "https://my.own.address/tally")
if tally_asks(tally): show_question()               # then answer_tally(edit tally, yes)

note(edit tally, "fell_in_the_lake")
measure(edit tally, "seconds_to_the_top", 214)
send_tally(edit tally)                              # now and then, and when the game ends
```

- **It is off until the game opens it, and with `""` as the address** there is nothing to ask.
- **What is sent** is the name and version of the game, the kind of machine, how many times each thing
  happened, and for what is measured how many, the sum, the least and the most. No name, no number for the
  player, no time and no order.
- **It goes where the maker chooses.** There is no service of ours. `examples/wishes/receiver.or` takes it,
  and `read_tallies` adds it up.
- **The answer is kept** and not asked for again. Give a switch in the settings that calls `answer_tally`.

| | |
|---|---|
| ask | `open_tally` `tally_asks` `answer_tally` |
| count | `note` `measure` `reached` |
| send | `send_tally` `tally_words` |
| for the maker | `read_tallies` |

## Watch out for

- **Whoever takes it sees the address on the net it came from**, as with any page. Do not keep it.
- Names are of the game's own making, a to z, numbers and `_`. Anything else stops the program, so that
  nothing that somebody has written gets in.
- What does not arrive is lost, and anybody can send nonsense to an address: `spoiled` counts some of it.
