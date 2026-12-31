# vfx

Fire, smoke, fireworks, water and magic: effects are written as text, put together from small
parts, and hundreds of thousands of motes are moved and drawn on the graphics card. It is drawn
with [`render`](../../render/docs/render.md).

```
effect rocket:
    part shell:
        look = speck
        at_once = 1
        go = (0, 21, 0)
        falls = 9
        life = 1.7
        size = 0.16
        glows = [6]
    part stars:
        look = speck
        from = "shell"
        when = dies
        each = 260
        out = 13
        falls = 2.6
        life = 2
        size = 0.13
        colours = [(1, 0.8, 0.5), (0.1, 0.5, 1)]
        glows = [3, 1]
```

```orion
type State: render: Render, fx: Vfx, wall: Model, stones: Given

define begin(_s: Screen) -> State:
    stones = keep_data([copy(vec3(0, 1.5, -2), vec3(8, 3, 0.6), vec3(0.6, 0.56, 0.5))])
    edit fx = new_vfx()
    around(edit fx, [stands(stones)])
    choose learn_effect(edit fx, embed "rocket.effects"):
        ok(_n) then log_info("ready")
        error(why) then stop_with(why)
    State{render: new_render(), fx: fx, wall: model(box_mesh(vec3(1, 1, 1))), stones: stones}

define frame(it: State, s: Screen) -> State:
    edit now = it
    keep_up(edit now.fx, "fire", vec3(0, 0, 0), 0.8)
    if pressed(s, "space"): set_off(edit now.fx, "rocket", vec3(3, 0, 0))
    v = view(s, eye_round(vec3(0, 1.5, 0), 0.3, 0.2, 12), day(21), lights(now.fx))
    draw_scene(edit now.render, v, [copies(it.wall, it.stones, matte)] + stir(edit now.fx, v))
    now
```

- **What goes on is said again for every picture**: `keep_up(edit fx, "fire", at)`. What happens
  once is said once: `set_off(edit fx, "rocket", at)`, and it ends by itself. Both take how
  `wide` it is, the `way` it goes, a `paint` that tints it and how `much` of it there is.
- **It can be changed while it goes on.** `learn_effect(edit fx, words)` takes the effects of a text. One
  that has a name there is already is changed, and what flies does as the new text says from the next
  picture. What is wrong is told with its line, and then nothing is changed.
- **One effect starts another on the card.** A mote lets others be born when it dies, when it lands
  or as it flies, and those others too, without the program.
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
  goes by, such as what burns and what it spreads to, it works out itself. `spray_reaches`
  tells it where the water gets to.

| | |
|---|---|
| for a program | `new_vfx` `stir` `lights` `clear_air` `busy_of` |
| effects as text | `learn_effect` `effect_names` `effects_made` `add_form` `points_on` `add_model` |
| one in another way | `vary_effect(edit fx, "camp", "fire", Tuning{high: 0.6, parts: {"smoke": 0.3}})`: larger, higher, longer, calmer, brighter, faster, in a wind of its own, and more or less of a part |
| once | `set_off`, and in short `burst` `dust_cloud` `sparks` `water_splash` |
| for every picture | `keep_up`, and in short `fire` `smoke` `spray` `gust` `blown` |
| the world around it | `around` `vfx_stands` `on_ground` |
| for the game to go by | `spray_reaches` |
| an effect whose motion is code | `own_effect` `add_effect` `birth` `emit` |
| in one | `alive` `air_at` `mote_carried` `stopped` `chance` |

There from the beginning, one metre wide each: `fire`, `smoke`, `dust`, `sparks`, `spray`, `splash`,
`foam`, `slosh`, `steam`, `burst`, `torch`, `embers`, `magic`, `muzzle` and `firework`. They are written in [basic.effects](basic.effects) in the same
words, and `learn_effect` changes them as any other.

## The words

An effect has parts, blows and lamps. Each `part` is one kind of mote.

| where and when | | unless said |
|---|---|---|
| `at_once` `a_second` | how many are born when it starts, and for each second it goes on | |
| `after` `lasts` | when that begins, and how long `a_second` goes on after `set_off` | 0, 1 |
| `from` `when` `each` | born from the motes of a part above, when each of them `dies`, `lands` or `flies` | `dies`, 8 |
| `at` `wide` `high` | the middle, how far out, and how high above that | 0 |
| `born` | in a `ball`, on a `shell`, a `disc`, a `circle`, in a `box`, or on a `form("name")` from `add_form` | `ball` |
| `most` | how many there is room for at first; more is made when it is needed | |

| how they move | | unless said |
|---|---|---|
| `life` `life_spread` | seconds, and how much that differs, 0 to 1 | 1, 0.35 |
| `go` `out` `along` `spread` | speed: as said, outward, along the `way`, and any way by chance | 0 |
| `keeps` | how much of its mother's speed one that is born `from` another has | 0 |
| `follows` `wind` | how hard the air takes it along, and how much of the air's motion counts | 0.5, 1 |
| `falls` `lift` | metres a second, each second, down, and how fast it is borne up by the air | 0 |
| `whirl` `whirl_fine` | small whirls, metres a second, and how small they are | 0, 1 |
| `swirl` `pull` `pulls` | round the middle, in towards it, and how that pull differs over the life | 0, 0, 1 |
| `to` | the form whose points it is pulled to, one for each | |
| `meets` `back` `slides` | at the ground and walls it `passes`, `bounces`, `stays` or `ends`, and one that `sinks` ends also where it falls below the place it was set off at, as in water; speed kept back and along | `passes`, 0.35, 0.6 |
| `soaks` | how much sooner it dies where the air is wet | 0 |

| how they look | | unless said |
|---|---|---|
| `look` | `puff` `flame` `streak` `speck` `hoop` `glint` `haze` `ripple` `drop` `stain`, `band`, or `model("name")` from `add_model` | `speck` |
| `size` `size_spread` `sizes` | metres, how much that differs, and times that over the life | 0.1, 0.3 |
| `colours` `fades` `glows` | over the life: colour, how much is seen, and how much it shines | |
| `covers` `lit` | 0 only adds light, 1 hides what is behind; how much the light of the world counts | 0.8 for `puff`, else 0 |
| `shines` | the colour a `puff` glows with | fire |
| `bends` | how many metres a `haze` or `ripple` moves what is seen through it | |
| `long` `spin` `soft` | seconds of its way a `streak` shows, turns, and how soft it meets walls | |
| `flickers` `varies` `front` | 0 to 1, colours that differ, and metres nearer when it is decided what is in front | 0 |

`pulls`, `sizes`, `fades`, `glows` and `colours` take one to four values that are spread over the
life. A `band` goes through those that one mote leaves behind it, so it needs `from` and `when = flies`.

A `puff` is a cloud that has been worked out once on the card, in three dimensions and at four ages, with how much light
comes through it from six sides: it has shadow in its folds whichever way the light falls. A `flame` stands up along
its way, is drawn out and lets go. A `haze` is hot air that makes what is behind it dance, a `ripple` a ring that bends
it as a blast goes out, and a `drop` is water with the sky and the sun in it. A `stain`
lies down on what is solid within `size` of it, as soot after a blast, and what stands up is only stained at its foot. Smoke in the air shades the ground.

Forms and models are added before the text that names them is learnt.

A `blow` does something to the air: `go` and `along` push it, `heat` `smoke` `wet` fill it, `swell`
blows it apart and `clears` makes a hole in the mist, `wide` metres of it from `after` for as long as it
`lasts`. With `jet = true` it goes as far as the `way` takes it. A `lamp` has `at`, `reach`, `colour`,
`after` and `lasts`, and with `go`, `along` and `falls` it flies as a stone would that was thrown when the effect
began: beside a part that does the same and `follows` 0, as in `firework`.

## For a small game or a slow card

- An effect that nobody sets off costs nothing: no list is made for it and no shader is run.
- `new_vfx(plain: true)` leaves out the air. There is wind, and motes meet ground and walls, but
  smoke does not go round a house. That is one computation a picture and next to no memory.
- `fx.share = 0.5` lets half as many be born, each a little larger. What is far away gets fewer by itself.
- `busy_of(fx)` tells how many fly.

`fx.wind` may be changed at any time. `new_vfx(cell, across, high)` settles the box: 64 by 64
by 32 cells of half a metre to begin with. `around` is for when something has moved, and a few
times a second is enough while a house falls.

## Motion that is code

When the words are not enough, one function says how each mote goes on, and is run for all of them.

```orion
define snow(i: number, edit motes: list of Mote, births: list of Birth, cells: list of Cell, solids: Picture, heights: list of f32, room: Room):
    m = alive(i, motes[i], births, room)
    if m.age >= m.life:
        motes[i] = m
        return
    air = air_at(m.at, cells, room)
    motes[i] = stopped(mote_carried(m, add(air.go, vec3(0, -1, 0)), 3, 0, room), 0, 0, solids, heights, room)

flakes = add_effect(edit fx, own_effect("snow", shader_of(snow), flake_look, 8192))
emit(edit fx, flakes, Birth{..birth(vec3(0, 8, 0), 20), wide: 10, size: 0.03, life: 9})
```

It asks for what it wants by name, in any order after `motes`: `births`, `cells`, `solids`,
`heights`, `room`. `alive` gives a place to what is born, `air_at` is the air there, `mote_carried`
takes it along and `stopped` keeps it out of walls and ground. `flake_look` is a `look` of `render`
that reads `motes`. [`scenery`](../../weather/docs/scenery.md) makes its rain and snow so.

## How it works

1. What stands there is drawn into a picture of the box in layers, when it has changed.
2. The air is moved on by itself, pushed, and evened out so that as much leaves each cell as
   comes in. `fx.turns` is how many times at most, 14 to begin with: more is truer and takes longer. That many are only needed just after a blast. Else five are, since each picture goes on from the pressure of the one before.
3. All motes of all effects lie in one list. One work moves them, one stops them at the ground and walls, and
   two let new ones be born: a telephone's driver refuses them as one long shader, and what nobody needs in a
   picture is left out. Each reads the list as it was in the picture before, so one that is to be born finds its mother there and nobody has to count.
   An effect takes places in it when it is set off and gives them back when the last of them is gone.
4. Those that hide what is behind them are put in full order, farthest first. Those that only shine need no order. Two
   drawings show them all, whatever they look like; models are drawn by `render`, with light and shadow.

When nothing flies the air rests, and costs nothing. With `blown` it goes on until the mist has
closed, 26 seconds.

## What it does not do

- See walls thinner than a cell as thin: motes stop up to half a cell from them.
- Go on far outside the box: there is wind there and ground, but no walls.
- Fly more than 1,048,576 motes at once: what is set off beyond that is left out, and `busy_of` says `crowded`.
- Leave marks on what they hit, or carry lamps of their own: a `lamp` belongs to the whole effect.
- Let motes meet each other, or give clouds shadows on the ground.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
