# lampwood

A painted wood in the plane, with no picture file: trees, grass, ferns, glowing mushrooms, crystals, earth
and stone, a wanderer with a lamp, fireflies, and the light of every hour. It is the wood
that `orbit new <name> 2d` begins with.
[`flat`](../../orbs/flat) draws it, [`shine`](../../orbs/shine) lights it and [`tiles`](../../orbs/tiles) is the ground.

```orion
wood = new_wood_art()                       # once: it paints every picture
f = new_flat(wood.sheet)
map = tiles_from(rows, ".#%")               # air, earth, stone
growth = wood_on(wood, map, 0.5, (_x: f32, _y: f32) -> truth: true)
far = far_wood(wood, 36, 2.5)               # 36 metres wide, on ground 2.5 metres up

f.air = wood_air(21.5)
draw_flat(edit f, eye, screen, time, far_layers(far, night_at(21.5)) + [
    sprites(data(growth.still)),
    sprites(data(wanderer(wood, runner, body, gait, time))),
    tile_map(cells, grid, wood_kinds(wood)),
    sprites(data(growth.front))])
```

| | |
|---|---|
| `new_wood_art` | the pictures, as a `WoodArt`: its fields name them for `sprite` |
| `wood_kinds` | earth and stone for `tile_map` |
| `wood_on` | what grows on a map: `still` behind the ground, `front` before it |
| `lamp_post` | a post with a lamp, in three sprites |
| `far_wood`, `far_layers` | the sky, the stars and three rows of trees with mist between |
| `wood_air`, `night_at` | the light at an hour, and how much it is night |
| `new_gait`, `gait_on`, `wanderer` | who walks: how it moves, and its pictures |
| `new_flies`, `fly_on` | fireflies that the card moves, each of them a lamp |
| `in_view` | only the sprites the eye may see |
| `luck_of`, `cloudy` | the same chance each time, for a number and for a place |

## In a game of components

`use lampwood` in a game without `main` is a whole wood to run in. In the scene, `rows` is the ground, `runs = true` with `player = 1` the
one with the lamp, `lamp = true` a lamp on a post, `crate = true` a crate, and `hour` the time of day. It is in [`systems.or`](systems.or).
