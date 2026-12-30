# studio

Things of `render` seen by themselves, in a calm light on a dark floor, for a window of [`preview`](../preview/README.md).

```orion
in_studio((v: View) -> list of Copies: stir(edit fire, v), at: vec3(0, 0.6, 0), far: 3)
```

- The function is asked for each picture, so what it gives may move. `v.step` is how long it is since the last one and `v.eye` what it is seen
  with, for what turns to the eye.
- `at` is what the eye goes round, and `far` how far away it is at first. The floor is at 0; leave it out with `floor: false`.
- All windows share one `Render`, which is made when the first is seen. It bounces no light and has no mirrors.

| | |
|---|---|
| | `in_studio` `studio_light` |
