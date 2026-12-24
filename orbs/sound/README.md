# sound

Sounds written as Orion code. Nothing is recorded: a stone wall and a wooden house sound
as they do because of what they are made of and how large they are.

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
| how it comes and goes | `swell` `beat` |
| what is let through | `low_pass` `high_pass` `band_pass` |
| put together | `blend` `shaped` `louder` `within` `driven` `ring` `echo` `later` |
| what things sound like | `struck` `rubble` `dragged` of `stone` `wood` `metal` `glass` `earth` |
| the speakers | `new_speakers` `speak` `play` `play_at` `is_playing` `hush` |
| while it is heard | `set_dial` `move_sound` `listen_from` `set_room` |
| without speakers | `heard` `samples_of` `write_sound` `lasts` |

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

## What things sound like

`struck(what, size, speed)` takes a size in metres and the speed of the blow. A long plank
is deeper than a short one and a thick one higher than a thin, by the same laws as real
ones; stone is dull because it swallows its swings, and metal rings because it does not. A
harder blow is brighter, not only louder, and one in the middle is not the same as one at
the end. `rubble` is many
such pieces, and `dragged` one that slides, with the dial `speed`. A material of your own
is a `Material` with its five numbers.

## Where it is heard

One thing is as loud as it was made at a metre, half that at two, duller farther off, and
arrives when sound would. `listen_from(edit s, at, right)` is the ears, `set_room(edit s, 2, 0.3)`
the room. At most 64 are heard at once; the faintest gives way. Everything is turned down
together rather than crackle.

## What it does not do

- Recorded files.
- A pitch that changes as something rushes past, or walls in between. Use `low_pass_by`
  with a dial for a wall.

Proven by the tests in `lib.or` and `tools/sound_test.sh`.
