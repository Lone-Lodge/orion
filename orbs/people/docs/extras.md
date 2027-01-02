# extras

Crowds of people from Blender, in clothes that can be mixed, no two alike. On top of [`glb`](../../models) and
[`render`](../../render/docs/render.md).

```orion
men = folk_of(model_in(embed "male.glb"),
    [Outfit{wears: [Garment{part: "shirt", dye: 2, over: 1}, Garment{part: "trousers", dye: 4, over: 0}]}],
    [Garment{part: "head0", dye: 0, over: 0}, Garment{part: "straw", dye: 5, over: 2}])

edit one = Extra{..extra(vec3(0, 0, 0), move_of(men, "walk")), also_a: 0, dye_2: dye_of(vec3(0.8, 0.7, 0.5))}
one = moved_on(one, dt)                           # each step
one = now_does(one, move_of(men, "sit"))          # softly over to something else

draw_scene(edit r, view, houses + crowd(men, [one], eye.from))
```

- **The card works out the movements.** All of them are laid there once, fifteen pictures a second. A person is then
  a place, a moment and eight colours, and costs the processor the same whatever it does.
- **Six finenesses**, made when the program starts: as made, a quarter and a sixteenth of the triangles, and from
  32 metres the whole outfit as one thing. `crowd(.., fine: 0.6)` goes over nearer by, for a telephone.
- **Everybody in the same order in every picture.** By the place in the list it is known how each of them moved. Who is not to be seen for
  a while stays there: `crowd(men, all, eye, there: seen)`, false for that one. Left out, all after it would blink.
- **Feet go as fast as the ground.** `folk_of` measures how fast each walk and run goes: `one = moved_on(one, dt, pace_for(men, one, speed))`.
  `keeps_step(men, one, run)` goes over with the foot ahead that is ahead already. Between a walk and a run there is a speed that neither
  was made for: `add_gait(edit glb, "jog", "walk", "run", 0.5)` makes what fits there, and `gait_for` picks.
- **Held by somebody else**: `held_one(f, one, bones, eye)` draws one person whose bones you place yourself, one `Mat4` for each bone.
- **Who minds something**: `bent_to(glb, e, "talk_1", "wait_4", heed)` turns the head to what a `Heed` says it sees, and puts its hands where they are to be, with
  fingers that close and a back that helps. It costs a hundredth of a millisecond or two a person: for those close by, drawn with `held_ones`.
- **Eight colours each.** `dye` says which of them a garment has: 0 is skin and 1 is hair, the rest are for you.
- **`over` is how far out a garment is worn.** The outer is seen, also where cloth moves so that the inner is
  a few millimetres farther out.
- **`also`** is what each can have besides its outfit, four at a time: a head, hair, a hat, what it holds.
- **`burnt`** from 0 to 1 lets a fire eat its way over somebody, black with a glowing edge, and from 1 to 2 it goes cold.
- **`frosted`** from 0 to 1 grows rime over somebody in needles, and **`shocked`** from 1 down to 0 lets lightning crawl over them. One of the three is
  seen at a time: lightning before rime before fire.
- **`stout`** from -1 to 1 is the model's shape key.

| | |
|---|---|
| made once | `add_gait` `folk_of` `move_of` `folk_move_seconds` |
| one of them | `extra` `dye_of` `now_does` `keeps_step` `gait_for` `pace_for` `moved_on` |
| to draw | `crowd` `held_one` `held_ones` |
| who minds something | `no_heed` `heed_mixed` `bent_to` |

## How the model is to be made

- Each thing to wear is a part with a material of its own, and the name of the material is what `Garment` asks for.
- Two pictures for the whole model: how light it is, 0.62 (of 1, as light) where it is to have just the colour it is
  dyed in, and which way it faces **in the directions of the model**, not of the surface.
- Where a corner lies to the right on them says how it is dyed: 0 to 1 in the garment's colour, 1 to 2 in that of the hair,
  where blue says how much is there, and 2 to 3 not at all: eyes.
- Above 3 it is painted as it is, for armour and beasts, and may glow and be metal. Then a third picture, glTF's own of metal and
  roughness, says how much: blue for metal, and red for glow. [`tools/wilds`](../../../tools/wilds) makes such ones.
- `tools/villagers` makes such a model from the beginning.

## How long it takes

In a page, on one core in the cloud: 2,000 people take 1.3 ms a picture here and 10,000 take 4.8, with 1.3 and 3.1 million bytes
sent to the card.

## What it does not do

- Feet that stay in place on uneven ground, and eyes or faces that move: take `glb` or `mannequin` for those who matter.
