# flaws

Finds what flickers and trails in the pictures of a game, and which part of the drawing it comes from.

A game made with [`engine`](../../engine/docs/engine.md) needs nothing more:

```sh
orbit run game.or -- flaws                     # as on a computer and as on a telephone
orbit run game.or -- flaws telephone           # only the one
orbit run showcase.or -- flaws 1.4 computer    # only one place, in a game that names its places
```

It opens no window. The light gets time to come to rest, and then the eye stands still, walks and turns, and what
the game itself moves is moved. Only what is wrong is printed:

```
computer | 1.4 | pulls | flicker 14.77 at 45,3 % mean 5.66 | trail 17.07 at 8,97 %
computer | 1.4 | pulls | flicker from bounced light: 14.77, 0.05 without bounced light. The card's time 190 -> 111 ms here
computer | 1.1 | ok
```

| | |
|---|---|
| `flicker` | light that goes up and down on something even, as a wall. Under 0.6 of 255 nobody sees it |
| `trail` | how far the picture is, in the moment all stops, from what it becomes when it has come to rest |
| `shimmer` | thin things and edges that are never at rest though nothing moves |
| `blinks` | how many of a million pixels leap from one picture to the next and straight back. The only one that counts lit windows, lamps and edges |
| `at 45,3 %` | the worst square: so far from the left and from the top |
| `mean` | the same for all squares. High when the whole picture blinks |
| `from` | parts are left out one after another until it is less than half. The last one named is where to look |

The worst of it stands in F12, Worst, the next time the game runs, with the file and line of the shader behind it.

A picture of each fault, with the square in red and beside it what it came to, lies in `build/flaws`.

| word | |
|---|---|
| `all` | prints what is right too |
| `measure` | prints it all, and does not look for where it comes from |
| `film` | keeps every picture |
| `late` | as on a computer whose card cannot keep up: one pixel is drawn for four of the window. Most faults show only there |
| `still` `walks` `turns` `creeps` | only that. `creeps` is an eye that goes slowly |
| `blinks` | only counts `blinks` when all stands still and when the eye creeps, in half the time |

A game with several places to look at, or things to move, calls `find_flaws(engine, places, words)` itself, as
[`examples/showcase`](../../examples/showcase) does.

`bash tools/blinks_test.sh` counts `blinks` in whole games by day, at dusk and at night, and has a limit that never moves.
A game with a drawing of its own has to draw with `draw_tried`, or `late` and `telephone` change nothing.

## One part alone

The dial `picture` takes the picture apart while one plays: only the light, only the shadows, only dark corners, only light that
bounces. Turn it in the [palette](../../editor/docs/palette.md) (F2), or with `orbit ask dial picture shadows`. In code it is
`show_only("shadows")`, and `show_only("whole")` for all of it.

| | |
|---|---|
| `draw_tried(edit r, view, lists)` | `draw_scene` that listens to `show_only` and `try_as`. What `engine` draws goes through it |
| `try_as(Trial{like: "telephone", without: ["glow"], anew: true})` | draws as there, with that part left out. `as_it_is` is the usual |
| `parts` `parts_in(like)` `views` | the names |
| `judge(went, after, wide)` | flicker, trail and shimmer in pictures of your own, each from `grey(screen_pixels())` |

## Watch out for

- **The time is that of the card it runs on.** On a computer without one it is a program that does the card's work, and only
  tells more from less. Run nothing else meanwhile.
- **A software card does not show faults of a real one.** Run the same line on a computer with a card.
- The pictures are small, 320 x 180 and 180 x 320, so small letters shimmer more here than on a screen.
- Parts are left out one on top of the other, for light that bounces needs a hundred pictures to come back.
- Edges that crawl while the eye moves are not judged.
