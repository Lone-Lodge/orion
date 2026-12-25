# vfx

Fire, smoke, dust, sparks and water by the thousand, on the graphics card, in air that goes
round what stands there. It is drawn with [`render`](../render/README.md), and like the
shaders there each effect is an ordinary function in Orion.

```orion
type State: render: Render, fx: Vfx, wall: Model, stones: Given

define begin(_s: Screen) -> State:
    stones = keep_data([copy(vec3(0, 1.5, -2), vec3(8, 3, 0.6), vec3(0.6, 0.56, 0.5))])
    edit fx = new_vfx()
    around(edit fx, [stands(stones)])
    State{render: new_render(), fx: fx, wall: model(box_mesh(vec3(1, 1, 1))), stones: stones}

define frame(it: State, s: Screen) -> State:
    edit now = it
    fire(edit now.fx, vec3(0, 0, 0), 0.8)
    if pressed(s, "space"): burst(edit now.fx, vec3(3, 1, 0), 4)
    v = view(s, eye_round(vec3(0, 1.5, 0), 0.3, 0.2, 12), day(21), lights(now.fx))
    draw_scene(edit now.render, v, [copies(it.wall, it.stones, matte)] + stir(edit now.fx, v))
    now
```

- **What burns or smokes is said again for every picture**: `fire`, `smoke`, `spray` and
  `gust`. What happens once is said once: `burst`, `dust` and `sparks`.
- **The air is real.** It is a box of cells around what the eye looks at. Heat rises, wind
  blows, a blast pushes, and it goes round walls and in through a gap, with everything that
  flies in it. `around` says what stands there, by the same lists that are drawn, and
  `on_ground` how high the ground is, as `hills` in `physics` has it.
- **Fire gives light**, `lights(fx)`, and smoke takes it: clouds are lit by the sun through
  the smoke in between, by the sky and by the lamps.
- **It is in the mist of `render`**: `now.render.fog = some(blown(edit now.fx, new_fog(0.08)))`,
  said for every picture after `stir`. Fires and blasts make holes in it, that drift with the
  air and close again in half a minute. Without it the mist is there, but nothing moves it.
- **Nothing comes back to the game.** Two cards do not agree to the last bit, so what a game
  goes by, such as what burns and what it spreads to, it works out itself. `examples/blaze`
  does, and `spray_reaches` tells it where the water gets to.

| | |
|---|---|
| for a program | `new_vfx` `stir` `lights` `clear_air` |
| for every picture | `fire` `smoke` `spray` `gust` `blown` |
| once | `burst` `dust` `sparks` |
| the world around it | `around` `stands` `on_ground` |
| for the game to go by | `spray_reaches` |
| an effect of your own | `own_effect` `add_effect` `birth` `emit` |
| in one | `alive` `air_at` `carried` `stopped` `chance` |
| as clouds look | `cloud_corner` `cloud_paint` |

`fx.wind` may be changed at any time. `new_vfx(cell, across, high)` settles the box: 64 by 64
by 32 cells of half a metre to begin with. `around` is for when something has moved, and a few
times a second is enough while a house falls.

## An effect of your own

One function says how each mote goes on, and it is run for all of them at the same time.

```orion
define snow(i: number, edit motes: list of Mote, births: list of Birth, cells: list of Cell, solids: Picture, heights: list of f32, room: Room):
    m = alive(i, motes[i], births, room)
    if m.age >= m.life:
        motes[i] = m
        return
    air = air_at(m.at, cells, room)
    motes[i] = stopped(carried(m, add(air.go, vec3(0, -1, 0)), 3, 0, room), 0, 0, solids, heights, room)

clouds_look = look(shader_of(cloud_corner), shader_of(cloud_paint))
flakes = add_effect(edit fx, own_effect("snow", shader_of(snow), clouds_look, 8192, sorted: true))
emit(edit fx, flakes, Birth{..birth(vec3(0, 8, 0), 20), wide: 10, size: 0.03, life: 9})
```

It asks for what it wants by name, in any order after `motes`: `births`, `cells`, `solids`,
`heights`, `room`. `alive` gives a place to what is born, `air_at` is the air there, `carried`
takes it along and `stopped` keeps it out of walls and ground. The look reads `motes` and, by
name, `order`, `cells`, `room`, `puffs`, `flames` and all that `render` has. `cloud_corner`
needs `sorted`, which draws what is farthest away first.

## How it works

1. What stands there is drawn into a picture of the box in layers, when it has changed.
2. The air is moved on by itself, pushed, and evened out so that as much leaves each cell as
   comes in. `fx.turns` is how many times: more is truer and takes longer.
3. Every mote goes with the air, falls and is stopped. Clouds are sorted a little in each picture.

When nothing flies the air rests, and costs nothing. With `blown` it goes on until the mist has
closed, 26 seconds.

## What it does not do

- See walls thinner than a cell as thin: motes stop up to half a cell from them.
- Go on far outside the box: there is wind there and ground, but no walls.
- More than 8,192 clouds, flames and sparks and 16,384 drops at once: the oldest go first.
- Give clouds shadows on the ground.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
