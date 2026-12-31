# world_map

A map made of the world itself, so it is always right. From afar it is a drawn sheet, and as one comes nearer the hills, the woods and the
houses rise out of the paper until it is a small model of the land. A round map in the corner of the screen is the same one, seen close.

A function tells what there is at each place, and the houses are the game's own:

```orion
use math
use render
use terrain

define spot(x: f32, z: f32) -> MapSpot: MapSpot{high: land_at(x, z), water: depth_at(x, z), path: if on_road(x, z) then 1 else 0}

land = map_land(vec2(-300, -300), vec2(300, 300), spot, trees)
houses = loop c in town: collect on_map(land, c)

edit r = map_render()
eye = map_moved(land, eye, pull, wheel, turn, on: mouse, wide: 1.6)
sheet = map_picture(edit r, land, eye, 1600, 1000, time, houses)
```

- `map_land` takes a second or so: make it with [`soon`](../../gpu/docs/soon.md).
- Ask for a picture before the game's own is begun, and show it with `image` of [`ui`](../../ui/docs/ui.md), where `corner` makes it round.
- `map_place` says where in the picture a place in the world is, for signs and for "you are here". `map_under` says what lies under the mouse.
- A map in a corner has `turned` as one looks and a `tilt` of its own. It costs nothing in a picture where it is not drawn.
- `far` goes from `map_near` to `map_far`, and `map_rise` says how much of a model it is there.

[`games/darkwood/chart.or`](../../games/darkwood/chart.or) has both: a page one pulls, turns and travels by, and a round one.

| | |
|---|---|
| the land | `MapSpot` `MapLand` `map_land` `map_high` `on_map` |
| who looks | `MapEye` `map_moved` `map_between` `map_rise` `map_near` `map_far` |
| the picture | `map_render` `map_picture` `map_place` `map_under` `map_eye` |
