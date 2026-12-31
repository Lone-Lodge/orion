# saddled

A horse to ride: the one of muscles from [`stallion`](../stallion), with mane and tail, and saddle, blanket, girth, bridle, reins
and stirrups that sit where they should, since they are cut after its hide.

```orion
edit m = new_mount(vec3(0, 0, 0), vec3(0, 0, 1))
look = dress_mount(m)
mount_goes(edit m, vec3(0, 0, 1), 6, ground, dt)
draw_scene(edit r, v, drawn_mount(m, look, v, hands, feet))
```

- **`mount_goes` takes it `way` at `fast` metres a second**; the horse picks its gait. `ground` is how high it is at a place.
- **`back_of` is the `Saddle` of [`ride`](../../orbs/character)**, for `gets_on`, `rides_on` and `gets_off`.
- **`mount_stands` puts it somewhere else** without making it anew.
- **The reins go to `hands` and the stirrups to `feet`**, and hang by themselves when nobody holds them.
- `share` in `dress_mount` is how much of the hair there is: 0.35 is right for a phone.

In `games/tech_demo` one rides there.
