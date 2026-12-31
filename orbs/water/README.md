# water

Water that runs, floods and breaks dams, waterfalls, and a sea that rolls.

```orion
edit w = new_water(vec3(-32, 0, -32), 128, 128, 0.5, (p: Vec3) -> f32: high_at(land, p))
fill_to(edit w, vec3(-20, 0, 0), 6)
flow(edit w, 1 / 60)                               # in each step; `wash` when walls and bodies are in it

edit sea = new_sea(vec3(3, 0, 7), 0.6)             # the wind, and the height of the swell
edit sheet = new_sea_view()
roll(edit sea, 1 / 60)
draw_scene(edit render, view, land + draw_sea(edit sheet, sea, view))
```

| | |
|---|---|
| [`water`](docs/water.md) | rivers, floods, lakes and falls over any ground; it carries what floats and brings down walls |
| [`sea`](docs/sea.md) | waves, surf and ships, rings round who wades, and the look under the surface |
| [`waterfall`](docs/waterfall.md) | sheets that break up as they fall, foam, spray, mist and ice; what is heard, wetted and pushed |
