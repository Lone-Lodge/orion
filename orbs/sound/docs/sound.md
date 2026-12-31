# sound

Sounds written as Orion code, and recorded ones. A stone wall and a wooden house sound as
they do because of what they are made of and how large they are, with nothing recorded.

```orion
edit s = new_speakers()
_ = play_at(edit s, struck(stone(), vec3(1, 0.5, 0.5), 4), vec3(3, 0, 0))

wind = low_pass_by(noise_sound(1), within(drift(2, 0.5), 200, 900))
_ = play(edit s, wind, 0.3)

speak(edit s)                       # once a turn of the game
```

- **A `Sound` is a value**: a short list of steps that says how it is made. Keep it, print
  it, send it, play it many times at once.
- **The same on every machine.** The same calls give the same samples, natively and in a
  page. `heard(edit s, 48000)` gives them without any speakers, so sound can be tested, and
  a kept `Speakers` can be played again from there.
- **It is made as it is heard**, about 45 ms ahead and more if the turns of the game are
  uneven. So a dial can be turned while the sound goes on.
- **Where it is heard**: `sound_outputs()` are the names of what is plugged in, and `hear_through("Headphones")` takes one of them.
  "" is the system's own, which also takes over when the chosen one is pulled out.
- **`speak` has it made on another core** where there is one, sample for sample the same. The game's `Speakers` say what is to be heard,
  and a helper keeps what sounding takes. `heard` makes it here and now. What `how_loud`, `beat_now` and `level_of` answer is a turn old.
- **`orbit` links in what it needs**, and a machine without speakers plays on in silence.
  A browser is silent until somebody has touched the page.

| | |
|---|---|
| where it comes from | `tone` `saw` `square` `noise_sound` `drops` `steady` `drift` |
| recorded | `recording_in` `kept_recording` `read_wav` `read_squeezed` `recorded` `looped` `looped_by` `recorded_by` `grains` `keyed_sound` `piece_of` |
| how it comes and goes | `swell` `beat` `when_told` `strength` |
| never twice the same | `vary` `one_of` |
| what is let through | `low_pass` `high_pass` `band_pass` |
| notes and beats | `counted` `pitch_in` `plucked` `held_notes` `each_beats` |
| put together | `blend` `shaped` `louder` `within` `moved` `fade` `smooth` `driven` `ring_sound` `string_by` `echo` `echo_by` `later` `later_by` `sides` |
| what things sound like | `struck` `knocked` `rubble` `footstep` `dragged` `rolling` `hear_rubs` of `material_of` `stone` `wood` `metal` `glass` `earth` `wetted` |
| the speakers | `new_speakers` `speak` `play` `play_at` `play_over` `is_playing` `hush` |
| while it is heard | `set_dial` `tell` `move_sound` `swap_sound` `beat_now` `play_on_beat` `listen_from` `set_headphones` `has_headphones` `how_loud` |
| groups and zones | `set_loud` `loud_of` `make_way` `group_now` `zone_at` `hear_zones` `much_inside` |
| the mixer | `Mixer` `Strip` `no_strip` `MixMood` `set_mixer` `mixer_now` `no_mixer` `set_moods` `mood_now` `listen_only` `watch_levels` `level_of` `group_names` |
| walls and rooms | `hear_walls` `met_wall` `bends_to` `set_room` |
| without speakers | `heard` `samples_of` `write_sound` `loudness_of` `lasts` `steps_in` |

**What moves it can be a sound too.** `tone_by`, `saw_by`, `square_by`, `low_pass_by`,
`high_pass_by` and `band_pass_by` take their pitch from another sound, and `within` makes
0 to 1 into the pitches you want.

**Dials** are what the game changes: `sound_dial("speed", 0)` in a sound, and
`set_dial(edit s, id, "speed", 12)` while it is heard. It glides there; `with_dial(sound, "speed", 12)`
begins there, for what is over at once.

```orion
define engine() -> Sound:
    turning = sound_dial("turning", 20)
    low_pass(driven(blend([saw_by(turning), square_by(within(turning, 0, 0.5))]), 3), 900)
```

**Events** are what the game says once: `when_told("horn", 0.05, 0.9)` in a sound swells up and dies
away each time the game calls `tell(edit s, id, "horn")`.

**Chance** is settled when a sound is played. `vary(0.9, 1.1)` is a number between the two and
`one_of([a, b, c])` one of the sounds, new each time `play` is called, so a hundred blows
are a hundred different ones. What was not picked costs nothing.

**A sound can follow another.** `strength(s)` is how strong `s` is just now, to open a filter or press
something else down with. `echo_by` and `later_by` take a time that moves, for chorus and tape.

## Notes

```orion
count = counted(sound_dial("tempo", 100))
line = Notes{notes: [Note{at: 0, long: 1, pitch: 220, hard: 1, often: 1}], beats: 4, seed: 1}
touch = shaped(noise_sound(1), plucked(line, count, 0.001, 0.008))
id = play(edit s, string_by(touch, pitch_in(line, count), 3))
```

All that is to keep time together takes the same `count`. A row of notes is one voice: a
chord is several. [`tune`](tune.md) writes all this from a text.

`swap_sound(edit s, id, other)` puts another sound in the place of one that is heard. It goes
on from the same beat with the dials as they are, and what the two have in common rings on.
`play_on_beat(edit s, blow, id, 4)` waits for the next bar of the music.

## Recorded sounds

```orion
door = recording_in(embed "door.ogg")
_ = play_at(edit s, recorded(door), at)
```

`recording_in` takes the bytes of an .ogg file (Vorbis) or a .wav, wherever they came from
([`assets`](../assets/docs/assets.md) reads them while the game goes on), at any rate. A file that is
wrong is silent, and the log says why; `read_squeezed` and `read_wav` hand you the reason instead. A recording is a sound as all others: put it through a filter, an `echo` or `later`,
play it where something is. `recorded(door, 0.8)` is slower and deeper, `looped` goes round
without a gap, and `looped_by(engine, sound_dial("speed", 1))` lets the game change its speed.

`recording_in` reads the file each time. `kept_recording("door", embed "door.ogg")` reads it once and keeps it, so it can stand in a system that is
asked for every picture.

`grains(take, place, speed)` makes a sound out of short pieces from one place in a recording: `place` goes from
0 to 1 and stands still if you like, and `speed` changes the pitch alone. An engine recorded once
from slow to fast becomes one that the game drives.

`keyed_sound(violin(), notes, count, 0.35)` plays notes on a recorded instrument. Eight of them, and how to make your own,
are in [`orchestra`](../../instruments/README.md).

`play` gives each ear its own side of a stereo recording. `play_at` mixes them, for there it
comes from a place.

An .ogg of more than ten seconds stays squeezed in memory and is unpacked by
[`ogg`](ogg.md) as it is heard, for about half a per cent of a core. Three minutes of
music take some 3 MB that way, and 30 MB as a .wav. Shorter ones are unpacked at once.

## What things sound like

`struck(what, size, speed)` takes a size in metres and the speed of the blow. A long plank
is deeper than a short one and a thick one higher than a thin, by the same laws as real
ones; stone is dull because it swallows its swings, and metal rings because it does not. A
harder blow is brighter, not only louder, and one in the middle is not the same as one at
the end. `rubble` is many such pieces.

```orion
floor = material_of("gravel")                      # the name the picture has for it, too
_ = play_at(edit s, footstep(floor, 0.8), at)
_ = play_at(edit s, knocked(wood(), size, floor, 3), at)
hear_rubs(edit s, rubs)                            # all that slides and rolls, once a turn
```

`material_of` knows some twenty names (`material_names()`), and one it does not know is stone. Two things
are heard in each: the shoe and the floor, the crate and what it falls on. Loose ground gives way
and crunches, `wetted(floor, 0.7)` splashes. `dragged` and `rolling` have the dials `speed` and `press`.
[`clatter`](clatter.md) does all of it from what happens in `physics`.

A material of your own is a `SoundMaterial{..stone(), rings: 2}`: how fast sound runs in it, how it swallows its
swings and how long it rings, how soft and rough it is, what it weighs, how much sound it
takes away as a wall, and how loose, gritty and wet it is.

## Where it is heard

One thing is as loud as it was made at a metre, half that at two, duller farther off, and
arrives when sound would. `listen_from(edit s, at, right)` is the ears, `set_room(edit s, 2, 0.3)`
the room. A thousand can play at once, and the 64 loudest where one stands are made. The others, and what is too faint to hear at
all, cost next to nothing until one comes nearer. A lone fire in a field of four hundred is heard when one stands by it.

Everything is turned down together rather than crackle, and never goes over a decibel under the most there is, between the samples
too. `loudness_of(heard(edit s, 48000 * 30))` says how loud it all is as television and consoles reckon it: `lufs`, `range` from the
quiet to the loud, and `peak`. A game for a console or a computer lies near -24, one for a phone near -17.

What rushes past is higher as it comes and lower as it goes: call `move_sound` once a turn, and
`listen_from` for ears that move. A third way, `up`, is where the top of the head points when it is not straight up. A leap of more than 8 metres in a turn is a cut and changes no pitch.

`play_over` is what is heard from all of a place and not from a point, as a sea or a crowd: around you when you
are in it, and from its nearest edge when you are not.

## Groups

```orion
song = play(edit s, music, 0.6, "music")
set_loud(edit s, 0.5, "music")                     # what the player chose; without a name it is everything
make_way(edit s, "music", "speech", 0.3)           # down to 0.3 while anybody speaks
```

A group is a name given when a sound is played. One that makes way goes down by how loud the other is heard,
quickly down and slowly back, and `group_now` says where it is. What is at 0
is not made at all, so it takes no time. A [`settings`](../../ui/docs/settings.md) file says it for each group.

## In headphones

`set_headphones(edit s, true)`: what has a place is heard from in front, behind, above and below, and not only from one side to the other. Each ear hears it a little
later or sooner, and coloured as a head and an ear do it. It is for headphones only: with loudspeakers one's own ears do the same, and twice is wrong. It costs about 0.2 % of a
core for each sound that has a place. What has none, as music, is as it was.

The measurements are of the dummy head KEMAR, by **Bill Gardner and Keith Martin at the MIT Media Lab**, 1994, free for any use when they are named. `tools/ears.py` makes
`assets/ears.bin` of them.

## The mixer

```orion
set_mixer(edit s, Mixer{
    strips: {"music": Strip{..no_strip(), loud: some(0.7), room: some(0)}, "steps": Strip{..no_strip(), reverb: some(0.1)}},
    moods: [MixMood{name: "under water", seconds: 0.35, strips: {"": Strip{..no_strip(), low_pass: some(450)}}}]})
set_moods(edit s, ["under water"], "place")        # and [] when one is up again
```

A strip is what a whole group goes through: a filter, a compressor, an echo and a reverb of its own, and how much of it is heard in the room.
`""` is all of it. A mood says only what is to be another for a while, and glides there. `set_loud` is what the one who plays has chosen and lies over it all.
Where nobody calls `set_mixer` every sample is as it was without it.
[`mixer`](../../editor/docs/mixer.md) has it as text in the scene, and as a tool in the editor.

## Zones

```orion
cave = Zone{..zone_at("cave", vec3(34, 2, 0), vec3(10, 6, 8)), soft: 2, bed: [drips],
            room: some(Rings{seconds: 2.6, wet: 0.5, dull: 0.3}),
            mix: [Mix{group: "rain", loud: 0.1, clear: 0.2}]}
hear_zones(edit s, [forest, cave])                 # once a turn, after `listen_from`
```

A zone is a box in the world with a background (`bed`), a room and what it does to the groups: how loud they are and how
much of their high pitches is left. It comes little by little over the last `soft` metres, and where two lie over
each other the later in the list counts. Leave out `room` and `hear_walls` goes on telling how it rings.

## Walls and rooms

```orion
walls = [Wall{at: vec3(0, 1.5, 0), size: vec3(4, 3, 0.2), turned: quat_none(), what: stone()}]
listen_from(edit s, ears, right)
# once a turn, before `speak`
hear_walls(edit s, (from: Vec3, way: Vec3, far: f32) -> maybe Met: met_wall(walls, from, way, far))
speak(edit s)
```

`hear_walls` asks the game one thing: what does a line meet? `met_wall` answers for a list of
boxes, and a game with [`physics`](../../physics/docs/physics.md) answers with `ray`. From that comes:

- **What a wall lets through.** Little through stone, more through wood, and the bright goes first.
- **The way round.** A sound behind a wall is heard from the door, as dull as the way is bent and as
  faint as it is long. `bends_to` says where it turns.
- **The room.** Its size and what it is made of give how long it rings and how dull; out of doors
  almost nothing comes back. `set_room` is for a game that would rather say so itself.
- **The echo.** A cliff far off answers after the time that sound takes there and back.

A few lines a turn are enough, for what they find is kept. Among a dozen walls it costs
0.1 to 0.2 ms a turn, and nothing for a game that never calls it.

## What it does not do

- Plan a sound as boxes and wires in a window. It is text, and [`tune`](tune.md) can be changed while it is heard.
- Read .mp3 or Opus. Save them as .ogg (Vorbis) first.
- Sound that goes through water, or shaped after the listener's own head.

Proven by the tests in `lib.or` and `tools/sound_test.sh`.
