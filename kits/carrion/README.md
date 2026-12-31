# carrion

Birds with bare skulls and three and a half metres of ragged wing. They circle over a place, and one at a time stands on its wings in the air, cries and dives.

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
- Each is one skinned model of 16 bones, posed here from what it does. The neck bends so that the skull looks at whom it is after. Far off it is simpler by itself.

`carrion.glb` is made by `tools/wilds/carrion.py`. It is built on scans that others have given away, all changed: cut, torn, fitted together, painted and laid with feathers.

- [Rough-legged buzzard](https://sketchfab.com/3d-models/e440e7d726f3411aa81ae37b10357124) by Wirtualne Muzea Małopolski, CC0: the shape of its body and wings, and its plumage.
- [King Vulture Skull](https://sketchfab.com/3d-models/76bd35dac3d14263af66e0c38831e9fb) by RISD Nature Lab, CC BY 4.0.
- [Gryphon Skeleton](https://sketchfab.com/3d-models/03a1e9900d6749429be0ccc1a6239541) by thatonenovafan, CC BY 4.0: the bones of its wings, neck, chest and feet.
