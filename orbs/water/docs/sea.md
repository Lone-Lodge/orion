# sea

A sea that rolls. The card that draws it and the program that floats ships in it count the same
waves, so a boat lies where one sees it lie. Fourteen waves by the wind and the old swell, surf that
turns in towards the shore, foam where tops fall over, and the look under the surface.

```orion
edit sea = new_sea(vec3(3, 0, 7), 0.6)             # the wind, and the height of the swell
chart_shore(edit sea, vec3(-300, 0, -300), 200, 3, high_at)   # once: where the ground is
edit sheet = new_sea_view()                        # or new_sea_view(true), painted by hand

# each step
bodies.items[boat.slot] = drive(bodies.items[boat.slot], sea, 3, turns, dt)
float_all(edit bodies, sea, world, dt)
roll(edit sea, dt)
simulate(edit bodies, edit space, world, dt)

# each picture
wake_of(edit sheet, sea, 0, bodies.items[boat.slot])
draw_scene(edit render, view, land + things + [grass, sky] + draw_sea(edit sheet, sea, view))
```

- **What is seen through the water** is what stands before the first list in `draw_scene` that throws no shadow.
  So put grass and the sky after all else, and what grows on the bottom with `shade: true` before them.
- **It is as large as one likes.** Squares are 25 cm where one stands and double outwards, and only those that
  are seen are drawn: one list. `fine` over 1 in `draw_sea` makes them larger, for a slow card.
- **Bodies float by their weight.** What weighs less than the water it takes the place of floats, a hull
  rights itself, and a long one rides over what a short one rolls in. The bow of a boat is its own z.
- **`let_blow`** changes the wind and the swell, and the sea follows in some twenty seconds.
- **`painted_water`** is the painted look for a shader of one's own, from a harbour to high above a continent:
  [`vista`](../../terrain/docs/vista.md) moves its water with `rolled_over`, and [`mini`](../../people/docs/mini.md) paints it.
- A figure of [`hero`](../../character/docs/hero.md) wades, swims and dives in it: tell it `water_over(.., sea_high(sea, at))`.

| | |
|---|---|
| make one | `new_sea` `chart_shore` `let_blow` |
| a step of time | `roll` `move_sea` when home moves |
| how it is somewhere | `sea_at` `sea_high` `is_under` |
| what floats | `float_all` `floated` `drive` |
| draw it | `new_sea_view` `draw_sea` `wake_of` |
| who is in the water | `WaterRings`: `wades` in every picture, `stirs` where something falls in, and `rings_at` in a look gives how the water leans and foams there |
| the edge of a beach | `wash_at`: how high the water stands there now, what still shines and how white it is |
| for shaders | `rolled_over` `painted_water` `from_below` `foam_seen` `threads` |
| under any water | `new_veil` `veiled_by` |

On an island to dive and sail round, the sea is one of 54 drawings in a
picture, and 0.3 ms of the program's 1.7 (one core in the cloud, WebAssembly).

## What it does not do

- Waves that curl over and fall as a tube, spray, and water that comes in over a deck.
- Tides and currents. Rivers and floods are [`water`](water.md).
- Waves are not stopped by an island: they are lower where it is shallow, but not calm behind it.
