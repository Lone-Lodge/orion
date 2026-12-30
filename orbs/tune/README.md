# tune

Sounds and music as a text of parts. A person or an AI writes it, the game turns its dials,
and it can be changed while it is heard. On top of [`sound`](../sound/README.md).

```
# night.tune
tempo = 84 + 30 * danger
scale = "a minor"
chords = "1 6, 3 7,"            # one for each bar

dial danger = 0                 # how near the wolf is

part harp:
    notes = "1 . 3 5 | 8 . 5 ."
    touch = noise(1) * pluck(0.001, 0.008)
    string(touch, pitch, 3) * 0.8

part drums:
    notes = "x! . x~ x"
    tone(48 + 130 * pluck(0, 0.09)) * pluck(0, 0.4) * danger

sound howl:                     # what the game plays when something happens
    low_pass(saw(260 + 240 * swell(0.5, 1.6)) * swell(0.5, 1.6), 900)
```

```orion
choose read_tune(file_read("night.tune")):
    ok(night) then:
        id = play(edit s, night.music)
        set_dial(edit s, id, "danger", 0.7)
        _ = play_on_beat(edit s, sound_in(night, "howl"), id)
    error(why) then print_line(why)      # 7:11 - there is nothing called `strng`; is it `string`?

swap_sound(edit s, id, changed.music)    # another text, from the same beat and without a click
```

- **Every line is a sound or a number**, and `+ - * /` work on both. Numbers that move are
  sounds too: `low_pass(air, 200 + 900 * drift(2, 0.5))`.
- **What is wrong is told with its line and place**, and nothing is changed until it is right:
  the music that plays goes on.
- **It is only sound.** A text cannot run a program, read a file or go on without end, so a
  tune from anybody is safe to read. At most 1500 steps.
- **The same on every machine**, to the sample, and without speakers too: `heard`.

## What stands in a text

| | |
|---|---|
| `tempo` `bar` | beats a minute (dials may be in it) and beats in a bar: 120 and 4 |
| `scale` `chords` `step` `octave` `voices` | for all parts, and any part may say its own |
| `dial speed = 10 in 0 to 40` | what `set_dial` turns; from 0 to 1 if nothing is said |
| `event knock` | what the game says once, with `tell`: `told(knock, rise, fall)` swells when it does |
| `take motor = "motor.ogg"` | a recording, by its name. The game hands it over |
| `name = ...` | anything, to be used by its name |
| `sound name:` | what the game plays with `sound_in`. One that says `pitch`, `pluck` or `hold` is an instrument for parts |
| `sound zap(high, long):` | a part of your own, used as `zap(300, 0.2)` |
| `part name:` | a voice with `notes` |
| `mix:` | what is heard, when it is not simply all parts together |

In a block, lines with `=` are names, and the last line is what it comes to. `beat` is how
many seconds a beat takes, for echoes: `echo(harp, beat * 0.75, 0.4)`.

## Notes

Each word is one `step` long (1 beat if nothing is said).

| | |
|---|---|
| `1` `2` ... | places in the scale; 8 is the octave in most. They follow the chords |
| `5'` `5,` `4#` `3b` | an octave up, one down, half a tone up, half a tone down |
| `c4` `f#3` | a note by its name, whatever the scale and the chord |
| `x` | a blow, for drums |
| `.` `-` | silence, and the note before held on |
| `1+3+5` | at once |
| `[1 3 5]` `1*3` | several in the time of one |
| `1!` `1~` `1?` | hard, soft, and only every other time, at chance |
| `\|` | a bar line. It is checked, so a note too many is found |

Scales: major, minor, harmonic minor, dorian, phrygian, lydian, mixolydian, major and minor
pentatonic, blues, chromatic: `"f# dorian"`. `voices = 2` lets one note ring on while the next
is played.

## Parts to make it of

| | |
|---|---|
| in a part | `pitch`, `pluck(rise, fall)` as a harp, `hold(rise, fall)` as an organ |
| where it comes from | `tone(pitch)` `saw(pitch)` `square(pitch)` `noise(seed)` `drops(seed, times a second)` `drift(seed, times a second)` |
| once, and again and again | `swell(rise, fall)` `beat(seconds, rise, fall)` `told(event, rise, fall)` |
| at chance, new each time it is played | `vary(low, high)` `one_of(sound, sound, ...)` |
| recordings | `play(take, speed)` `loop(take, speed)` `grains(take, place, speed, seconds, spread)` |
| a recorded instrument | `keys(take, fall)` in a part plays its notes, and lets them die in `fall` seconds; eight of them are in the orb `orchestra` |
| let through | `low_pass(sound, pitch)` `high_pass(sound, pitch)` `band_pass(sound, pitch, narrow)` |
| that ring | `string(sound, pitch, seconds, soft)` `ring(sound, pitch, seconds)` |
| done to it | `echo(sound, seconds, keeps)` `later(sound, seconds)` `driven(sound, much)` |
| steered | `fade(sound, from, upto)` is 0 to 1; `smooth(sound, seconds)`; `strength(sound, rise, fall)` is how strong it is; `each_beats(sound, beats)` waits for the beat |
| where | `aside(sound, where)` from -1 to 1, `sides(left, right)` |
| things | `struck(wood, long, wide, thick, speed)` `rubble(stone, large, many, seconds)` `footstep(gravel, hard)` of all that `material_of` in `sound` knows |

The seconds of `echo` and `later` may move, up to a second.

`fade(danger, 0.3, 0.6)` lets a drum in when the danger is there, and
`each_beats(danger, 4)` first at the next bar.

## Recordings and events

```
take motor = "motor.ogg"
dial speed = 0
event horn

mix:
    grains(motor, speed, 1 + speed * 0.2, 0.08, 0.01) + saw(vary(190, 200)) * told(horn, 0.05, 0.9)
```

```orion
_ = takes_in(source)                                                    # the files it asks for
read_tune(source, [Take{name: "motor.ogg", sound: recording_in(bytes)}])
tell(edit s, id, "horn")
```

The text never opens a file: it names one, and the game chooses what to hand over.

## Changing a text

`change_tune(source, "harp.notes", "\"1 3 5 8\"")` writes one line anew and leaves all others
as they were, comments too. `tune.pieces` tells where in the text everything stands, for an
editor that draws it, and `put_in_tune` puts other words there.

## How long it takes

On one core of a cloud machine: the text of `camp.tune` is read in 2 ms, and its 150 steps
take 4 % of the core to play (7 % in a page). An effect in a part is made once for each of
its voices, and once for all in `mix`.
