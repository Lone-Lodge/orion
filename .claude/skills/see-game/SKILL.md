---
name: see-game
description: See, film and ask a game made with Orion without a person at the screen, and prove that a change shows - stills, films, flicker, a running game in words, made-up players. Use after any change to how a game looks, moves or plays, when a picture is black, when something flickers or jerks, or when the user says "show me", "take a screenshot", "it looks wrong", "visa", "ta en bild", "ser konstigt ut", "det blinkar".
---

`check` and `test` do not draw. A change that is to be seen is not done before a picture of it has been looked at.

## Before the first picture
A computer without a graphics card needs a program that does its work: `apt-get install -y mesa-vulkan-drivers`.
`orbit` is `dist/orbit.exe` here. Run it in the folder of the game.

## Steps
1. **A still**: `orbit run -- still 1280 720 build/seen_ name`. Names are those in the game's `stops()`; without any it is the start.
   With `hud` last, what the game shows over its picture is there too.
   Read the `.png` yourself before you show it or say that it works.
2. **The same place before and after**: take the first still before you change anything. Put both beside each other for the person.
3. **No stop for what you made?** Add a `Stop` to `stops()` that puts the game there, so that it can be seen again tomorrow.
4. **Movement**: `orbit run -- watch 2 640x360 name`. It says what leaps, jerks and stands still, and leaves pictures in `build/watch`.
5. **Flicker and trails**: `orbit run -- flaws still computer name`. It names the part of the drawing that it comes from.
6. **Is it playable?** `build/<game>_cli.exe players 0 1 100 60 build/players`: a hundred made-up players for a minute each, and where they fell,
   got stuck or never came. It needs somebody with `player = 1` in a scene with things in it.

After the first `orbit run`, `build/<game>_cli.exe still ...` takes the same words and builds nothing. It is the old code until you build again.

## A game that runs
Start `orbit run` in the background (under `xvfb-run -a` without a screen), wait until `orbit ask state` answers, and then:

| | |
|---|---|
| `orbit ask things`, `orbit ask see hero` | what there is, and what it has now |
| `orbit ask picture before` | `build/pictures/before.png` |
| `orbit ask change lamp light.reach 8` | writes it in the scene, checked; `undo` takes it back |
| `orbit ask pause`, `step 60`, `back 120` | time |
| `orbit ask help` | the rest, as in `orbs/live_link/docs/live_link.md` |

Stop what you started. On the person's own computer `orbit mcp` gives the same as tools (`orbs/live_link/docs/mcp.md`).

## Gotchas
- At most two games at a time are drawn without a card: each takes gigabytes of memory.
- The first build of a game takes one to two minutes on four cores, a still of a small one half a minute after that.
- A picture from a software card tells of forms, colours and light. It tells nothing of speed, and some faults show on a real card only.
- `orbit check` does not see that a look gets other data than it asks for. The game stops at its first picture.
- Small pictures hide small letters: look at a screen or a menu in at least 1280 x 720.
