# birds

Small birds that peck on the ground, fly up when somebody comes, circle and come down again when it is calm.

```orion
edit b = new_birds([vec3(0, 0, 8), vec3(20, 0, 3)])          # five round each place
birds_on(edit b, dt, [hero.at], (p: Vec3) -> f32: high_at(land, p))
loop at in birds_scared(b): _ = play_at(edit speakers, wing_flutter(turn), at)
all = append(all, copies(bird, data(bird_copies(b, eye.from)), matte))    # bird = model(bird_mesh())
```

- **They see who comes** at five metres and fly up one after another, away from whoever it is. As long as somebody stands there they stay in the air.
- **`b.out = false`** and they leave: at night, or in hard rain. They come flying when it is true again.
- **They cost little**: all of them are one list to draw, and those farther off than 90 metres are left out.

| | |
|---|---|
| the flock | `Birds` `Bird` `BirdDoes` `new_birds` `birds_on` |
| to see | `bird_mesh` `bird_copies` `bird_paint` |
| to hear | `birds_scared` `wing_flutter` |

## What it does not do

- Sit in trees or on roofs. The ground is whatever the function answers.
- Sing: that is `wild_birds` in the pack [`nature_sounds`](../../../packs/nature_sounds).
