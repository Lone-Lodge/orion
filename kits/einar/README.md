# einar

Einar, the man in Blender Studio's film Charge, from the collar down: a worn jacket, a knitted sweater,
trousers with patches and tape, boots, a glove without fingertips, a bag on a
strap, and a left arm of rusty iron. He is moved
by the bones of `mannequin`, so whoever walks can be him.

```orion
edit s = new_stream(256)                                           # once
edit it = einar_on_card(edit s, einar_body())
put(.., figure(einar_build(it.einar, 1.84), at, ahead, paint))
loop came in stream(edit s): grow_einar(edit it, came)             # a picture
draw_scene(edit r, v, scene + drawn_einars(edit s, it, crowd_stands(crowd, who, skeletons(crowd, bodies, who)), v, r.height))
```

- **He must be credited where he is shown:** `Einar Rig (CC-BY) Blender Foundation | studio.blender.org`.
  See LICENSE-einar. He is a made-up man.
- There is nothing above the collar. The sweater ends where the skin of a neck goes down in it.
- His arms are not alike: the iron one sits farther out and is longer. `Einar` holds one build for each side.
- What cannot be shown with corners is in three pictures: `colour`, `facing` (which way the surface faces as
  he was made, turned with the bones) and `made` (how much light gets to it, how rough it is, how much of it is metal).
- He is in the program only as he looks from afar, 0.4 MB. What is sharper lies in files beside it and comes when somebody is
  near, through [`stream`](../../orbs/stream): his pictures are 128, 512, 2048 or 4096 pixels wide.
- 84,000 triangles until 5 m, 36,000 until 16 m and 13,000 after. `whole_until` and `plain_from` move that.

The files in `steps` are made by tools/einar, from Blender Studio's own file.
