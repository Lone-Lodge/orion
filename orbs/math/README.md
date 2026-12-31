# math

Vectors, turns and places in space, and the forms that are made of them.

```orion
at = add(at, scale(speed, dt))
faces = turn(quat_about(vec3(0, 1, 0), angle), vec3(0, 0, -1))
model = mat_place(at, turned, vec3(1, 1, 1))
seen = mat_times(mat_perspective(1, 16 / 9, 0.1, 500), mat_view(eye, at, vec3(0, 1, 0)))
```

| | |
|---|---|
| [`math`](docs/math.md) | vectors, turns and matrices, in 32 bits as a card takes them |
| [`shape`](docs/shape.md) | lines, splines, outlines, and the meshes they become |
| [`sculpt`](docs/sculpt.md) | lumps that melt together to one smooth mesh |
