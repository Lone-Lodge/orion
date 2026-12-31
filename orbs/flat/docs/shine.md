# shine

Light in the plane, worked out by the graphics card: whatever is drawn can glow, whatever is
drawn throws a soft shadow, light goes on from what it meets, and it costs the same with one
lamp as with a hundred thousand.

```orion
s = new_shine()
...
shine_over(edit s, low, high, 0.05)          # where in the world, and how wide a cell is
shine_begin(s)
draw(my_look, 6, count, given)               # what glows and what stops light
shine_spread(edit s, FlatAir{..dark_air(), up: vec3(0.1, 0.2, 0.4)})
draw_on_screen()
draw(my_pictures, 6, count, given + [s.lit, s.way, one(s.place)])
```

- **What is drawn on `scene`** says for each cell how much light it gives off, in red, green and
  blue, and in the fourth number how much of the light that passes it stops, 0 to 1.
- **`FlatAir` is what comes from outside**: a sky with a colour above, beside and below, and a sun
  that is `sun_wide` across. The wider, the softer its shadows.
- **`light_at(lit, way, place, at, slope)`** is for your own pixel shader: the light on something
  at `at`, more on the side that leans towards where it comes from.
- **Nothing trembles.** The cells stand still in the world when the view glides, and nothing is
  drawn by lot: the same scene gives the same light.
- **Light that bounces** is light of the last picture given off again by what it met:
  read `lit` at `before` while you draw on `scene`. `flat` does so.

[`flat`](flat.md) uses it for whole games. On its own it is for one who draws in the plane in
some other way: a map, a board, a menu.

| | |
|---|---|
| to begin | `new_shine` `dark_air` |
| for each picture | `shine_over` `shine_begin` `shine_spread` |
| where the cells are | `shine_place` |
| in a shader | `light_at` |

## How it is done

Holographic Radiance Cascades (Freeman, Sannikov and Margel, 2025,
[arxiv.org/abs/2505.02041](https://arxiv.org/abs/2505.02041)). For each of four sides rays one cell
long are put together to rays of two, four, eight cells, up to the whole width. Then what cones of
those rays see is gathered from the longest in, until each cell has one cone for each side. No ray is
ever followed step by step. A ray is 8 bytes. 400 times 240 cells take about forty small passes.

## What it does not do

- Tell light from more than four sides apart when something leans: a mirror is not possible.
- Stop only one colour: what lets half through lets half of all colours through.
- A lamp that is one or two cells wide has faint rays about it, for there are only as many
  directions as cells.
