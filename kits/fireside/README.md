# fireside

People one comes close to: bodies in leather, wool and fur, with the living faces of [`face`](../../orbs/people). They sit at a fire, talk,
look at each other and into it, and look up when somebody comes.

```orion
edit f = fireside([guest(Garb.hunter, 8, vec3(-1.1, 0, 0), 1.2), guest(Garb.wanderer, 4, vec3(0.8, 0, -0.9), -0.5, "sit_talk")])
f.fire = some(vec3(0, 0.3, 0))
fireside_lives(edit f, warden, dt)                 # a step
draw_scene(edit r, v, scene + fireside_drawn(f, v))
```

- **`guest(garb, seed, at, way, moves)`**: `seed` is who it is, and always the same face. `moves` is `sit`, `sit_talk`, `stand`, `rests`, `talk`,
  `kneel`, `drink` or `walk`. Who sits wants something to sit on that is 0.42 metres high.
- **`strolls(edit f, ground, dt)`** moves those who have a `round`, a list of places: they walk from one to the next, stand there for `stays` seconds and go on. The body goes where
  the foot that stands lets it, so no foot slides. Call it before `fireside_lives`.
- **`line_of(words, seed)`** in a guest's `lines` is something to say to whoever comes up to them, with the mouth and a voice. What was begun to be said is in `f.heard`, for the speakers.
- **`weathered_face(seed)`** is a face of `face` with soot, sweat and years on it, for one's own figures.
- A head is 14,000 corners bent on the processor and 36,000 hairs: a handful of people, and never a crowd. From farther off both are coarser, and nobody is drawn beyond 110 metres.
  A whole person is 280,000 triangles at 2 metres, 97,000 at 4 and 39,000 at 10, on 26 bones.

## Where the bodies are from

[`tools/wilds`](../../tools/wilds/README.md) takes away the heads and gives them bones, movements (Quaternius, CC0) and wear. All are changed, and under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):

The hands of the wanderer are those of the mailed one.

| Garb | Model | By |
| --- | --- | --- |
| hunter | [Viking/Medieval Game Character](https://sketchfab.com/3d-models/a9e99a47d2a24957ab6c08c9e57ad48c) | CGenesis |
| mailed | [Saxon Warrior](https://sketchfab.com/3d-models/95bf19fa8edd42b99ec2be9f1dce4b11) | Andywoodhead |
| wanderer | [Druid clothes](https://sketchfab.com/3d-models/9d4331e7b7524146a5a01aeb9a302a06) | aptyphawk22 |

The licences of `face` have to follow with a game that uses this.
