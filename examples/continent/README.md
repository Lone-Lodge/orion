# A continent of one's own

Drag land out of the sea, pile up mountains, wake a volcano, spread forests, deserts and snow, let a
river find its way to the sea, and set castles, towns and a giant tree. Roads find their own
way between them and people live there. Then go down and walk among them.

```sh
dist/orbit.exe run examples/continent/continent.or           # in a window
dist/orbit.exe run examples/continent/continent.or -- count  # how long it takes, and is it the same
dist/orbit.exe web examples/continent/continent.or           # for index.html
```

- The land is a [`relief`](../../orbs/relief) that [`terrain`](../../orbs/terrain) fills in, and
  [`vista`](../../orbs/vista) draws it, from the map down to the grass.
- A castle is the ring of [`plan`](../../orbs/plan): every stone when one is close, and towers and
  roofs from far away. As on a map, it is drawn larger the farther off one is.
- A town is a ring that `plan` fills with streets, houses, a square and a wall, and fields outside it.
- The roads are [`ways`](../../orbs/ways): they go round the hills, over the rivers and meet where
  that is shorter. Everybody on them is where the clock says, so only those who are seen cost anything.
  Close by they are drawn by [`throng`](../../orbs/throng).
