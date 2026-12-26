# sound

Sounds written as Orion code, and recorded ones. A stone wall and a wooden house sound as
they do because of what they are made of and how large they are, with nothing recorded.

```orion
edit s = new_speakers()
_ = play_at(edit s, struck(stone(), vec3(1, 0.5, 0.5), 4), vec3(3, 0, 0))

wind = low_pass_by(noise(1), within(drift(2, 0.5), 200, 900))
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
- **`orbit` links in what it needs**, and a machine without speakers plays on in silence.
  A browser is silent until somebody has touched the page.

| | |
|---|---|
| where it comes from | `tone` `saw` `square` `noise` `drops` `steady` `drift` |
| recorded | `recording_in` `read_wav` `read_squeezed` `recorded` `looped` `looped_by` |
| how it comes and goes | `swell` `beat` |
| what is let through | `low_pass` `high_pass` `band_pass` |
| notes and beats | `counted` `pitch_in` `plucked` `held_notes` `each_beats` |
| put together | `blend` `shaped` `louder` `within` `moved` `fade` `smooth` `driven` `ring` `string_by` `echo` `later` `sides` |
| what things sound like | `struck` `rubble` `dragged` of `stone` `wood` `metal` `glass` `earth` |
| the speakers | `new_speakers` `speak` `play` `play_at` `is_playing` `hush` `set_loud` `loud_of` |
| while it is heard | `set_dial` `move_sound` `swap_sound` `beat_now` `play_on_beat` `listen_from` `how_loud` |
| walls and rooms | `hear_walls` `met_wall` `bends_to` `set_room` |
| without speakers | `heard` `samples_of` `write_sound` `lasts` `steps_in` |

**Groups** are what the one who plays turns up and down: `play(edit s, song, 0.6, "music")`,
then `set_loud(edit s, 0.5, "music")`, and `set_loud(edit s, 0.8)` for everything. What is at 0
is not made at all, so it takes no time.

**What moves it can be a sound too.** `tone_by`, `saw_by`, `square_by`, `low_pass_by`,
`high_pass_by` and `band_pass_by` take their pitch from another sound, and `within` makes
0 to 1 into the pitches you want.

**Dials** are what the game changes: `dial("speed", 0)` in a sound, and
`set_dial(edit s, id, "speed", 12)` while it is heard.

```orion
define engine() -> Sound:
    turning = dial("turning", 20)
    low_pass(driven(blend([saw_by(turning), square_by(within(turning, 0, 0.5))]), 3), 900)
```

## Notes

```orion
count = counted(dial("tempo", 100))
line = Notes{notes: [Note{at: 0, long: 1, pitch: 220, hard: 1, often: 1}], beats: 4, seed: 1}
touch = shaped(noise(1), plucked(line, count, 0.001, 0.008))
id = play(edit s, string_by(touch, pitch_in(line, count), 3))
```

All that is to keep time together takes the same `count`. A row of notes is one voice: a
chord is several. [`tune`](../tune/README.md) writes all this from a text.

`swap_sound(edit s, id, other)` puts another sound in the place of one that is heard. It goes
on from the same beat with the dials as they are, and what the two have in common rings on.
`play_on_beat(edit s, blow, id, 4)` waits for the next bar of the music.

## Recorded sounds

```orion
door = recording_in(embed "door.ogg")
_ = play_at(edit s, recorded(door), at)
```

`recording_in` takes the bytes of an .ogg file (Vorbis) or a .wav, wherever they came from
([`assets`](../assets/README.md) reads them while the game goes on), at any rate. A file that is
wrong is silent, and the log says why; `read_squeezed` and `read_wav` hand you the reason instead. A recording is a sound as all others: put it through a filter, an `echo` or `later`,
play it where something is. `recorded(door, 0.8)` is slower and deeper, `looped` goes round
without a gap, and `looped_by(engine, dial("speed", 1))` lets the game change its speed.

`play` gives each ear its own side of a stereo recording. `play_at` mixes them, for there it
comes from a place.

An .ogg of more than ten seconds stays squeezed in memory and is unpacked by
[`ogg`](../ogg/README.md) as it is heard, for about half a per cent of a core. Three minutes of
music take some 3 MB that way, and 30 MB as a .wav. Shorter ones are unpacked at once.

## What things sound like

`struck(what, size, speed)` takes a size in metres and the speed of the blow. A long plank
is deeper than a short one and a thick one higher than a thin, by the same laws as real
ones; stone is dull because it swallows its swings, and metal rings because it does not. A
harder blow is brighter, not only louder, and one in the middle is not the same as one at
the end. `rubble` is many
such pieces, and `dragged` one that slides, with the dial `speed`. A material of your own
is a `Material` with its seven numbers: the last two are what it weighs and how much sound it
swallows, and make it a wall.

## Where it is heard

One thing is as loud as it was made at a metre, half that at two, duller farther off, and
arrives when sound would. `listen_from(edit s, at, right)` is the ears, `set_room(edit s, 2, 0.3)`
the room. At most 64 are heard at once; the faintest gives way. Everything is turned down
together rather than crackle.

What rushes past is higher as it comes and lower as it goes: call `move_sound` once a turn, and
`listen_from` for ears that move. A leap of more than 8 metres in a turn is a cut and changes no pitch.

## Walls and rooms

```orion
walls = [Wall{at: vec3(0, 1.5, 0), size: vec3(4, 3, 0.2), turned: quat_none(), what: stone()}]
listen_from(edit s, ears, right)
# once a turn, before `speak`
hear_walls(edit s, (from: Vec3, way: Vec3, far: f32) -> maybe Met: met_wall(walls, from, way, far))
speak(edit s)
```

`hear_walls` asks the game one thing: what does a line meet? `met_wall` answers for a list of
boxes, and a game with [`physics`](../physics/README.md) answers with `ray`. From that comes:

- **What a wall lets through.** Little through stone, more through wood, and the bright goes first.
- **The way round.** A sound behind a wall is heard from the door, as dull as the way is bent and as
  faint as it is long. `bends_to` says where it turns.
- **The room.** Its size and what it is made of give how long it rings and how dull; out of doors
  almost nothing comes back. `set_room` is for a game that would rather say so itself.
- **The echo.** A cliff far off answers after the time that sound takes there and back.

A few lines a turn are enough, for what they find is kept. Among a dozen walls it costs
0.1 to 0.2 ms a turn, and nothing for a game that never calls it.

## What it does not do

- Read .mp3 or Opus. Save them as .ogg (Vorbis) first.
- Sound that goes through water, or shaped after the listener's own head.

Proven by the tests in `lib.or` and `tools/sound_test.sh`.
