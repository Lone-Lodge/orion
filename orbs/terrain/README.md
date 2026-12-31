# terrain

Land made from rules, by lines and by hand, as far as one sees.

```orion
edit land = with_lines(new_terrain(7), [
    draw_land(1, "ridge", [vec3(-150, 0, -150), vec3(40, 0, -200)]),
    draw_land(2, "road", [vec3(-40, 0, 70), vec3(30, 0, -50)])
])
edit near = new_around(1000)

# In each picture: at most four new tiles, and true when there are others to draw.
if follow(edit near, land, eye, 4): show_tiles(near.tiles)
```

| | |
|---|---|
| [`terrain`](docs/terrain.md) | ground and biomes from rules and lines: ridges, rivers, roads |
| [`relief`](docs/relief.md) | a whole land shaped from above |
| [`clay`](docs/clay.md) | rock shaped by hand, with overhangs and arches |
| [`cave`](docs/cave.md) | a line in the ground becomes a cave |
| [`vista`](docs/vista.md) | all of it drawn, as far as one sees |
| [`roam`](docs/roam.md) | what is near is made while one walks |
| [`ways`](docs/ways.md) | roads that find their own way, and who is out on them |
| [`world_map`](docs/world_map.md) | a map made of the world itself |
