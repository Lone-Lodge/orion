# clothes

People in jeans and trainers with a sweatshirt, a T-shirt or a jacket, on the bones of [`mannequin`](../../orbs/mannequin). The cloth was sewn wide and fell
on the body, so its folds are where cloth gathers: over the hem, at the elbow and on the shoe.

```orion
# once
body = clothes_on_card(embla_in_clothes())
who = made_up(4)
head = folk_head(who, long_cut, false, true)
look = face_look()
edit f = new_face(4)

# a picture, `s` being the `Stand` of that body now
worn = dressed_in(s, vec3(0.42, 0.5, 0.47), vec3(0.15, 0.19, 0.25), who.skin)
draw_scene(edit r, v, scene + drawn_mannes(body, [worn]) + drawn_head(head, f, s, v, look))
```

- **`ask_in_clothes()`**, **`embla_in_clothes()`** and **`bjorn_in_clothes()`** are in a sweatshirt.
  `ask_in_shirt()` and `ask_in_jacket()` are the same person in other clothes, and so for the others. Whatever moves a
  body of `mannequin` moves these.
- **They are built as people** and not as heroes, with narrower shoulders than the mannequins: make their `Figure` with
  `manne_build(ask_in_clothes(), 1.8)`, and not with the build of `ask_body()`.
- **`dressed_in(stand, top, trousers, skin)`** gives a `Stand` its colours. The hands take the skin's, and arms that hang are
  held out from the trousers.
- **The head** is one of [`folk`](../../orbs/folk), made with `open: true`: its throat goes down in the collar.

[`examples/bodies`](../../examples/bodies) has a choice between people and mannequins.

## What it costs

As a mannequin does, with 48,000 triangles close by, 12,000 from 5 metres and 1,800 from 22. Each body makes a program
1.1 megabytes larger, and only those that are used. On a phone, `Mannes{..body, whole_until: 1.7, plain_from: 10}` draws
all corners only in a close-up.

## What it does not do

The folds go with the bones and do not fall anew when somebody moves; for cloth that blows there is [`cloth`](../../orbs/cloth).
The clothes are in any colours, and all wear the same jeans.

The clothes are made by [`tools/mannequin`](../../tools/mannequin), on the CC0 base mesh of MakeHuman.
