# unwoven

A giant with a crown and no body: seven hundred red threads, strung between three knots and the trees round it. Cut the two knots by its sides
and it goes down on its knees, so that its heart comes within reach. Cut that and all of it falls in a heap.

```orion
edit u = unwoven(at, ahead, ground)
unwoven_goes(edit u, left, hero, ground, dt)       # a step: how much is left of each knot, 0 to 1
loop p in u.strikes: hurt_near(p, hand_wide)       # where a hand came down
draw_scene(edit r, v, scene + unwoven_drawn(u, v.eye.from))
```

- **`knots_of(u)`** is where the two knots and the heart are, for a blade to find. `heart_is_bare(u)` says whether the heart can be reached.
- **A blow** takes a second and a quarter on its way up and follows whom it is meant for nearly all of it. Who goes aside then is missed.
- **`knot_lights(u)`** are the lights of the knots, with their strength last.
- It wants an open place with trees twelve to fifteen metres off. In a fight, `knots_are` and `giant_strikes` of [`horde`](../horde) join the two.
- All of it is drawn as one thread many times over, reckoned anew for each picture. Beyond 45 metres every second thread is left out.
