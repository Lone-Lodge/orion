# scenery

The weather of [`weather`](weather.md) to be seen: rain and snow that go round the
houses with the wind, puddles that mirror, snow with footprints in it, grass that bends and
burns, lightning, mist, and a rainbow when the sun comes out. It is drawn with
[`render`](../../render/docs/render.md), and what flies is [`vfx`](../../effects/docs/vfx.md).

```orion
edit fx = new_vfx(0.7, 64, 28)
edit seen = new_scenery(edit fx, land)
ground = copies(model(ground_mesh(land)), one_item, matte)

# in every picture, where `hits` is what `weather_on` has answered since the last one
light = sky_light(day(hour), sky, seen)
v = view(s, eye, light, lights(fx) + flash_lamps(seen))
weather = show_weather(edit seen, edit fx, sky, land, hits, v)
r.fog = sky_fog(sky)
draw_scene(edit r, v, [ground_copies(seen, ground), outside(seen, houses), swaying(seen, trees)] + weather + stir(edit fx, v))
```

- **What stands outside is said to be outside**: `outside(seen, c)` takes any `Copies` and makes
  it wet, and white on what faces up. `swaying` bends it in the wind too, `ground_copies` is
  the land with its puddles, ash and snow, and `meadow` takes the tufts of `grass`.
- **What is trodden is seen**: `follow_tracks(edit seen, edit t)` once a picture, with the `Tracks` of [`tracks`](../../foliage/docs/tracks.md), before
  anything is drawn. The ground takes prints, the lawn lies down, and flowers and tufts said to be `tender(seen, c)` give way,
  wither late in autumn and lie under snow. `outside` and `rocky` take prints where snow lies on them.
  `rocky` is `outside` for rock: it splits along flat sides, with cracks, lichen and moss.
- **For `swaying`** a model stands on y 0, and `on` of its corners says how much it bends and
  trembles: `vec2(1, 0)` for a trunk, `vec2(1, 1)` for leaves.
- **Rain stops where something stands** if `vfx` knows of it: `around(edit fx, [stands(houses)])`.
- **Burning grass** gets its flames here. What else burns gets them with `fire` from `vfx`.
- **Clouds with volume** come from [`heaven`](../../heaven/README.md): `over = sky_over(hour, sky, seen)`
  is what `show_heaven` asks for, and `light_over(over, sky, seen)` takes the place of `sky_light`.
- **The time of the year** comes from [`seasons`](seasons.md): `follow_year(edit seen, year)` before `show_weather`.
  Grass fades in autumn, leaves lie under the trees (`let_fall` brings them down) and a lake freezes.
- **A lake** is `fill_lake` in `weather`, and `lake_copies(seen, copies(model(lake_mesh(land, level)), one_item, matte))` here: it
  waves, and gets ice from the shore and out, with cracks in it and snow on top.
- **A lawn** of [`turf`](../../foliage/docs/turf.md) follows the ground: `lawn(seen, growing(edit field, eye.from))` is yellow, burnt or white where that is.
- **A sandstorm** colours the light, the mist and what faces up. `splash` is what a foot throws up out of a puddle.
- `seen.drops` and `seen.flakes` are how many are born a second when it falls as hardest.
  Take fewer for a slow card.

| | |
|---|---|
| for a program | `new_scenery` `show_weather` `follow_year` `let_fall` `splash` |
| the light | `sky_light` `sky_fog` `flash_lamps` |
| with real clouds | `sky_over` `light_over` |
| what is drawn | `ground_mesh` `ground_copies` `outside` `rocky` `swaying` `tender` `follow_tracks` `meadow` `lawn` `lake_mesh` `lake_copies` |
| in a look of your own | `in_weather` `Now` `ground_there` `ground_lit` `ground_lit_as` `idle_ground` `lake_lit` `grass_now` `gust_there` `snow_cover` `weathered` |

A look of your own asks for `patches: list of Patch` and `now: Now`, which `in_weather(seen, c)` gives it,
and `weathered(skin, wet, snow, grain)` makes its surface wet or white.

## What it does not do

- Snow on what stands under a roof is not kept away: `outside` is for what is outside.
- Drops that run down walls and windows.
- Snow on roofs has no thickness, only its colour.
- Rain farther away than the box of air is only haze.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
