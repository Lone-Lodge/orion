# devtools

F12 in every program with a window, as in a web browser: see what is worst and where to mend it, point at a part of a menu and change it, take one picture's time apart,
change what the program keeps, see whether memory is given back, read the log, and turn what can be turned.

```sh
orbit run notes.or        # F12
```

Nobody writes anything in the program. `orbit run`, and `orbit build` and `orbit web` with `--live`, lay the tools over every
program that opens a window. What is handed over never has them, and neither has a program that is measured with `--times` or
`--record`. On a telephone three fingers open them, unless the [`editor`](../../editor/docs/editor.md) or something else has taken those.

The tools lie below the program or beside it, and the program has the room that is left. The edge between them is pulled. What is open is
remembered to the next run, by the title of the window.

## Worst

What is slow or wrong, the worst first: what each look takes on the card, what each `measure` takes in the program, stops, errors, memory that only grows and
what flickered in the last `-- flaws`. Each line has the file and line where to mend it, and a press copies that. `Copy` takes all of it as text, and
`orbit worst` prints the same in a terminal while the program runs. More in [`blame`](blame.md).

## Parts

Everything that is made with [`ui`](../../ui/docs/ui.md), as a tree. The arrow, and then a press in the program, chooses the part that is
there, and the program hears nothing of the press. Its box and its room inside are drawn over it, with how large it is. To the right stands what it
says when it is used, and its text, its letters and its room, which can be changed while the program goes on. `All as written` puts them back:
nothing is written in the code.

**Tablet** and **Phone** show the program as on a screen of that size.

## State

```sh
orbit run --state game.or
```

All that the program keeps from one picture to the next, as a tree: press a record, a list or a choice to open it and a value to change it, and the
program goes on from what is written. What does not fit its type is refused with the reason. Nothing is declared for it, the orb
[`mirror`](../../data/docs/mirror.md) knows the types. It is only there when it is asked for, with `--state` after `run`, `build` or `web`, because
the compiler takes a third to a half longer to write the way into everything.

## Time

A line for each picture, as high as the time it took. One that took half as long again as they do is yellow. Press one, or `The slowest`, and
it stands still: what that very picture did, from left to right, and below it what took longest. `measure "name":` in the program makes a piece
of it. `Go on` goes on.

## Memory

What the program's own values take, and how many things the card keeps. That it goes up and down is as it should be. What tells of a
fault is the least it has been in each ten seconds: when that has only risen for four minutes, it says so here and in Worst, and the log says it also when the tools are shut.
`Mark` tells what is another since then: mark, open a level, leave it, and see what was left behind.

## Log and Values

The last lines of [`log`](../../log/README.md), the newest first, to search in. A press copies the file and the line. Values is what
[`palette`](../../editor/docs/palette.md) shows: every `dial`, and how much each layer says.

## Watch out for

- Only what is made with `ui` has parts. What a program draws itself with `gpu` or `render` is a picture to the tools.
- While Worst or Time is shown the program is recorded, which costs a little.
- A program without a window has no F12: `orbit run --record` tells what it did.
- It makes `orbit run` build more. A program that only has a menu takes about four times as long in the compiler.
