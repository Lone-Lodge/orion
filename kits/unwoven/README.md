# unwoven

A giant of a stag's bones, held up by seven hundred red threads between three knots and the trees round it. Cut the two knots by its sides and it goes down on its knees, so that its heart comes within reach. Cut that and all of it falls in a heap.

```orion
edit u = unwoven(at, ahead, ground)
unwoven_goes(edit u, left, hero, ground, dt)       # a step: how much is left of each knot, 0 to 1
loop p in u.strikes: hurt_near(p, hand_wide)       # where a hand came down
draw_scene(edit r, v, scene + unwoven_drawn(u, v.eye.from))
```

- **`knots_of(u)`** is where the two knots and the heart are, for a blade to find. `heart_is_bare(u)` says whether the heart can be reached.
- **A blow** takes a second and a quarter on its way up and follows whom it is meant for nearly all of it. Who goes aside then is missed.
- **`knot_lights(u)`** are the lights of the knots, with their strength last.
- It wants an open place with trees twelve to fifteen metres off. In a fight, `held_are` and `giant_strikes` of [`horde`](../horde) join the two.
- Its threads are one thread and one cord many times over, reckoned anew for each picture. Beyond 45 metres every second one is left out.
- `tools/wilds/unwoven.py` makes `bones.glb`.

## Made of

Taken apart, put together anew, made lighter and coloured anew:

- [White-Tailed Deer Skull With Antlers](https://sketchfab.com/3d-models/29bccce82a184e93bea39933d33b4760) by RISDNaturelab, CC BY 4.0.
- [Irish deer fossil](https://sketchfab.com/3d-models/33b64def1e7d40048224f589d49d68ec) by Uninspirational, CC BY 4.0: all the other bones.
