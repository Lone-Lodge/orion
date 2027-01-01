# render

Drawing in three dimensions: models by the thousand, sun, sky, lamps and shadows.

```orion
edit r = new_render()
stone = model(stone_mesh(vec3(1, 1, 1), 0.08))
wall = keep_data(loop i in 0 until 40: collect copy(vec3(i, 0, 0), vec3(0.95, 0.48, 0.6), vec3(0.6, 0.58, 0.55)))

# In each picture:
v = view(s, eye_round(vec3(20, 4, 0), s.time * 0.1, 0.4, 35), day(s.time % 24))
draw_scene(edit r, v, [copies(stone, wall, matte)])
```

| | |
|---|---|
| [`render`](docs/render.md) | models, sun, sky, shadows and materials |
| [`detail`](docs/detail.md) | models with millions of triangles |
| [`lamps`](docs/lamps.md) | hundreds of lamps with shadows |
| [`marks`](docs/marks.md) | blood, mud, moss, cracks and bullet holes |
| [`finish`](docs/finish.md) | sharper, grain, darker corners |
| [`glass`](docs/glass.md) | glass that bends what is seen through it |
| [`patchwork`](docs/patchwork.md) | many unlike meshes drawn as one |
