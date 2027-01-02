---
name: speed-up-game
description: Find and mend what makes an Orion game slow, stutter, grow in memory or build slowly, by measuring first. Use when a game lags, drops pictures, stops for a moment or takes too much memory, when speed_test, flaws_test or memory_test is red, or when the user says "it lags", "low fps", "make it faster", "det laggar", "för långsamt", "hackar", "bättre prestanda".
---

Measure, change one thing, measure the same again. What looks dear in the code is seldom what takes the time.

## Steps
1. **What is it?** With the game running: `orbit worst`. It lists the worst first, with file and line, for the card and the program each.
2. **Which of the two?** A picture has 16.67 ms. What the slower of card and program does is what counts.
   - the program: `orbit run --times game.or` gives each function, and `measure "find paths":` round lines of your own gives them a name
   - the card: `--times` too. Pixels cost when a smaller window helps, corners and lists when it does not
   - a stop now and then: `a stop` in `worst`, mostly something that is made while one plays. Make it before the start
   - memory: what `worst` says is copied in every picture
3. Mend the first line of the list, and only that.
4. Measure again in the same place, and say both numbers, with the card they were measured on.
5. `orbit compare` holds the last two runs with `--record` beside each other.

## What mostly helps
- Ask for less: `every 0.5 seconds`, `when life changes`, `near(..)` in place of `all(..)`.
- A system that changes only its own thing goes on all cores. One that changes a singleton, logs or writes a slot does not.
- `keep_data` for what stands still, `data` for what moves. One long list and not many short.
- `mixed` models in one list, `coarser` or `fine_model` for what is far off, `from` and `until` for what need not be drawn.
- `quality("crowd", ..)` gives the one who plays a level, and costs one line.
- `docs/ENGINE.md`, "How fast it goes", and `orbs/render/docs/render.md` have the rest.

## In this repository
`bash tools/speed_test.sh showcase` holds what a picture costs against `tools/speed.txt`. `--write` moves the limit: only when the cost
is meant, and say so in the pull request. `#Perf` in its text measures before and after.

## Gotchas
- Without a graphics card (`llvmpipe`) milliseconds say only more or less. A promise of pictures a second needs the card it is for:
  ask the person to run `orbit worst` there, or run it on their computer if this thread can.
- Measure with nothing else running, and not while filming.
- Faster may not be seen: take a still before and after (`see-game`), and `flaws` when light or shadows were touched.
