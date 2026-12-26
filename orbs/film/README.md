# film

Scenes on a timeline: who stands where, what is said, heard, lit and seen, in time with
each other. A scene goes over into play and back, and what is chosen turns the story. A film
is a text that a person and an AI can read and change, also while it is being shown.

```orion
use film

edit t = tell_film(embed "road.film" as Film)

# In every turn:
tell_on(edit t, s.step)
place = place_in(t, "mara")                 # where she is to be, what she does
sound_film(edit t, edit speakers, sounds)   # `sounds` makes a sound out of its name
choose film_eye(edit c, t, names, actors, clear, s.step):
    some(it) then show(it)
    none then show(my_own_eye)              # the game's, while the film says `own`
```

The orb draws nothing and moves nobody. It says how it is to be, and the game does it with
[`motion`](../motion), [`render`](../render), [`camera`](../camera) and [`sound`](../sound).

## The text

```
thing knock:                       # a scene
    thing hears:                   # its first moment
        who = "mara"
        says = "Did you hear that?"
        shot = close("mara")
        thing bang:                # at the same time, half a second in
            after = 0.5
            sound = "knock"
            place = (0, 1, -8)
    thing chooses:                 # when the first is done
        shot = two("mara", "elias")
        lasts = 6
        ways = [(says: "Open", goes: "outside"), (says: "Hide", goes: "under")]
        silent = "under"
```

The outermost things are the scenes, and the film begins with the first. What stands in a
scene happens **one after the other**, and what stands in a moment happens **at the same time**
as it. The file is read by [`config`](../config), so what is misspelled is told with its line.

| When | |
|---|---|
| `after` | seconds to wait before it begins; less than 0 begins before the last one is done |
| `lasts` | how long it takes. Without it: as long as the line takes to say, or the way to walk, or 3 seconds for a picture alone |
| `goes_on` | `true`: nothing waits for it to be done |

| Who | |
|---|---|
| `who` | whom the rest is about |
| `stands` | they are put there at once |
| `walks`, `speed` | places to walk through, from where they are, and metres a second (1.35) |
| `looks` | `somebody("elias")`, `spot((0, 1, -8))` or `ahead` |
| `does` | something the game knows by name: `"points"`. With `lasts` it ends by itself |
| `says` | a line, for `lines_now` and `mouth_of` |

| What is seen and heard | |
|---|---|
| `shot` | `still(from, at)` `corner(from, who)` `rail(places, who)` `close(who)` `shoulder(who, other)` `two(who, other)` `around(who, far)`, or `own` for the camera of the game. It stays until the next one |
| `lens` | what is to be otherwise in the shot: `(fov: 0.5, push: 0.2, by_hand: 0.4)`, the fields of a `Shot` in `camera` |
| `glides` | seconds the camera takes to come there, where it is else cut |
| `sound`, `place`, `loud` | a sound by name, where it is heard from and how loud |
| `hush` | the name of a sound that is to stop |
| `dials` | numbers that are turned, during `lasts` or at once: a lamp, a fog, how dark it is. Dials of the same name in the sounds follow |
| `cue` | a word to the game, once, out of `cues_now` |

| The story | |
|---|---|
| `ways` | what can be chosen: `(says, goes, adds, needs)`. With `lasts` there is a hurry |
| `plays` | the game takes over, and gives back with `play_done`. With `ways` it says how it went |
| `silent` | the scene to go to when the time is out |
| `goes` | the scene to go to when this moment is done |
| `adds` | facts to remember: `{"key": 1}` |
| `needs`, `lacks` | only when there is that much of the facts, or less than that |

`ways`, `plays`, `silent` and `goes` belong to a moment right in a scene.

## To tell it

| | |
|---|---|
| time | `tell_film` `tell_on` `is_told` `go_to` `skip_ahead` `begins_at` |
| what is on | `place_in` `wish_to` `lines_now` `mouth_of` `dial_now` `cues_now` `film_eye` `sound_film` |
| choices | `asked` `take_way` `play_done` `stood_at` `fact_now` |
| to work on it | `change_film` `with_lines` `film_script` `film_faults` `every_end` |

- **A `Telling` is a value.** Everything is worked out from the text and what was chosen.
  Keep an old one and a choice is undone; save it and the film goes on from there.
- **`go_to` drags the time** back and forth, up to where somebody has yet to choose.
- **`change_film` takes a new text** in the middle of the film, and it goes on in the same moment
  with the same choices.
- **`with_lines`** gives the film in another language, with the length of each recording, and `change_film` takes it
  up in the middle of a line. The words come from [`language`](../language), by the names that stand in `says`.
- **`stood_at`** tells where the game has taken the one who is played. Say it in every turn
  of the played part, and the film goes on from there.
- **`film_faults`** finds what is well written but wrong: a way to a scene that is not there,
  somebody who is never put anywhere, a scene nobody can come to. **`every_end`** tries all
  that can be chosen and gives a way to each end. `film_script` is the film as a list with
  times. They are what an AI reads after it has changed something.

## What it does not do

- It holds no recorded motion and no recorded voices. `does` is a name, and the game knows how.
- People walk straight from place to place. The way round things stands in `walks`.
- The end of a line is counted from its letters: 15 a second. Write `lasts` for another pace.

[`examples/stranded`](../../examples/stranded) is a whole film, with a page where the time can
be dragged and the text changed.
