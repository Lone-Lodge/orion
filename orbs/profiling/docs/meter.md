# meter

How fast a game goes, in a corner of it, so that whoever sees it lag can say what it is.

```orion
type Wish: open_meter

loop did in ask(edit g.ui, s, screen([pinned(top_right, frame_meter(g.is_open, open_meter))])):
    choose did.what:
        open_meter then: g.is_open = not g.is_open
```

Closed it is only `60 fps`, small, right on the picture with nothing behind it. A press opens it: the card, how long the
program works on each picture and on the worst of the last second, how much of it goes to telling
the card what to do, how much is drawn, how large, and which parts of the picture the card works the longest with.

It says the same as the meter of a page (`<canvas data-meter>`), which is made in
`runtime/orion_screen.js`, so that a program and its page can be compared. What stands in `data-built` on the
canvas is shown in it when it is open, so that one can tell which build it was. In a page this one
is an empty place. On a Mac the numbers are not known yet.

Whoever plays chooses whether to see it: a game on [`engine`](../../engine/docs/engine.md) has it in its menu under Settings,
**Show the speed**, also in a page, and keeps what was chosen. A page begins with it when it has `data-meter`, and
`data-meter="hidden"` begins without. In a program of your own `show_page_meter(false)` hides the one of the page, and
`orionMeter.see(false)` does it from the page itself. The numbers below are sent just the same.

The card's own times are measured only while it is open, for one picture in eight. A phone's card
sets its speed after what it has to do, so when there is little of it the times look longer.

## Numbers that come by themselves

A page that is an artifact with a database (`db`) writes there what its meter knows, every ten seconds, and says so in the open
meter. Whoever works on the page reads it there and need not ask for a picture of the screen:

| | |
|---|---|
| `numbers/<visit>` | the card, the browser, the screen, a row for each ten seconds, and each pass of the card in `now.passes` as `[lower fourth, middle, how many]` |
| `asks/now` | written by who wants to know more: `{seq: 7, list: [{what: "measure"}, {what: "picture"}]}`. It stands for each new visit until another is written, and an empty list ends it |
| `answers/<seq>-<visit>` | what came of it |
| `pictures/<seq>-<visit>-<number>` | a picture that was asked for. The answer says only which |
| `own/<name>-<visit>` | what the page itself added, `orionMeter.send("mark", {times})` |

`what` is `dials`, `dial` (`name`, `to`) and `compare` (`name`; each value in turns, see [`dial`](../../live_link/docs/dial.md)), which wait up to a minute (`wait`) for a dial whose line has not run yet, `record` (what the program itself measures, counts and says for `seconds`, see [`log`](../../log)), `watch` (`seconds`), `measure`, `whole` (a minute), `picture` (`wide`), `text`, or `call`, which calls one of the
page's own functions (`name`, `given`), so that two ways of drawing can be compared. Other programs on the same card only
make times longer, so the lower fourth is the one to trust.
