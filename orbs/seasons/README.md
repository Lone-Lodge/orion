# seasons

A year that goes by over the weather of [`weather`](../weather/README.md). It makes the air warmer and colder, and what lives
answers to that air: leaves come, turn and fall, flowers rise, and lakes freeze and thaw. It only counts;
[`scenery`](../scenery/README.md) and [`flora`](../flora/README.md) show it.

```orion
edit year = new_year(0.3, 480)

# in every step
year_on(edit year, edit sky, dt)
hits = weather_on(edit sky, edit land, tall, sun, dt)

# in every picture
follow_year(edit seen, year)
trees = Season{..summer(), turned: year.turned, bare: year.bare, fresh: year.fresh, bloom: year.blossom}
flowers = Season{..summer(), up: year.bloom}
```

- **`part` is where in the year it is**: spring begins at 0, summer at 0.25, autumn at 0.5 and winter at 0.75. It takes `long`
  seconds to go round, and stands still when that is 0.
- **It is not a table of pictures.** Cold hurries the leaves, a hard wind takes down those that have turned, a late frost
  keeps the flowers down, and ice grows only while it freezes, slower the thicker it is.
- **Any leap comes right by itself.** `turn_year` goes to another time of the year, and what lives there comes after in half a minute.
- **Ice** is as thick as `ice_over(year.ice, deep)` where the water is `deep` metres: it begins at the shore. `ice_holds(thick,
  kilos)` says whether somebody can stand on it.

| | |
|---|---|
| the year | `new_year` `year_on` `turn_year` |
| where in it one is | `quarter_of` `light_of` `degrees_of` |
| the ice | `ice_over` `ice_holds` |

## What it does not do

- Shorter days: the hour and the sun are the game's own. `light_of` says how light the time of the year is.
- Animals, harvests and what grows from one year to the next.
