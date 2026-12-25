# ways

Roads that find their own way between places, and who is out on them.

```orion
use ways

field = (p: Vec3) -> Footing: Footing{high: high_at(land, p), dear: if water_at(land, p) then 6 else 1}
net = roads_between(towns, low, high, 60, field)
loop road in net.roads: draw_road(road)

walk = errand(net.trips[0].way, 1.4, 20, 7)
now = where_now(walk, time)      # now.at, now.ahead, now.goes
```

- **`roads_between(places, low, high, cell, footing)`** joins all places that can be reached from one another
  with as little road as it takes. It goes round what is steep or dear, and over it where the way round would be
  longer than it is worth. Ways that go the same way share a road. `footing` says how high a place lies and how dear
  a metre is there: 1 is an even field, and less than 0 is where nobody can go.
- **`roads`** are the stretches between one crossing and the next, each once, to draw. **`trips`** are the ways
  from place to place along them, to send somebody on.
- **`errand(points, pace, rests, seed)`** is somebody who goes there and back, and rests at each end. **`where_now`**
  says from the clock alone where they are. Nothing is kept for each picture, so only those who are seen cost
  anything, and everybody is in the same place on every machine.

| | |
|---|---|
| roads | `roads_between` `no_roads` |
| who goes | `errand` `where_now` |

## What it does not do

- Nobody steps aside for anybody. For figures that find their way among others, take [`path`](../path) and
  [`throng`](../throng).
- The ground is not made even under a road: draw it as a line in [`terrain`](../terrain), which does that and
  builds the bridges.

`examples/continent` joins its towns and castles with them.
