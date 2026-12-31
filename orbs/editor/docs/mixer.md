# mixer

How loud each group of sounds is and what it goes through, written in the scene and changed on the editor's desk while one listens.

```
thing sound:
    thing everything:
        mix.compress = 0.2
    thing music:
        mix = (loud: 0.7, room: 0)
    thing steps:
        mix = (high_pass: 80, reverb: 0.1)
    thing combat:
        mix_mood = 0.6
        thing music:
            mix.loud = 1.3
```

A thing with `mix` is the group that is called as the thing, and `everything` is all that is heard. A game on [`engine`](../../engine/docs/engine.md)
says which group a sound is in where it plays it, and that is all it does:

```orion
send(edit world, PlaySound{sound: footstep(gravel, 1), at: some(at), group: "steps"})
```

| in `mix` | |
|---|---|
| `loud` | 1 as it was made, 0.5 is 6 dB less |
| `high_pass` `low_pass` | lets through what is over, or under, that many swings a second |
| `compress` | evens out what is loud and what is faint, 0 to 1 |
| `echo` `echo_seconds` | how much comes back, and after how long |
| `reverb` `reverb_seconds` | how much it rings in a room of its own, and for how long |
| `room` | how much of it is heard in the room one stands in: 0 for music |
| `gives_way_to` `leaves` | a group that brings it down to `leaves` while it is heard, as speech does with music |

They come in that order, and what is not said changes nothing. What the one who plays has chosen under Settings lies over it, so a compressor
works the same however low they have turned it.

**A mood** is a thing with `mix_mood`: the seconds it takes to come and to go. What stands under it says only what is to be another meanwhile, and a `mix` on
the mood itself is of everything. The game says which one it is, `sounds.mood = "combat"` in a system with `edit sounds: Sounds`, and `""` is none. One called
`menu` comes by itself while the menu is open.

A mixer is the whole game's: it stands in `start.scene`, and holds in a scene that says nothing of the sound. A thing with `hidden = true` does not count.

## The tool

**Mixer** has a row for each group that has been heard or is spoken of in the scene.

- Pull its line to turn it up and down. Beside it is how loud it is in each ear now: yellow is as loud as the speakers can do.
- **S** listens to that one alone, and **M** does not hear it. Neither is written in the scene, and both are over when the tool is put away.
- Press the name for what the group goes through.
- Along the top are the moods. The one that is pressed is heard, and what is pulled then is of that mood alone. Names are grey that it says nothing of.

All of it is in the scene's file at once, and Ctrl Z takes it back.

| | |
|---|---|
| from a scene | `MixThing` `mixer_from` |
| once a picture, before `speak` | `mixer_turn` |
| the tool | `mixer_tool` `is_mixed_by_scene` |

A game with a loop of its own calls `mixer_turn(edit speakers, mixes_in(things))`, where `mixes_in` is in `engine`. Without scenes at all there is `set_mixer`
and `set_moods` in [`sound`](../../sound/docs/sound.md), which does the work.
