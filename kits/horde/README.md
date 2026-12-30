# horde

A battle by the hundred. Knights hold a line, rotlings pour down on it, and in the middle comes their king.

```orion
use horde

learn_battle(edit fx)                                                                       # once: `fx` is a `Vfx`
edit fight = battle(vec3(0, 0, 0), vec3(0, 0, 1), ground, knights: 60, rotlings: 260)    # where, and which way the horde comes from
fight_on(edit fight, ground, 1 / 60)                                                       # a step
burns(edit fight, edit fx)                                                                 # once for each picture, before `stir`
draw_scene(edit r, v, scene + fighters(fight, v.eye.from))
```

- **Whoever plays is in it too**: `guest_at(edit fight, at)` before each step, and they go for it as for any knight, three at a time. What strikes at it
  is in `fight.struck`. `foes_near` says who a blade reaches, `cuts` lets it, and `chills` has frost take them.
- **It is heard**: `fight_heard(edit fight, ear, 34)` says what has happened near one since it was last asked (`swings`, `hits`, `falls`, `casts`, `bursts`, `slams`
  and who did it), for the game to play with sounds of its own, and `din_of` how much of a fight there is, for the roar far off.
- The same steps give the same battle every time, so it can be measured.
- **It has a beginning and an end**: the hosts look at each other, three waves come with a breath between them, the king comes with the last, and when
  he falls it is won (`fight.stage`). `begins_anew` starts it over. With `rages: true` it is at its worst from the first step and never ends, for a film
  or to measure.
- The figures are Orion's own, made by [`tools/wilds`](../../tools/wilds/README.md). They move by Quaternius' animation libraries (CC0).
