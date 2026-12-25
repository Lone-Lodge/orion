# face

Faces that look at things, blink, feel, and speak. Everybody is made up: a face is numbers, or
a seed, and nobody's likeness is behind it.

```orion
use face
use voice

form = new_head(made_up(7))                      # once, about a second
look = face_look()
edit f = new_face(7)
feel(edit f, Feelings{..calm, afraid: 0.8, sad: 0.2})
look_to(edit f, door)

# A step
shape_mouth(edit f, mouth_at(speech, seconds))
live(edit f, at, body, dt)

# A picture
draw_scene(edit r, v, scene + drawn_face(form, f, turned_head(f, at, body), v, look))
```

`at` is the middle of the head and `body` the way the body faces. The face looks along z and its left is x.

## Who it is

- **`Likeness`**: how wide the face is, its jaw, chin, cheeks, brow, nose, eyes, mouth, ears, neck, age, and the colours. 1 is
  ordinary for most. `some_likeness()` is a plain one, and `made_up(seed)` somebody nobody has seen.
- **`new_head(likeness, cell)`** makes the head. `cell` is how fine: 0.0022 for a close-up, 0.0034 for a phone, 0.006 for
  somebody across the street.
- **Hair** is the orb [`hair`](../hair): `scalp(p)` says where it grows, for `hair_roots`, and `short_hair(form, long)` is a
  whole crop that needs no moving. `examples/faces` has long hair too.
- **`voice_of(likeness)`** is a voice that goes with it, for [`voice`](../voice).

## How it lives

- **`feel(edit f, feelings, seconds)`** goes from what is felt now to something else. Six feelings, and any mix of them: `glad`,
  `sad`, `angry`, `afraid`, `amazed` and `disgusted`, each from 0 to 1. The muscles do not all go at once, so one feeling goes
  over into another by way of faces between them.
- **The eyes go first and the head after**, for as far as the eyes do not reach. `look_away` leaves them to themselves, and then they rest
  on one thing at a time. They blink by themselves, oftener when afraid, and when they jump far. The pupils go by what is felt.
- **`pull(edit f, "smile_left", 0.6)`** pulls one of the sixteen muscles in `pull_names` on top of all that. `blink_now` blinks.
- **`pulled(marks, pulls, p)`** says where a place on the skin goes, for what is fastened to it: a scar, a pair of glasses.

`live` is only + - * / and sqrt, so faces are the same on every machine and go back with a [`players`](../players) game.
A `LivingFace` is a value without the form: save it, send it, or keep a column of them.

## In a film

[`film`](../film) has numbers that go from one to another, dials, and a place that is looked at. Give one dial to each feeling:

```orion
feel(edit f, Feelings{..calm, afraid: dial_now(told, "alva.afraid", 0), angry: dial_now(told, "alva.angry", 0)}, 0.2)
```

`examples/faces/quarrel.film` is a quarrel between two neighbours, in text only: what they say, feel and look at.

## With minds

[`mind`](../mind) says what somebody feels for another as one number from -100 to 100, and `feeling_of` makes a face of it:

```orion
feel(edit f, feeling_of(feeling_for(minds, book, id, other)))
look_to(edit f, head_of(other))
```

## What it takes

A face lives a step in 5 to 8 µs. A head of 0.0022 is 56,000 corners, bent on the card. `strands: false` in
`drawn_face` leaves out lashes and brows for somebody far away. A close-up wants a small `Daylight.reach`, 0.9 metres, so
that a nose throws a shadow, and `r.bounce = 0`.

Left out: tears, sweat, wrinkles deeper than the brow's, a beard, and a body. Heads do not get coarser by themselves far off.
