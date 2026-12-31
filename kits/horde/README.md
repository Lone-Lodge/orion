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

## Where the figures are from

[`tools/wilds`](../../tools/wilds/README.md) gives each its bones, movements, weapons and colours. They move by Quaternius' animation libraries (CC0). The bodies
are models that others have made and let anybody use when they are named ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). All of them are changed here:

| Figure | Model | By |
| --- | --- | --- |
| robber | [Medieval Guard](https://sketchfab.com/3d-models/ca548172f0984660bc4213b9404284fa) and [Bastard Sword](https://sketchfab.com/3d-models/0bb3279d41d248d59ec62bad4b6d3104) | r.taylor, avhatar |
| brute | [Viking/Medieval Game Character](https://sketchfab.com/3d-models/a9e99a47d2a24957ab6c08c9e57ad48c), with the helm of the knight | CGenesis, Andywoodhead |
| knight, knight_far | [Saxon Warrior](https://sketchfab.com/3d-models/95bf19fa8edd42b99ec2be9f1dce4b11) | Andywoodhead |
| rotling | [Possessed undead](https://sketchfab.com/3d-models/7394bdf26d664810b42b83153411cf74) | giantSwing |
| gnarl | [Wendigo](https://sketchfab.com/3d-models/28dea1b1f0eb4e348ab8a8afeae1b5ab) | DannyAg |
| reed | [Hybrid](https://sketchfab.com/3d-models/39c8e26e9a9d4fca92d2dbaa1f671c81) | Robin.Mikalsen |
| king | [Demon Warrior & Axes of Agony](https://sketchfab.com/3d-models/600fabed95e74d0ab17c2900f6df92da) | Pebegou |
