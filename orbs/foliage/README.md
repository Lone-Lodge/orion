# foliage

Grass, flowers, bushes, trees and ivy, grown from rules and moved by the wind and the year.

```orion
t = planted(grown(oak(), 3))
edit g = grove(t, [copy(vec3(0, 0, 0), vec3(1, 1, 1), vec3(1, 1, 1))])

# In each picture:
draw_scene(edit r, v, standing_plants(edit g, v.eye.from, Wind{way: vec3(1, 0, 0), time: time}))
```

| | |
|---|---|
| [`turf`](docs/turf.md) | grass by the million blades |
| [`flora`](docs/flora.md) | trees, bushes, ferns and flowers, each from a recipe in text |
| [`garden`](docs/garden.md) | plants as things in a scene |
| [`woodland`](docs/woodland.md) | the trees of a whole country |
| [`vine`](docs/vine.md) | ivy that finds its way over walls and rocks |
| [`thrive`](docs/thrive.md) | what comes up by itself, and where |
| [`tracks`](docs/tracks.md) | grass that lies down and prints in snow and sand |
