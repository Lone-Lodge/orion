# ambience

Places that sound: a cave that drips and rings, a brook, a room with a hum, the air under water. Each is a box in the scene, drawn by hand in the picture.

```
thing cave:
    at = (4, 0, -6)
    sound_zone = (size: (8, 4, 6), bed: "drips", room: 2.4, mood: "under_water")
```

A game on [`engine`](../engine/README.md) has it by itself: nothing is written in its code.

| in `sound_zone` | |
|---|---|
| `size` | the box in metres. It stands on the thing's `at`, and is moved, turned and grown with it |
| `bed` | what is heard in there, and from its edge by who stands outside: `wind` `rain` `drips` `brook` `shore` `fire` `crickets` `birds` (or one of them: `robin` `finch` `thrush`) `hum`, or one of the game's own |
| `loud` | 1 when nothing is said |
| `group` | which group of the [`mixer`](../mixer/README.md) it is in: `places` when nothing is said |
| `room` | how many seconds it rings in there, for all that is heard, and `wet` is how much of it |
| `mood` | a mood of the mixer, for as long as one is in there |
| `soft` | over how many metres inside the edge all of it comes: 1 when nothing is said |

## Sound places

The tool on the editor's desk (F1). Press **Draw a place** and pull a box over the ground. The rest is chosen on the desk while one listens: the sound, how loud, how high the
box is, how long it rings, and which mood. While the pen is in the hand the edges of all places are seen in the picture, and a corner of the chosen one can be pulled. A press in a place
chooses it. The list says how far in one is.

## Sounds of the game's own

```orion
# the real thing instead of what the engine makes, from the orb `nature_sounds`
ambience_sounds({"wind": wild_wind(), "birds": wild_birds()})
ambience_sounds({"market": looped(recording_in(embed "sounds/market.wav"))})
```

Said once when the game begins. They are among the others in the tool.

| | |
|---|---|
| in a scene | `SoundZone` |
| for a game with a loop of its own | `ZonePlace`, `ambience_turn` once a picture after `listen_from`, `ambience_seen` for the edges |
| the sounds | `ambience_sounds` `ambience_names` |
| the tool | `ambience_tool` `AmbienceGround` |

## Watch out for

- **A game that calls `hear_zones` itself** says all of its zones there. The two do not go together.
- **Where two lie over each other** the later one in the file decides how it rings.
