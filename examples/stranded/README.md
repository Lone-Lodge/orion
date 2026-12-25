# Stranded

A car has stopped on a road in the woods at night. A film one plays, told by the orb
[`film`](../../orbs/film): choices against the clock, two parts to walk, one where nothing
may be touched, and four ends.

The story stands in `road.film` (`road.sv.film` in Swedish), and `stranded.or` only knows how
to draw the woods, move the people and make the sounds. In the page the film lies on a
timeline that can be dragged, with its text beside it: change a line, a shot or a time, and
the film follows at once.

```sh
orbit run examples/stranded/stranded.or             # arrows and enter choose, W A S D walk
orbit run examples/stranded/stranded.or -- read     # the film as a list, its faults, every end
orbit web examples/stranded/stranded.or
python3 -m http.server -d examples/stranded 8100    # http://localhost:8100
```
