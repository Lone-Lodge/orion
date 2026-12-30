# trail

What fast things leave behind them: the light along a sword, the smoke of a rocket, a line
after an arrow, air that bends what is seen through it. Drawn with
[`render`](../render/README.md).

```orion
type State: render: Render, trails: Trails

define frame(it: State, s: Screen) -> State:
    edit now = it
    v = view(s, eye_round(vec3(0, 1, 0), 0.4, 0.2, 9), day(20))
    turned = s.time * 6
    tip = vec3(cos(turned) * 1.4, 1.2, sin(turned) * 1.4)
    swing(edit now.trails, "sword", scale(tip, 0.3), tip, light_trail(vec3(2, 5, 9)))
    draw_scene(edit now.render, v, trail_copies(edit now.trails, v))
    now
```

- **Say where a thing is, for every picture**, under a name of its own: `swing` for an edge,
  from the hilt to the point, and `trail_follows` for what flies. When it is not said the trail ends
  and fades away, and the next time a new one begins.
- **An arc and not corners.** The card draws a smooth curve through the places, so a stroke
  that is over in four pictures is still round.
- **`needs`** in a `Trail` is how fast a thing has to go to leave one. Then a sword can be said all
  the time, and is only seen to cut when it does.
- **Three to begin with**, and all in between: `light_trail` shines and glows, `smoke_trail` hides what
  is behind it, is lit by the sun and drifts apart, and `air_trail` bends what is behind it. They are
  one record, `Trail{..light_trail(vec3(9, 4, 1)), lasts: 1, bends: 0.1}`.
- **It costs next to nothing.** Some forty places are kept for each trail, and all trails are drawn at
  once, and once more for those that bend.

| | |
|---|---|
| for a program | `new_trails` `trail_copies` `clear_trails` |
| for every picture | `swing` `trail_follows` |
| how it looks | `Trail` `light_trail` `smoke_trail` `air_trail` |
| a world whose middle moves | `move_trails` |

Smoke that goes round walls and with the wind is `smoke` in [`vfx`](../vfx/README.md). A trail gives no light to
what is beside it: say a `Lamp` where the thing is.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
