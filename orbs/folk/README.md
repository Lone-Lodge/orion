# folk

Whole people: a head of [`face`](../face) on a body of [`mannequin`](../mannequin), with a collar between them.

```orion
# once
body = mannes_on_card(embla_body())
head = folk_head(made_up(15), bob_cut)
look = face_look()
edit f = new_face(15)

# a step, `s` being the `Stand` of that body now
look_to(edit f, head_place(other).at)
live_on(edit f, s, dt)

# a picture
draw_scene(edit r, v, scene + drawn_mannes(body, [collared(s)]) + drawn_head(head, f, s, v, look))
```

- **`folk_head(likeness, cut, light, open)`** puts a head and its hair on the card. `light` has fewer hairs, for a phone.
  `open` keeps the throat, for a body of [`clothes`](../../kits/clothes).
- **`collared(stand)`** is the same body with a collar instead of its mask. Everything else about the `Stand` stays.
- **`head_place(stand)`** is where the middle of the head is, for others to look at.
- **`live_on`** and **`drawn_head`** are `live` and `drawn_face` with the head where the body has it. Feelings, speech
  and where it looks are those of `face`.

[`examples/bodies`](../../examples/bodies) has people and mannequins.

## What it costs

A head close by is 14,000 corners bent on the processor and 14,000 strands of hair: about a millisecond, for each.
So a few people have faces, and crowds have masks. `share` draws fewer strands, each wider.

## What it does not do

Hair goes with the head and does not lie on the shoulders. Heads do not get coarser far away. The body is the
mannequin's; [`clothes`](../../kits/clothes) has people in cloth.
