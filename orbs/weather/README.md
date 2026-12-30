# weather

Rain, snow, wind, thunder and mist that follow from each other, and a ground that they
change: it gets wet, snow settles and is trodden down, grass dries out, burns and is put out, and sand blows over it. It only
counts; [`scenery`](../scenery/README.md) shows it and [`thunder`](../thunder/README.md) is
what one hears.

```orion
type Game: sky: Sky, land: Land

edit g = Game{sky: new_sky(), land: new_land(heights, 128, 0.4)}
bring(edit g.sky, Weather.stormy)

loop hit in weather_on(edit g.sky, edit g.land, tree_tops, 0.6, 1 / 30):
    if hit.on >= 0: burning = append(burning, hit.on)
```

- **A weather is air on its way in, not a picture.** `bring` a snowy one and it gets colder and
  damper; clouds gather from the damp, and what falls from them is rain until it is cold enough
  for snow. Rain empties the clouds, and then it clears up. With `by_itself` the next one comes
  by itself: wind, then rain, then mist or sun. A `season` of -15 makes it winter, and [`seasons`](../seasons/README.md)
  lets a whole year go by. `Weather.sandy` is hot, dry and hard wind that lifts sand: rain washes it out of the air.
- **The ground remembers.** Every `Patch` has its water, its loose and trodden snow, and the
  grass that is left. Water runs to the lowest place beside it and stands in hollows. Sun and
  wind dry it. Snow melts and leaves the ground wet, and what has burnt grows again. `lush` is how green the grass is: it
  goes yellow in a heatwave, over 28 degrees, first where it is dry already, and last by a lake and under a tree.
- **It may be built on while it rains.** `reshape_land(edit land, low, top, high)` raises or digs between two places, and the
  snow and the water that lie there stay and run the new way. Roofs that move are said again after `open_land`.
- **It acts on what the game does.** `slowed_at` is how heavy the going is, `takes_fire` how
  willingly something burns there, `rain_at` how hard it rains, and nothing under a roof.
- **Lightning takes what is tallest.** `strike_place` says where it goes, so a tree beside
  a house keeps the house safe, and so does a mast.
- **The same every time.** A `Sky` and a `Land` are values: keep them to turn time back, and the
  same steps give the same weather on every machine and in a page.

| | |
|---|---|
| the sky | `new_sky` `bring` `weather_on` `comes_after` |
| what it is like | `wind_at` `rain_at` `snows` `sky_grey` |
| the ground | `new_land` `leave_bare` `cover_land` `open_land` `fill_lake` `under_tree` `reshape_land` |
| what it is like there | `patch_at` `snow_deep` `slowed_at` `takes_fire` |
| what one does to it | `tread` `wet_land` `light_land` |
| lightning | `strike_place` `call_down` |

**For cloth, sails and smoke** `wind_at(sky, place)` is the wind with its gusts, in metres a
second. **For running water** `rain_at(sky, land, place)` is how hard it rains, 0 to 1.

```orion
move_cloths(edit cloths, who, (p: Vec3) -> Vec3: wind_at(sky, p), height, [], 1 / 60)
pour(edit water, spring, rain_at(sky, land, spring) * 0.4 * dt, 3)
```

It goes faster than outdoors: a weather comes in within half a minute, and a hard rain fills
a puddle in one. For slower weather give it a smaller `dt`.

A step over 128 by 128 patches takes 0.6 ms on one core of a cloud machine, and 0.9 ms in a
page. A fourth of the ground is counted in each, so thirty steps a second are enough.

## What it does not do

- Another weather a kilometre away: it is one sky for all of the land.
- Drifts, or snow that slides off a roof. `on_snow` is one depth for all roofs and trees.
- Rivers and floods. Puddles only run to the hollow they stand in.
- Fire in anything but grass. What a tree or a house does is for the game to say.
