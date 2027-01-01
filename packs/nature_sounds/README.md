# nature_sounds

Nature as it was recorded, for the [sound places](../../orbs/editor/docs/ambience.md) of a scene.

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
| `crowd` | a square full of people talking | 14 | 2 |

`wild_call("howl")` is an animal or an old tree, once and another each time: `howl` `growl` `snarl` `yelp` of a wolf, `snort` `blow` `neigh` of a horse, `bark` of a
frightened deer, `caw` `owl` `woodpecker` `creak` `twig`. `wild_calls_ahead()` as a game begins
unpacks them on another core. The deer is written as text in [`calls.tune`](assets/calls.tune), and the others are recorded.

Wind through tall firs is made and not recorded: `wild_firs()` in [`weather`](../../orbs/weather).

They go round without a seam, lie at the level of the beds the engine makes by itself, and none that plays at once with
another goes at quite the same pace. All of them add 2.3 MB to a game, and `ambience_sounds({"wind": wild_wind(), "birds": wild_birds()})` only those two. They are unpacked when they are asked
for, some 3 MB of memory for each and a twentieth of a second, so a game with all of them makes them beside the game with `there` of [`soon`](../../orbs/gpu/docs/soon.md). `wild_fire()` is one of them as a sound of its own, for `play_at`.
`claps()` is thunder, for `new_voices` in [`thunder`](../../orbs/weather/docs/thunder.md).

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
| `crowd` | freesound.org/s/260123, freesound.org/s/23640 | SpliceSound, kupper |
| `howl` | freesound.org/s/398430, freesound.org/s/399184 | NaturesTemper, genel |
| `growl` | freesound.org/s/261149, freesound.org/s/341178 | Chobiboko, pnthr |
| `snarl` | freesound.org/s/270590, freesound.org/s/341178 | michorvath, pnthr |
| `yelp` | freesound.org/s/155317 | Jace |
| `caw` | freesound.org/s/66763, freesound.org/s/346318 | Bidone, nielstii |
| `owl` | freesound.org/s/72718, freesound.org/s/415153 | nigelcoop, howebzar |
| `woodpecker` | freesound.org/s/434196, freesound.org/s/389304 | goinon, AlanCat |
| `creak` | freesound.org/s/95264 | Department64 |
| `twig` | freesound.org/s/354102, freesound.org/s/354103, freesound.org/s/322415, freesound.org/s/164472 | Bini_trns, Glitchedtones, Adam_N |
| `snort` | freesound.org/s/400702, freesound.org/s/184503 | ohmypro, madklown |
| `blow` | freesound.org/s/275388 | metaepitome |
| `neigh` | freesound.org/s/149024, freesound.org/s/385947 | foxen10, felix.blume |

The last thirteen come by way of the collection FSD50K (Fonseca and others, 2022), which says the licence of each clip; only those that are CC0 were taken.

`tools/nature.py` cuts the beds and `tools/calls.py` the calls.
