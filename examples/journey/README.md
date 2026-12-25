# The country without an end

Mountains, seas, woods and a village every other kilometre, with roads between them and
people who go about their day. It is as large as whole numbers go, and none of it is in a
file: it is made while one walks, runs or flies, and there is no loading. On the
[`roam`](../../orbs/roam), [`vista`](../../orbs/vista), `terrain`, `rules`, `motion` and
`render` orbs.

```sh
orbit run examples/journey/journey.or                # in a window
orbit run examples/journey/journey.or -- count       # without one: twenty kilometres and back
orbit web examples/journey/journey.or
python3 -m http.server -d examples/journey 8099      # http://localhost:8099
```

W A S D walk, shift runs, F flies, space and C go up and down, B lights a beacon, and the
mouse looks around. The page has a map to drag, zoom and travel by, and buttons for a phone.

- **A region is two kilometres.** Its village, roads and houses go by its number and those
  of its neighbours alone, so roads meet at the border whichever side is made first.
- **People go by the clock.** Where somebody is follows from what time it is, so nobody is
  counted while there is no one to see them.
- **Houses far away are handfuls of boxes.** The village one stands in is built stone by
  stone, one house for each picture.
