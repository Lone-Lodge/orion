# clothes

People in a sweatshirt, jeans and trainers, on the bones of [`mannequin`](../mannequin). The cloth was sewn wide and fell
on the body, so its folds are where cloth gathers: over the hem, at the elbow and on the shoe.

```orion
# once
body = clothes_on_card(embla_in_clothes())
who = made_up(4)
head = folk_head(who, long_cut, false, true)
look = face_look()
edit f = new_face(4)

# a picture, `s` being the `Stand` of that body now
worn = wearing(s, vec3(0.42, 0.5, 0.47), vec3(0.15, 0.19, 0.25), who.skin)
draw_scene(edit r, v, scene + drawn_mannes(body, [worn]) + drawn_head(head, f, s, v, look))
```

- **`ask_in_clothes()`**, **`embla_in_clothes()`** and **`bjorn_in_clothes()`** have the bones of `ask_body()`, `embla_body()` and
  `bjorn_body()`: whatever moves one of those moves these.
- **`wearing(stand, top, trousers, skin)`** gives a `Stand` its colours. The hands take the skin's, and arms that hang are
  held out from the trousers.
- **The head** is one of [`folk`](../folk), made with `open: true`: its throat goes down in the collar.

[`examples/bodies`](../../examples/bodies) has a choice between people and mannequins.

## What it costs

As a mannequin does, with 48,000 triangles close by, 12,000 from 5 metres and 1,800 from 22. Each body makes a program
1.0 megabytes larger, and only those that are used.

## What it does not do

The folds go with the bones and do not fall anew when somebody moves; for cloth that blows there is [`cloth`](../cloth).
There is one set of clothes, in any colours.

The clothes are made by [`tools/mannequin`](../../tools/mannequin), on the CC0 base mesh of MakeHuman.
