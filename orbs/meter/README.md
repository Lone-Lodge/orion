# meter

How fast a game goes, in a corner of it, so that whoever sees it lag can say what it is.

```orion
type Wish: open_meter

loop did in ask(edit g.ui, s, screen([pinned(top_right, meter(g.is_open, open_meter))])):
    choose did.what:
        open_meter then: g.is_open = not g.is_open
```

Closed it says how many pictures there are a second. A press opens it: the card, how long the
program works on each picture and on the worst of the last second, how much of it goes to telling
the card what to do, how much is drawn, how large, and which parts of the picture the card works the longest with.

It says the same as the meter of a page (`<canvas data-meter>`), which is made in
`runtime/orion_screen.js`, so that a program and its page can be compared. What stands in `data-built` on the
canvas is shown beside it, so that a picture of the page tells which build it was. In a page this one
is an empty place. On a Mac the numbers are not known yet.

The card's own times are measured only while it is open, for one picture in eight. A phone's card
sets its speed after what it has to do, so when there is little of it the times look longer.
