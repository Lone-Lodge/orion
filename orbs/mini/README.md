# mini

Things that look like painted miniatures: thick forms with soft edges, colours as if laid on with a
brush, and small figures with joints. No pictures and no models: a form has its colours in its corners.

```orion
type State: render: Render, paint: Paint, stone: Model, stones: Given

stone = dyed(chunk(vec3(1, 0.6, 0.7), 0.1), dye(vec3(0.6, 0.6, 0.65)))
State{render: new_render(), paint: new_paint(), stone: model(stone), stones: keep_data(wall())}

draw_scene(edit now.render, v, [in_paint(copies(it.stone, it.stones, matte), it.paint)])
```

- **`dye(colour, kind)`** is a colour and how it takes the light, as one number that lies in the
  corners. `Dye.own` stays as it is made. `Dye.tinted` is times the colour of each copy, as the cloth of a team, and
  `Dye.leaf` is that too and sways in the wind. `metal` and `glow` are what they say.
- **`chunk(size, cut, top)`** is a block with soft edges, 44 triangles, and `top` makes it narrower or wider
  upwards. A stone, a plank, a blade or a crystal.
- **What a painter does by hand is worked out.** Edges are worn lighter, what lies between two parts is darker and towards violet,
  strokes go down and leaves are dabs. `worn_in` finds out where a form is hollow or round, when it is made.
- **`ground_look()`** is grass, trodden paths and rock where it is steep, and `water_look()` a river with
  foam along its shores. What each reads in `on` of the corners is written above it in `lib.or`.
- **Make `new_paint()` and the looks once** and keep them. They take milliseconds each.

## Figures

```orion
body = clay_bit(0, [lump_ball(vec3(0, 0.5, 0), vec3(0.28, 0.24, 0.23), 0.08)], dye(fur), 0.04)
badge = hard_bit(0, chunk(vec3(0.15, 0.13, 0.05), 0.02), dye(gold, Dye.metal), vec3(0, 0.42, 0.28))
badger = cast([body, badge], pivots)

all = mixed(badger.meshes, 192)
items = posed(all, 0, badger, at, facing_there, vec3(1, 1, 1), walk_turns(gone * 6), blue)
```

- A figure is `clay_bit`s, lumps from [`sculpt`](../sculpt) that melt together, and `hard_bit`s. Each goes with one of six
  joints: body, head, two arms, two legs. They are said where they are when the figure stands on y 0 and looks along z.
- **`posed`** answers copies from a place, a way and a turn for each joint. **`walk_turns`** needs only how far one has gone, so a
  crowd has nothing to remember for each.
- Put many figures in one `mixed`, and they are one list to the card.

| | |
|---|---|
| colours | `dye` `dyed` `worn_in` |
| forms | `chunk` `clay_bit` `hard_bit` |
| figures | `cast` `posed` `walk_turns` `walk_high` `joints` |
| looks | `new_paint` `in_paint` `paint_pixels` `ground_look` `water_look` |
| a whole land | `land_things` `land_plain` `land_ground` `land_water`: pixels for `far_look` and `Style` in `vista`, with strokes as large in the picture from the street as from two kilometres up |

`examples/tabletop` has five figures and a board made of nothing else.

What it does not do: elbows and knees, and faces that move. For people as in life there are [`mannequin`](../mannequin) and
[`face`](../face).
