# portrait

People made elsewhere, as a MetaHuman, close by: photographed skin with pores, eyes with an iris that lies in behind a wet
skin, and hair on cards. On top of [`glb`](../../models) and the light of [`render`](../../render/docs/render.md).

```orion
him = as_person(on_card(model_in(bytes)), PortraitLooks{skin: ["face skin", "body skin"], eyes: ["eye"], hair: ["hair", "lash"]})
draw_scene(edit r, view, actors_of(him, [actor(at, stance(him.glb, "walk", time))]))
```

The words are the names of the looks in the file. All other looks are drawn as the file says.

- **Skin** takes the colour from the sheet and how it leans from the bump picture. Red in the rough picture is how deep the pores are.
- **Eyes** have the iris in the middle of the sheet, 0.165 of its width out to the rim.
- **Hair** has no colours in its sheet: red is a chance for each strand, green how far out it lies, and alpha how much of it is there. The
  bump picture says which way each strand goes. The colour is that of the look.
  What lies on skin, as brows and lashes, is softest when its look is blended (`alphaMode: BLEND`) and not cut.
- **Cloth** (`cloth: ["coat"]`) is drawn as any look, with fibres finer than its picture and a down that catches light where the rough picture
  is rougher than leather.
- **Light** is that of the scene, and a little more, as a film crew does it: a lamp behind so that they stand out, and a white sheet that throws
  the sun back where it stands behind them. Nobody is lit by more than 2.2 of the sun, as cameras hold silk over a face at noon.
- **Thin hair** is there in some of the points and not in others, by how much of it the picture says there is, and becomes soft over a few
  pictures. `painted_by(..., thin: true)` does the same for a look of your own, and its shadow has the same holes.
- **Soft hair** (`soft: ["soft hair"]`) is the same cards once more with a blended look, laid over the first. The tips go out softly in every
  picture. It costs the hair twice, so give it to a head close by, and a model without it (`without_look`) to one farther off.

## A face that lives

A file whose shapes are called as `pull_names` in [`face`](face.md), `gaze_left`, `gaze_right`, `gaze_up`, `gaze_down`, and `half_shut_left`
and `half_shut_right` for a lid half way down, is moved by a `LivingFace`: it looks about, blinks, feels and speaks.

```orion
ways = face_ways(him.glb)
live(edit face, head_at, body, dt)
sway_hair(edit hair, head_at, head, wind, dt)
held = with_face(stance(him.glb, "stand", time), ways, face, hair.tips)
```

`face.leans` is how the head is turned after the eyes: give it to the bones of the neck and the head. Hair hangs in the shapes `sways_aside`,
`sways_up` and `sways_ahead`, a centimetre each at the tip of a long lock.

For a look of your own there is `painted_by(model, name, shader_of(f))` in `models`.
