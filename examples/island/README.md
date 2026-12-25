# The island

Everything on one island, and nothing told how the parts meet. Throw a bomb at the dam: the lake
runs down over the village, puts out what burns and takes the hay along, and those who live there
warn each other, run uphill and remember who did it. Throw one by a house and they fetch water
from the well. Lightning lights the roofs, rain puts them out, and at the end of the village
street a cave goes in under the hill.

```sh
orbit run examples/island/island.or              # a window; the menu has the keys, a pad works too
orbit run examples/island/island.or -- count     # the dam breaks, and what a step costs
orbit web examples/island/island.or
python3 -m http.server -d examples/island 8099   # http://localhost:8099
```

| | |
|---|---|
| the land | `island_lines` in island.or: ten lines for `plan` and `terrain`, and one for `cave` |
| what comes of what | island.rules, for `ability` |
| what people see and want | island.minds, for `mind` |
| the music and the sounds | island.tune, for `tune` |

A step uses only the world and the moves, so it is the same natively and in a page, and goes on
the same way after it has been saved and opened. A touch screen gets fewer people, smaller
ruins and simpler light (`go_light`). The nearest people have faces of `folk`, which are made one in a picture
after the first pictures, and those far away have a head of two round things.

It shows faces of `face`, so [LICENSE-ICT-FaceKit](../../orbs/face/LICENSE-ICT-FaceKit) and
[LICENSE-skin](../../orbs/face/LICENSE-skin) have to follow with it.

It takes about a minute and a half to build.
