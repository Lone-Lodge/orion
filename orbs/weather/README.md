# weather

Weather and seasons that follow from themselves, what they do to the ground, and how it all is seen.

```orion
edit sky = new_sky()
edit land = new_land(heights, 128, 0.4)
edit year = new_year(0.3, 480)

# In each step:
year_on(edit year, edit sky, dt)
hits = weather_on(edit sky, edit land, tall, sun, dt)      # where lightning struck
```

| | |
|---|---|
| [`weather`](docs/weather.md) | rain, snow, wind and thunder, and a ground that gets wet, white, trodden and burnt |
| [`seasons`](docs/seasons.md) | a year: leaves turn and fall, flowers rise, lakes freeze |
| [`climate`](docs/climate.md) | both over a whole country and the houses in it |
| [`scenery`](docs/scenery.md) | rain, snow, puddles, mist and lightning to be seen |
| [`skydial`](docs/skydial.md) | fog in a layer, the light of the hour, and dials that turn them |
| [`outdoors`](docs/outdoors.md) | what it is like to walk in: ice, deep water and what is heard underfoot |
