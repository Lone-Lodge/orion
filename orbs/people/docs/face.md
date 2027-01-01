# face

Faces that look at things, blink, feel, and speak. Everybody is made up: a face is numbers, or
a seed, and nobody's likeness is behind it.

```orion
use people
use sound

form = new_head(made_up(7))                      # once, about 20 ms
locks = cut_hair(form, long_cut)
look = face_look()
edit f = new_face(7)
feel(edit f, Feelings{..calm, afraid: 0.8, sad: 0.2})
look_to(edit f, door)

# A step
shape_mouth(edit f, mouth_at(speech, seconds))
live(edit f, at, body, dt)

# A picture
head = turned_head(f, at, body)
draw_scene(edit r, v, append(scene + drawn_face(form, f, head, v, look), drawn_haircut(locks, f, head, v, look)))
```

`at` is the middle of the head and `body` the way the body faces. The face looks along z and its left is x.

## Who it is

- **`Likeness`**: `ways` is how far the head goes in each of 32 ways that heads differ, from about -1.5 to 1.5. The first goes
  from a man's to a woman's. Then come the colours, `age`, `freckles`, `beard` (shaved but seen up to 1, and above that it
  has grown: 2 is two centimetres), `ruddy`, brows and
  lashes, and `dirt` (soot and earth) and `wet` (sweat that shines), 0 to 1. `some_likeness()` is the mean of all, and `made_up(seed)` somebody nobody has seen.
- **`new_head(likeness, fine, neck, tucked)`** makes the head: skin down to the collarbones, eyes, teeth, tongue, lashes and
  brows. `fine` below 1 leaves out some hairs. `neck` is how many metres of it are kept below the middle of the head, for clothes,
  and `tucked` draws its foot in, to go down in a collar.
- **`cut_hair(form, bob_cut, many)`** cuts and combs its hair, and `drawn_haircut` draws it. A `Haircut` is numbers: how
  long, where it is parted, how it is combed and curled. There are `short_cut`, `side_cut`, `back_cut`, `bob_cut`, `long_cut`
  and `curly_cut`. A grown beard comes with the head and goes with the mouth.
- **`drawn_down(locks, f, head, v, look)`** is the fine hair over that, which one sees through: the down along the hairline and the
  strands that stand out. Draw it last, and only for somebody near.
- **`combed_hair(head_skin(likeness), long_cut, many, links, holds, near)`** is the same cut as a `Hair` of the orb [`hair`](hair.md), to
  pull and blow in. `hairline_of(mesh)` says where the strands of its `wig` grow.
- **`voice_of(likeness)`** is a voice that goes with it, for [`voice`](../../sound/docs/voice.md).

## How it lives

- **`feel(edit f, feelings, seconds)`** goes from what is felt now to something else. Six feelings, and any mix of them: `glad`,
  `sad`, `angry`, `afraid`, `amazed` and `disgusted`, each from 0 to 1. The muscles do not all go at once, so one feeling goes
  over into another by way of faces between them. The brows and the eyes come first and the mouth last, one
  half of the face a little before the other, each on a spring of its own.
- **It does small things by itself**: lips that are pressed together, half a smile, a thought, a swallow. Who speaks lifts the
  brows and nods at what is said the loudest.
- **The eyes go first and the head after**, for as far as the eyes do not reach. `look_away` leaves them to themselves, and then they rest
  on one thing at a time. They blink by themselves, oftener when afraid, and when they jump far. The pupils go by what is felt.
- **Real people moved so.** The brows, the eyes and the cheeks go up and down as they did on somebody who said a few sentences
  calmly, glad, sad, angry, amazed and doubting. `act_out(edit f, true)` moves the whole face as it was recorded, the mouth too,
  for what is felt: for somebody who talks without being heard. The recordings are by Daniël (MIT), and `LICENSE-acted` must follow
  a game that uses `face`. `make/acted.py` makes `acted.face` of them: only how muscles moved, no picture and no likeness.
- **`pull_face(edit f, "smile_left", 0.6)`** pulls one of the 49 muscles in `pull_names` on top of all that. `blink_now` blinks.

`live` is only + - * / and sqrt, so faces are the same on every machine and go back with a [`players`](../../multiplayer/docs/players.md) game.
A `LivingFace` is a value without the form: save it, send it, or keep a column of them.

## In a film

[`film`](../../camera/docs/film.md) has numbers that go from one to another, dials, and a place that is looked at. Give one dial to each feeling:

```orion
feel(edit f, Feelings{..calm, afraid: dial_now(told, "alva.afraid", 0), angry: dial_now(told, "alva.angry", 0)}, 0.2)
```

## With minds

[`mind`](../../ai/docs/mind.md) says what somebody feels for another as one number from -100 to 100, and `feeling_of` makes a face of it:

```orion
feel(edit f, feeling_of(feeling_for(minds, book, id, other)))
look_to(edit f, head_of(other))
```

## Its skin

`Likeness.skin` is the colour it has on the whole. What blood and brown take away of the light is in `tone.jpg`, which `make/tone.py`
works out for the form of the head: red where it is thin, brown in spots, pores where there are pores, and the roots of a beard. `relief.jpg` has how high it
stands: pores, the net of fine lines, and the folds of the lips. The folds of age are from photographs, a man's and a woman's, young and old, mixed by `age` and the first
of `ways`: they get deeper with the years, and when somebody smiles or knits the brows. Where the pictures do not reach, behind the ears and on the neck, the skin is worked out.
Brows and beard are grown, hair by hair, and go with the muscles.

## What it takes

A face lives a step in about 30 µs. Its 14,000 corners of skin are bent on the processor when it is drawn, in 1 ms. Where a pixel is more than
5 mm, 4 to 6 metres away, a head of 3,100 corners is drawn instead, in a tenth of the time.
Hair is 48,000 strands for a face that fills the screen; `share` in `drawn_haircut` draws fewer, each as much wider, and 12,000 do on a phone. From farther away fewer are drawn by themselves, with fewer bends in each.
All of somebody in leather with a beard (`fireside`) is, in triangles at 1080 lines: 300,000 at 2 metres, 94,000 at 4, 68,000 at 6, 31,000 at 10 and 13,000 at 80. Its head, hair and beard throw a shadow of about 12,000 from 2 metres on. `strands: false`
in `drawn_face` leaves out lashes and brows for somebody far away. A close-up wants a small `Daylight.reach`, 0.9 metres, so
that a nose throws a shadow, and `r.bounce = 0`. A window from one side, a weak lamp from the other and one from behind do more
for a face than anything else. In a dark room, with one warm lamp and cold light from behind, it looks as in a film.

[`folk`](folk.md) puts the head on a body.

Left out: tears, and `cut_hair` goes with the
head without lying on the shoulders, which `combed_hair` does.

## Where the heads come from

The form and the muscles are made from [ICT-FaceKit](https://github.com/ICT-VGL/ICT-FaceKit) by the USC Institute for Creative
Technologies, under the MIT licence in [LICENSE-ICT-FaceKit](LICENSE-ICT-FaceKit): the mean of many scanned heads and the ways
they differ. `make/people.py` packs it as `people.head`:

```sh
python3 orbs/people/make/people.py <folder of ICT-FaceKit>    # needs numpy, trimesh and embreex
```

`skin.png` and `make/pores.png` are made by `make/skin.py`, and `tone.jpg` and `relief.jpg` of the head itself and the pores by `make/tone.py`. The colour is from [MakeHuman](http://www.makehuman.org)'s pictures (CC0). The pores are from "Infinite, 3D Head Scan by Lee Perry-Smith" (CC BY 3.0),
and only they and the small lines are taken, not the form of his face. [LICENSE-skin](LICENSE-skin) has to follow with a game that shows a face.
