# company

What people do with each other: haggle over a table, talk in turns, weigh, hand over, listen and clap. On top of
[`throng`](../../ai/docs/throng.md), whose spots say what each of them does.

```orion
edit c = new_company(town_plays(), w, wares, town_trades())
takes_trade(edit c, who, "seller")

stroll(edit t, dt)
at_work(edit t, edit w, dt)
keep_company(edit c, t, edit w, dt, 14.5)      # half past two
cue_of(c, who)                                 # what that one does, sees, reaches for and holds
```

`villagers` shows a `Cue` on a body by itself: `go_about(.., some(c))`.

## Who does what, in which order

```
by weight: seller is sell, buyer is buy, other is buy?
    buyer point at wares 1.8
    seller takes ware 1.5
    seller weighs ware 4.5
    ? other talk at buyer 2.5
    buyer pays seller 2
    seller gives ware to buyer 2
    buyer leaves
```

- **The first line** says who takes part, by what is done at their spots. `buy?` is one it goes without, and `watch*` all round about.
- **Each line after it** is who, what, at whom, and for how many seconds. A `?` before it: only now and then.
- **`takes` `weighs` `shows` `gives` `pays` `lays` `stows` `leaves`** move a thing from hand to hand. Every other word is a
  movement of the body, such as `talk`, `nod`, `point`, `clap`.
- **What they look at**: `wares`, `ware` in somebody's hand, `nothing`, or one of them.
- A line that is wrong stops the program with its number and why.

## What each does by the hour

```
seller:
    6 to 19 sell
    19 to 22 sit, talk, buy
    22 to 6 home
    calls buy
```

`calls buy`: with nobody before the table it calls over one who stands near with nothing to do. `home` is a spot with
`inside`: they go in by the door and are gone until morning.

## Who comes by

`w.guests` of the throng is who the game moves itself. They look at a guest, and some nod or call. With `armed` they stop
what they are at and look for as long as the sword is out.

| | |
|---|---|
| begin | `new_company` `town_plays` `town_trades` `takes_trade` |
| each step | `keep_company` |
| ask | `cue_of` `in_company` |
| text of your own | `read_company` `read_trades` |
