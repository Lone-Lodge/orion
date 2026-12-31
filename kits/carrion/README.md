# carrion

Birds with bare skulls and four metres of ragged wing. They circle over a place, and one at a time stands on its wings in the air, cries and dives.

```orion
edit k = flock(at, 3, ground)
flock_goes(edit k, left, hero, ground, dt)      # a step: how much is left of each, 0 to 1
loop s in k.strikes: hurt(s.from)               # one reached whom it dived at
draw_scene(edit r, v, scene + flock_drawn(k, v.eye.from))
```

- **The warning** is the 0.85 seconds it hangs on its wings and burns in its throat, `throat_lights(k)`. It turns a little in the first quarter of a second of the dive, and then no more: who goes aside is missed.
- **`birds_low(k, ground)`** says which of them a blade reaches. That is in the dive, as it goes by, and when it lies on the ground.
- **One that is hit** falls and lies there for 2.8 seconds. A fall in `left` is what tells it.
- In a fight, `held_are`, `bird_strikes` and `bird_cries` of [`horde`](../horde) join the two.
- Each is drawn as one feather, about 370 times over. Beyond 45 metres it has half as many.
