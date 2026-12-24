# math

Vectors, turns and places in space, in 32 bits as a graphics card takes them.

```orion
at = add(at, scale(speed, dt))
faces = turn(quat_about(vec3(0, 1, 0), angle), vec3(0, 0, -1))
model = mat_place(at, turned, vec3(1, 1, 1))
seen = mat_times(mat_perspective(1, 16 / 9, 0.1, 500), mat_view(eye, at, vec3(0, 1, 0)))
```

| | |
|---|---|
| `Vec3` | `vec3` `add` `sub` `times` `scale` `dot` `cross` `norm` `magnitude` `distance` `mix` `rot_x` `rot_y` `rot_z` |
| `Vec2` | `vec2` `add2` `sub2` `scale2` `dot2` `norm2` `magnitude2` `distance2` `mix2` `rot2` |
| `Vec4` | `vec4` `add4` `scale4` `dot4` |
| `Quat`, a turn | `quat_none` `quat_about` `quat_times` `quat_back` `quat_norm` `quat_mix` `turn` |
| `Mat4`, a place | `mat_none` `mat_place` `mat_times` `mat_point` `mat_direction` `mat_vec4` `mat_flip` `mat_back` `mat_view` `mat_perspective` `mat_flat` |

- The plain names are for three numbers, which is what most of a game is made of. The
  `2` in `distance2` is for `Vec2`, not for "squared".
- **They cost nothing**: a list of any of them lies packed, and `add(a, scale(b, t))`
  makes no memory (`orbs/orion_inline`), so there is no reason to write the fields out.
- **Order**: `quat_times(a, b)` and `mat_times(a, b)` do `b` first and then `a`.
- **Axes**: x to the right, y up, z towards the one who looks. Angles are in radians and
  turn as a screw goes in along the axis. Depth is 0 near and 1 far.
- **Nothing here stops a program**: a vector that points nowhere has the `norm` zero,
  and what is flat has all zeros for its `mat_back`.
