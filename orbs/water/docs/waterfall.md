# waterfall

Water that goes over an edge, from a step in a brook to a fall one hears across the valley.

A river in `terrain` that is drawn over a cliff falls there by itself, and one drawn down a steep slope falls in steps:

```orion
land = with_lines(land, [draw_land(1, "river", [vec3(0, 0, 0), vec3(60, 0, 0)])])
falls = land_falls(land)                            # what fell, and where
draw_scene(edit render, view, all + waters + falling_waters(vista, view, ice, wind))
```

One of your own, without a land:

```orion
fall = a_fall(vec3(0, 9, 0), vec3(0, 0, 2), 4)      # the lip, where it lands, how wide
sheet = new_fall_view()
draw_scene(edit render, view, all + draw_falls(sheet, [fall], view, wind))
```

Put it last in the list, after other water: light goes through it.

| | |
|---|---|
| `much` | from 0, a trickle in threads, to 1, a river that falls whole |
| `ice` | how much of it has frozen, from 0 to 1. `ice_on_falls` in `weather` says it from the ice of the year |
| `fall_loud` | how loud it is where one stands. The sound is the bed `"waterfall"` in `ambience` |
| `fall_pushes` | how it drives what stands in it. `Outdoors.falls` in `weather` does it for the one who walks |
| `fall_wets` | how wet one gets, in it and in its mist |
| `fall_marks` | the wet rock, for `Render.marks` |

Nothing is worked out from one picture to the next, and a fall that is behind the eye or too small to see is not drawn.
