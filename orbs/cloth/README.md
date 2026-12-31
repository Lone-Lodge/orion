# cloth

Flags, sails and cloaks that blow and tear, and soft things that wobble, flatten and dent.

```orion
edit flag = cloth(top, add(top, vec3(2, 0, 0)), add(top, vec3(0, -1.2, 0)), add(top, vec3(2, -1.2, 0)), 0.15, linen, dyed)
put(edit flags, who, create(edit who), flag)

# In each step:
move_cloths(edit flags, who, (p: Vec3) -> Vec3: breeze(p, time, vec3(5, 0, 1)), (_p: Vec3) -> f32: 0, [], 1 / 60)
```

| | |
|---|---|
| [`cloth`](docs/cloth.md) | flags, sails, cloaks and curtains |
| [`soft`](docs/soft.md) | jelly, balls, tin, cars that crumple, and mud |
