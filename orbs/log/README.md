# log

What a program says, counts and measures, on one time line.

```orion
log_warn("no way to the well", at: wolf.place)     #  warn path  no way to the well at 3, 0, 12  orbs/ai/path.or:87:8
log_info("{count} wolves woke")
log_number("wolves awake", count)

measure "find paths":
    routes = find_all(wolves)
```

| | |
|---|---|
| says | `log_error` `log_warn` `log_info` `log_debug`, and `log_answer` for what a tool was asked for |
| counts | `log_number` |
| measures | `measure "name":`, a word of the language |
| how much is shown | `log_level` `log_layers` |
| the recording | `log_record` `log_is_recording` `log_recorded` `log_measured` `log_lines` `log_save` `log_turn` |
| read by a tool | `log_count` `log_turns` `log_picture` for what one picture did, `log_memory` |

## Two kinds of layers

**How serious it is**: `error`, `warn`, `info`, `debug`. `debug` is not shown until somebody asks, and until then its text is
not even made. **Where it comes from**: the orb or the file that the line stands in, by itself. Nobody makes or spells a channel.

```sh
ORION_LOG=debug dist/orbit.exe run game.or            # all of it
ORION_LOG=warn,path=debug dist/orbit.exe run game.or  # only trouble, but everything from `path`
ORION_LOG=sound=off dist/orbit.exe run game.or
```

`log_level("path", "debug")` does the same while the program runs, and goes before `ORION_LOG`. `log_answer` is always shown.

A line that is said more than five times in a second is a fault told many times over: five are shown, and then how many more
there were, and from where.

## Measuring

`measure "find paths":` times the lines under it. It ends whichever way they are left, with `return`, `break` or at the end, so it
cannot be forgotten. The lines belong to the block round them: a name that is made in them goes on after. It works in `loop parallel`
too, and each core has a line of its own. The name is the same every time, or the times could not be summed, so what changes
goes in a number or a log line. A name may be a value, `measure system.name:`.

```sh
dist/orbit.exe run --record game.or
```

ends with what took the longest, and writes `game.trace`. Open that at [ui.perfetto.dev](https://ui.perfetto.dev): every
core, number and log line where it happened in time.

```
4.1 seconds, 246 pictures

ms for each picture                                all   longest     times
  step                                           0.420     0.555       1.0
    wolves                                       0.263     0.436       1.0
    find paths                                   0.155     0.230       1.0

numbers                                           now    middle      most
  wolves awake                                    1.00      2.83      6.00
```

Then it says how even the pictures were, and of those that took half as long again or more the worst eight: when, and what in them took longer than
it does, with file and line. A game with a hundred pictures a second and a stop now and then is not even, and a middle does not show it.

```
pictures, ms: half within 3.11  19 of 20 3.40  99 of 100 14.92  longest 21.40
6 of them took half as long again or more. The worst
     21.40 ms  picture 1051, at 9.2 s
                 18.10 more in find paths                   wolves.or:7:4
```

Nothing need be written in the code to see which functions take the time: on Windows and Linux the program is looked at a thousand times a second, and
each function is told with the line that has the most of it (as near as a call or a check in it says), how it was come to, the same for the worst pictures, what the helpers
of `loop parallel` and `aside` did on the other cores, and what the program waited for. Ctrl+C ends a run as if it ended by itself.

The same run says which lines hold the memory, how much more each holds than long before, which is what a leak looks like when everything has an owner, and what is
taken and given back in every picture. Large values are noted each one, small ones one in each half megabyte, so little is too little to be told of.

```
what holds the memory, 93.93 MB, and what it grew since picture 360
      61.87 MB    +39.37  make_trail                     wolves.or:1
                          from main wolves.or:10
```

`orbit run --record` keeps the numbers of the run before (`game.measured.before`), and after a change `orbit compare game.or` says what became
slower or faster and where it is written. What differs no more than one picture does from another is left out.

The engine measures itself: `physics`, `sound is made`, files that are read, materials and looks that are made, and on
[`engine`](../engine/docs/engine.md) each system of the game by its name. Among the numbers are the memory of the program's own values
and, in a window on Windows, Linux and Android, what each pass of drawing took on the card, for one picture in eight.

A program can do it itself: `log_record(true)`, and later `log_recorded()` for the text or `log_save("game.trace")` for the file.
A picture is a turn; a program without a window says `log_turn()` when a turn is over.

What is worst in it all, with file and line, is told by `orbit worst` while the program runs ([`blame`](../profiling/docs/blame.md)).

## What it costs

Nothing recorded: a measure looks at one word. Recorded: two looks at the clock and 48 bytes. Each core writes in a ring of its own,
65,536 things long, so nobody waits, the memory never grows, and what is kept is the last that happened; the text says how much
had no room. The last 256 log lines are kept always.

Lines go to the console. A library orb says things only here (gate: `orb_console`).
