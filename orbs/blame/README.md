# blame

What is slow or wrong in a program that runs, the worst first, and the file and line where to mend it.

F12 shows it as **Worst** in every program that is worked on ([`devtools`](../devtools/README.md)). For who reads and does not see:

```sh
orbit run game.or          # and while it runs, from another terminal:
orbit worst                # every program that runs here now
orbit worst "by hand"      # the one with that in its title
```

```
By hand, the card's name, 1720 x 641
23 pictures a second. Each picture: the card 41.2 ms, the program 3.1 ms. There are 16.67.
1. error | said | wolf, No way home | orbs/wolf/lib.or:3
2. 14.8 of 255 | picture | flicker, from shadows, at start when it turns, as on a computer | orbs/render/render.or:537
3. 11.4 ms | card | paint land 1720x641, 2 times | orbs/weather/climate.or:115
4. 64 ms | a stop | make a look ready, otherwise 0.02 ms
5. 1.9 ms | program | find paths, 3 times | orbs/wolf/lib.or:88
```

The numbers here are made up, to show each kind of line.

| | |
|---|---|
| `card` | what one look or one work takes by itself on the card, and where its shader is written |
| `program` | a `measure "name":` without those that lie in it, so what you want to see is one line of your own |
| `a stop` | a measure that once took longer than a whole picture may, though it is mostly quick |
| `picture` | what flickers and trails, from the last `orbit run game.or -- flaws` ([`flaws`](../flaws/README.md)) |
| `memory` | MB a minute, when what the program keeps has only grown for four minutes |
| `said` | errors and warnings of [`log`](../log/README.md) |

After the list `orbit worst` says which lines take memory in every picture, the most first: those that **copy** a list or a table because
the one that is changed lies under another name too, those that make something new, and those that do it in work aside. `orbit run --record`
tells the same at the end, of the last pictures it drew. Nothing under 10 kB a picture is told.

Errors come first, then memory, what flickers and stops, and then time. The card and the program work at the same time, so what the slower of them does
comes before what the quicker does.

## In a page

A page with a meter (`data-meter`) and a database tells it by itself once, half a minute into each visit, as `worst` in `numbers/<visit>`. It is asked
for again with `{ what: 'worst' }` in `asks/now`, and in the browser's console with `await orionMeter.blame()`. A page that is handed over, without
`--live`, tells of the card only.

## In a program of your own

| | |
|---|---|
| `faults_now(rate, grows, flaws)` | all of it, `Faults`, for one who calls it for some pictures while something is recorded |
| `look_for_faults(speed, measured, said, rate, grows, flaws)` | the same of numbers you have |
| `faults_text(faults, title, card)` | as above |
| `keep_flaws` `flaws_kept` | what `-- flaws` found, from one run to the next |
| `worst_turn(title, folder, step, grows)` | once a picture: hears `orbit worst` |

## Watch out for

- While it measures, every second picture that is timed draws each look in a pass of its own, so those are a little slower than the others and their sum
  is more than the whole. The whole is of the pictures as they are.
- On a telephone a pass costs more to begin, so the parts are farther from the truth there.
- A Mac tells nothing of its card yet, and neither does a browser without `timestamp-query`.
- What one shader takes says where to look and not why: `Measure all` in the meter leaves out one function of it at a time.
