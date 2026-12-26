# A continent of one's own

Drag land out of the sea, pile up mountains, wake a volcano, spread forests, deserts and snow, let a
river find its way to the sea, and set castles, towns and a giant tree. Roads find their own
way between them and people live there. Then go down and walk among them.

```sh
dist/orbit.exe run examples/continent/continent.or           # in a window
dist/orbit.exe run examples/continent/continent.or -- count  # how long it takes, and is it the same
dist/orbit.exe web examples/continent/continent.or           # for index.html
dist/orbit.exe package examples/continent/continent.or android   # an app for a telephone
```

- The land is a [`relief`](../../orbs/relief) that [`terrain`](../../orbs/terrain) fills in, and
  [`vista`](../../orbs/vista) draws it, from the map down to the grass.
- All of it is painted, by [`mini`](../../orbs/mini), and the houses, walls, castles, wagons and folk are those of
  [`playset`](../../orbs/playset). As on a map they are drawn larger the farther off one is.
- A town is a ring that [`plan`](../../kits/plan) lays out with streets, plots, a square and a wall, and fields outside it.
- The roads are [`ways`](../../orbs/ways): they go round the hills, over the rivers and meet where
  that is shorter. Everybody on them is where the clock says, so only those who are seen cost anything.
- A line can be a wall, a road, a river, a fence or a belt of trees, and changed afterwards: take hold of one of its
  points, or of the line between two. A road through a wall gets a gate, and one over a river a bridge.
- Every zone has an air of its own: down in a wood, a desert or among ashes the light, the sky and the haze are others, and
  fog drifts along the ground. In the evening the light of the sky is put down, and lamps are what one sees by.
- What is new pops up out of the ground, one piece after another, each with a small knock of stone or wood.
- What a change leads to is worked out in steps, one for each picture. If one fails, the page calls `recover`, and the
  land is as it was when all of it was last built. `-- shake 7` lets a hand do whatever it likes, to look for such faults.
