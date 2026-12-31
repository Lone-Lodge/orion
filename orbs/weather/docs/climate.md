# climate

The weather of [`weather`](weather.md) and the year of [`seasons`](seasons.md) over a whole country of [`vista`](../../terrain/docs/vista.md), and
over what is built in it with [`rules`](../../building/docs/rules.md), also while somebody builds: the ground gets wet and white, crowns turn,
nothing grows on a road, and it is dry under a roof.

```orion
edit land = land_in(terrain, 128, 1.5)
edit v = new_vista(1400, 400, style: some(climate_style()))

# In each step, as with any other `Land`:
hits = weather_on(edit sky, edit land, tops, sun, dt)

# When a line has changed, between two places, and then the roofs of all that is built:
land_follows(edit land, terrain, low, top)
roofs_over(edit land, built)

# In each picture, where `seen` is the `Scenery` of `scenery`:
weather = show_weather(edit seen, edit fx, sky, land, hits, view)
draw_scene(edit render, view, country_in(seen, v) + [outside(seen, houses)] + lawn(seen, blades) + waters_in(seen, v) + weather)
```

- **It lies on the country as it was painted.** `climate_style` keeps the colours of the biomes and lets grass go yellow, crowns
  turn each in their own time and fall, so that the boughs stand bare until spring. Firs stay green. Leaves, puddles, sand and snow lie on top.
- **Under a lawn the ground is darker**: `country_in(seen, v, 1)` where grass of `turf` stands on what is green, 0 to 1.
- **What lies there stays when a hill is raised.** `land_follows` works only through what is between the two places.
  Along a whole road that is thousands of places to ask the terrain about: let another core `read_ground`, and `lay_ground` it here.
- **Rivers and lakes freeze** from the shore and out, first clear, then white with cracks and snow. The sea, at 0, comes a little later, and no waves
  go where ice lies: `held_by_ice` says the same to `is_washed`.
- **A roof is all that is built higher over the ground than one can walk under.** No house has to say that it has one.

| | |
|---|---|
| to count | `land_in` `land_follows` `roofs_over` |
| the same on another core | `read_ground` `lay_ground` |
| for who walks on it | `ice_thick` |
| to see | `climate_style` `country_in` `waters_in` |

## What it does not do

- The ground is remembered only near the middle of the world, `across * step` metres wide. Outside of that it is as at the edge.
- Nobody is told that the ice holds: ask `ice_over` and `ice_holds` in `seasons`.
- Crowns stay on the trees in winter, brown and with snow on them.
