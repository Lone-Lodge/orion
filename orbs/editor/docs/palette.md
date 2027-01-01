# palette

One key finds everything that can be turned, measured or heard in a running program.

```orion
define begin(s: Screen) -> Game:
    palette("Island")
    ...
```

That line, once the window is open, is all of it, and a game on [`play`](../../engine/docs/play.md) or [`engine`](../../engine/docs/engine.md) has
it by itself while it is worked on, in [`editor`](editor.md) all of it in the search. **F2** opens it, in a window and in a page, and three fingers on a
telephone. Until then nothing of it is seen. Write a part of a name and it is there:

- **What can be turned**: every [`dial`](../../live_link/docs/dial.md) whose line has been run, under the orb or file it stands in.
- **What takes time**: switch on `Record what takes time`, and each `measure` in the program is a line with its time.
- **The log**: how much each layer says.

`palette("Island", pins: ["wind", "hour"])` has those on the screen from the start: that is all a page for trying something needs.
`Pin` keeps one on the screen when the palette is closed, and those that are pinned are the panel. `As written` takes a value
back to what the code says. What was turned and pinned is remembered to the next run, by the title, and the button says how many are turned, so that
nobody wonders why the program is not as its code.

## Comparing

`Compare` measures a dial's values against each other: each is shown for just under two seconds, all of them four times, every
other time from the other end, so that a card that grows warm is not laid on one of them. A number is measured at its two ends and
where it stands. Then there is a table:

```
sky, ms for each picture, 4 turns each
day: picture 6.1 (6 to 6.3), card 3.2 (3.1 to 3.4)
evening: picture 8 (7.8 to 8.1), card 5.1 (5 to 5.3)
```

The middle of the turns, and in brackets the least and the most of them. When the brackets reach into each other there is no
difference to speak of. The table is said in the terminal, and a page with a database sends it by itself.

## What it leaves behind

A program in a window writes what it measures every ten seconds, so that it can be read afterwards by one who was not there:
pictures a second, the program's and the card's time, what is turned, the tables of comparisons, and what was recorded.
`orbit measured island` shows it, for the last five runs. It lies in `tools` in the folder of the saved games. A
page has no folders: one with a database [sends](../../profiling/docs/meter.md) its numbers instead.

## In a view of your own

`lend_palette(true)` puts the palette away, and `palette_parts("wind")` is then what it would show, to stand where you like:
give what was done to it to `palette_did`. The engine's [`editor`](editor.md) has the dials so.

## Watch out for

- A finished game has it if the line is there, and never by itself. Leave the line out, or put it behind something only you know.
- It takes F2, and escape while it is open. What is written in it never reaches the game.
- `picture` never goes below what the screen shows, 16.7 ms on most: look at `card` and `program` then.
