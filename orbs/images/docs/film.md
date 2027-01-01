# film

What a film shows of how things move, for who cannot look at one: some lines of text, and two small pictures.

```sh
orbit watch film.mp4                  # any film, as one from another game
orbit watch film.mp4 12 15            # only the seconds 12 to 15
orbit watch 5                         # five seconds of the game that runs here, while you play it
orbit run game.or -- watch 4          # without a window: from the start, straight ahead for four seconds
orbit run game.or -- watch ride2 4    # from one of the places that the game names in `stops`
```

```
300 pictures in 10.0 s, 30 new ones a second. What is seen goes 0.12 of the width a second
the picture stands still 2 times, longest at 9.40 s for 100 ms, 3.40 s for 100 ms
2 places leap, the worst first
1 | 1.23 s | 64,71 % | 2.4 % of the picture | darker, 31 of 255, 3 times | straight light and shadows
2 | 2.60 s | 12,48 % | 0.8 % of the picture | another shape, 22 of 255 | its form
```

`_leaps.png` has the worst of them just before and just after, two leaps in a row, and `_film.png` twelve pictures evenly through the film.
Both lie in `build/watch`. Ask for a shorter time to see a movement closer.

| | |
|---|---|
| `leaps` | what is another from one picture to the next though nothing round about it is, and does not move there. Shadows that pop, forms that are swapped, lamps that blink. What moves, glitters or is uncovered does it in every picture, and is not counted |
| `64,71 %` | the middle of it, from the left and from the top |
| `and straight back` | it was as before in the next picture |
| the last words | which part of the drawing leaps there too. Only the game itself knows it, and a file with a film does not |
| `jerks` | the whole picture goes much farther or shorter than in those round about |
| `stands still` | the same picture is there longer than the others while things move |

`orbit run game.or -- watch` takes a size, `1280x720`, the words `still`, `turns` and `aside` for something else than to go ahead, and
`late` and `telephone` as [`flaws`](../../profiling/docs/flaws.md) does. An AI has the tool `watch` in [`orbit mcp`](../../live_link/docs/mcp.md).

| | |
|---|---|
| `new_film(wide, high)` `film_turn(edit f, pixels, at)` | a film of your own, a picture at a time |
| `film_told(film_said(f))` `film_leaps` `film_strip` `film_kept` | what was in it |

## Watch out for

- A film is judged 320 pixels wide, so what is smaller than eight pixels by sixteen there is not seen.
- What comes softly, over several pictures, is no leap.
- Where the eye goes so fast that a thing is more than fourteen of those pixels away in the next picture, it is not found again.
- To film a running game takes some milliseconds of each picture, so do not measure its speed meanwhile.
- A file with a film takes ffmpeg.
