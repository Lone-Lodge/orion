# wilds

Nature as it was recorded, for the [sound places](../ambience/README.md) of a scene.

```orion
ambience_sounds(wild_sounds())      # once, when the game begins
```

and every `sound_zone` with one of these beds is heard as the real thing:

| bed | what | seconds | ears |
|---|---|---|---|
| `wind` | wind over open land | 22 | 2 |
| `rain` | steady rain | 18 | 2 |
| `brook` | a small stream over stones | 16 | 1 |
| `shore` | waves on a coast | 32 | 1 |
| `fire` | a camp fire that crackles | 26 | 1 |
| `drips` | water that drips in a cave | 34 | 1 |
| `crickets` | on a summer evening | 10 | 2 |
| `birds` | several in a wood | 29 | 2 |
| `robin` `finch` `thrush` | one of them, with long rests | 16 | 1 |

| `firs` | wind through tall firs, made and not recorded | | 2 |
| `crowd` | a square full of people talking | 24 | 2 |

`wild_call("howl")` is an animal or an old tree, once and another each time: `howl` `growl` `snarl` `yelp` of a wolf, `snort` `blow` `neigh` of a horse, `bark` of a
frightened deer, `caw` `owl` `woodpecker` `creak` `twig`. They are written as text in [`calls.tune`](calls.tune), and nothing of them is recorded.

They go round without a seam, lie at the level of the beds the engine makes by itself, and none that plays at once with
another goes at quite the same pace. All of them add 1.9 MB to a game, and `ambience_sounds({"wind": wild_wind(), "birds": wild_birds()})` only those two. They are unpacked when they are asked
for, some 3 MB of memory for each and a twentieth of a second, so a game with all of them makes them beside the game with `there` of [`soon`](../soon/README.md). `wild_fire()` is one of them as a sound of its own, for `play_at`.
`claps()` is thunder, for `new_voices` in [`thunder`](../thunder/README.md).

The three birds are singers cut out of one recording. The names tell them apart; they do not say what species sings.

## Who recorded them

All are CC0 1.0: free for anything. Nobody has to be named, and we thank them.

| | recording | by |
|---|---|---|
| `wind` | from freesound.org | felix.blume |
| `rain` | from opengameart.org | Ylmir |
| `brook` | 100 CC0 SFX #2, opengameart.org | rubberduck |
| `shore` | Ocean_coast_04_092025_0659AM, freesound.org/s/827530 | YevgVerh |
| `fire` | fire small campfire crackling, freesound.org/s/637523 | kyles |
| `drips` | Water Dripping in Cave, freesound.org/s/177958 | Sclolex |
| `claps` | Thunderstorm 1, freesound.org/s/278867, and one from opengameart.org | Sandermotions, rubberduck |
| `crickets` | from opengameart.org | Wolfgang_ |
| `birds` `robin` `finch` `thrush` | from opengameart.org | isaiah658 |

`crowd` is 44 voices of the orb [`voice`](../voice/README.md), made by `tools/crowd.or`, so nobody was recorded.

`tools/nature.py` cuts them.
