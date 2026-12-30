# lamps

Hundreds of lamps on the graphics card, where each place asks only those that reach it.
[`render`](../render/README.md) uses it for all that is drawn, so a game only says which lamps there
are. This is for who makes a look of their own, or wants to divide something else in the same way.

```orion
define paint_moss(s: Surface, lamps: list of Lamp, lamp_shade: Picture) -> Vec4:
    edit light = vec3(0, 0, 0)
    near = lamps_at(s.place, lamps)
    loop i in 0 until near.count:
        n = lamp_number(near, i, lamps)
        l = lamps[n]
        away = distance(l.at, s.place)
        if away < l.reach:
            strong = aimed_at(l, lamps[n + 2], s.place) * lamp_gets_to(s.place, s.facing, lamps[n + 1], lamp_shade)
            light = add(light, scale(l.colour, strong / (away * away + 0.25)))
    vec4(light.x * 0.1, light.y * 0.3, light.z * 0.1, 1)
```

- **It is the land that is divided, not the picture.** Three squares lie round the eye, 32 by 32 cells
  each, of 4, 16 and 64 metres. A cell has a list of the lamps that reach into it. The same lists do for the
  eye, for mirrors, for mist and for the blocks that light bounces on, which look from other places.
- **Lamps that lie together get a square of their own.** When all they reach fits in 128 metres, the smallest cells lie
  round them wherever the eye is. A castle seen from the other shore asks one or two lamps a place, and the land round it none.
- **All of it is one list**, since a page lets a shader read only eight. After each lamp comes what its
  shadow is like, and then its shape.
- **Other things can be divided the same way** with `divided`: how far each of them reaches, and three records of
  your own for each. [`marks`](../marks) lies after the lamps in the same list, and `lamps_at` takes where it begins.
- **It is counted out seldom**: when a lamp has moved half a metre, or the eye four cells. In between only
  colours and places are sent.
- **Shadows** go to the lamps with the highest `lamp_worth`: how strong they are, how far they
  reach and how large that is in the picture. Each looks six ways, as from inside a box.

| | |
|---|---|
| a lamp | `Lamp` `Beam` `spot` `shining_panel` |
| on the card | `lay_lamps` `divided` `lamp_records` `shape_of_beam` `same_squares` `lie_anywhere` |
| in a shader | `lamps_at` `lamp_number` `near_lamp` `aimed_at` `closest_on` |
| shadows | `lamp_worth` `most_worth` `face_ahead` `seen_by_lamp` `on_a_face` `deep_on_a_face` `metres_on_a_face` |

## What it does not do

- Divide by height: lamps on many floors above each other all count for the same cell.
- Lamps farther away than a kilometre from the eye.
