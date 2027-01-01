# render

3D on the graphics card: models by the thousand, a sun that goes round, sky and clouds,
lamps, soft shadows, light from thing to thing, mirrors, haze with beams of sun, and grass. Everything in it is Orion, the shaders too, so it looks the same in
a window on Windows, Linux and Mac and in a page.

```orion
type State: render: Render, stone: Model, stones: Given

define begin(_s: Screen) -> State:
    State{render: new_render(), stone: model(stone_mesh(vec3(1, 1, 1), 0.08)), stones: keep_data(wall())}

define wall() -> list of Copy:
    loop i in 0 until 1000:
        collect copy(vec3(i % 40, i // 40 * 0.5, 0), vec3(0.95, 0.48, 0.6), vec3(0.6, 0.58, 0.55))

define frame(it: State, s: Screen) -> State:
    edit now = it
    v = view(s, eye_round(vec3(20, 4, 0), s.time * 0.1, 0.4, 35), day(s.time % 24))
    draw_scene(edit now.render, v, [copies(it.stone, it.stones, matte)])
    now

define main():
    show("Wall", 1280, 800, begin, frame)
```

- **A model once, copies by the thousand.** `model(mesh)` puts a mesh from `shape` on the
  card, and `copies(model, items, material)` draws it wherever the items say. An item is a
  `Copy`: place, turn, size and colour. A `Shown` from `rules` lies the same and can be
  handed over as it is.
- **`keep_data` for what stands still, `data` for what moves**, as in [`gpu`](../../gpu/docs/gpu.md).
- **`day(hour)`** is the light at a time of day, from 0 to 24: sun, dusk, moon and stars.
  It is a record, so change what you like: `Daylight{..day(9), fog: 80, clouds: 0.9}`.
  `haze` is how much of the light the air takes for every metre: 0.001 on a clear day, 0.01
  when beams of sun are to be seen between things, 0 for none.
- **`Material`** says how `rough` it is: below 0.45 it begins to mirror what stands around it, whether it is `metal`, if it has a `glow` of its
  own, and how uneven it is, in colour and to the light, `grain`. `matte` is stone, plaster and earth.
- **`grass(items)`** is tufts that move in the wind: `size.y` is how high one is, `paint` its
  colour. Some tens of thousands around the eye are enough, the ground does the rest.
- **`Lamp`** shines `reach` metres around. Hundreds of them are fine, since every place asks only
  those that reach it: what costs is how many reach the same place. The twenty-four that matter most
  to the picture throw shadows, eight on a telephone, and `render.shaded_lamps` may lower that.
  What a lamp sees of things that stand still is kept, so give those with `keep_data`.
- **`render.beams`** are lamps that do not shine all around: `spot(lamp, ahead, 0.8)` is a cone, and
  `shining_panel(lamp, ahead, 4, 2)` a surface that shines, as a window or a sign. They throw shadows too.
- **`render.marks`** are what has been left on things, from the orb [`marks`](marks.md): bullet holes, blood, mud, moss,
  soot and cracks. They lie on whatever is there, and `leave(edit r.marks, bullet_hole(at, facing))` adds one. Looks that
  use `lit` or `lit_with` get them by themselves; one that lights itself asks `with_marks` first and ends in `lit_worn`.
- **Layers one sees through**, as lacquer over opal or water over mud: a look begins with `just(skin)`, puts each layer on with
  `laid_on(worn, TopLayer{..}, back)`, and ends in `lit_worn`. Light fades on its way down and up, so what is deep is deeper
  in colour, and it is worked out twice at most, however many layers there are.
- **What the mouse points at** is somewhere along `way_to(v, s.mouse_x, s.mouse_y)` from
  `v.eye.from`.
- **An `Eye` can lean and be out of focus**: `Eye{..e, lean: 0.1, sharp_at: 4, blur: 0.6}`
  is sharp four metres away. The orb [`camera`](../../camera/docs/camera.md) has eyes for games and films.
- **What is not seen is not drawn**, and not what is smaller than half a pixel. The card
  finds that out by itself for each list of 64 items or more, for the eye and for each
  shadow, so put a whole world in one list. `from` and `until` in `Copies` are how many
  metres away it is drawn. What is behind other things is left out too: each picture is first
  asked by how far away things were in the one before, then again by how far away they are
  now, so nothing is missing when it comes in sight. `render.hides = false` turns that off.
- **`within`** in `Copies` is a ball that all of a list is in. The card does not sort lists of fewer
  than 64 items, so a large piece of ground is drawn in every picture and every shadow, unless it says where it
  is: `Copies{..copies(ground, one, matte), within: ball_round(mesh)}`.
- **`in_blocks`** in `Copies` is a model with few corners, for the light that bounces. The things round the eye are drawn in layers of
  64 x 64 pixels for that, a layer or two in each picture, and thousands of trees or a wide ground are far too fine for it.
  `mirrors` are drawn with it too. `flora` and `vista` have such models. The castle Bramblewick had 850,000 triangles in one layer without, and has 125,000.
- **`balls`** in `Copies` is for a list that one ball does not fit: several that all of it is in, one for each piece
  of ground for instance. What is left on things with `Render.marks` is then looked for only where some lies, which can
  cost as much as all the light on it. `are_marked(balls)` tells in which some lies, for who wants to make two lists of
  one: `vista` does so with its ground. `by_cells(items, model.reach)`
  makes them of what stands still: `marks_come` in every picture says when to ask `marked_side` for the two lists anew.
- **`mirrors`** in `Copies` are looks that work out what a level mirror shows as if it lay still, before the picture is drawn: the last
  one at half the size and those before it at an eighth, which it reads as `mirrors_far`. Rays side by side then go the same way, and the
  long way through the blocks is asked for few. `mirrored_in_blocks` answers what is there with how far off it
  is, and `mirrored_in_picture` lays what the picture shows over that, or over `mirrors_kept`, which is what `mirrors_far` has. A pixel of
  0 is no mirror. A look of its own that takes `mirrors: Picture` bends it by its waves with `from_mirrors`, what is close by less than
  what is far off, and adds the sky with `with_sky`. `vista` does so for its lakes.
- **`idle`** in `Copies` names the functions of a look of your own that have nothing to do now, as the one that paints ice
  in summer: `idle: ["paint_ice"]`. A card makes room for all that a look may come to do, also for what it never
  reaches. The look is made once more without them beside the game, and is whole again in the picture they are not named.
- **`mixed(meshes, 44)`** makes one model of many, so that trees, stones and houses can lie in
  one list. The card goes through each list several times for every picture, so on a phone it
  is the number of lists that costs, not how much there is in them. `as_kind(mixed, n, copy)`
  is the items for a thing that looks as mesh `n`. 44 is how many triangles a piece has: a
  larger mesh becomes several items, a smaller one is filled up.
  `mixed_over(mixed, meshes, 44)` lays other meshes in its place while the game goes on.
- **`Copies{..list, stays: true}`** says that items come and go in a list and none of them moves, as in a world one walks
  through. Then what comes is drawn into the shadows that are kept, and the rest is not taken for moving: without it the
  whole list flickers when it gets longer. A list from `keep_data` that is made again is taken to stand still as well; what
  moves is lent with `data`.
- **`coarser(copies, model, 40)`** draws the same items with a model of fewer corners from 40
  metres on. It answers two `Copies`; do it again with the last for a third model.
- **`near_and_far(near, far, 80)`** is the same for two lists with their own items, as when a
  simpler `mixed` house is other pieces. The light between things and the shadows take the form
  that is as fine as they are, also with `coarser`. `in_steps` is it for more lists than two.
- **`fine_model(in_pieces(mesh))`** is a model with any number of triangles. `in_pieces` in
  the orb [`detail`](detail.md) cuts it in pieces that get coarser step by step, and
  of each copy the card draws the pieces that are fine enough where it stands: a hundred
  million triangles can be in the world. `render.fault` is how many pixels a piece may be
  from where it should be, 1 to begin with. A look of your own is made with
  `own_look(f, cut: true)`.
- **`only_shadow(copies)`** throws the shadow of something that is not drawn itself, as for glass.
- **`seen_bent(copies)`** is for things whose look draws them nearer with `bent_away`, since they are seen from
  farther off than 900 metres. What is not in sight is left out of them as of all else.
- **`steadied(copies)`** is for what has `shade: false` and still hides what is behind it: grass, clouds, the sea. All
  else without a shadow counts as smoke and is drawn anew in each picture, so it flickers where few pixels are drawn.
- **`leafy(copies)`** says that these are leaves or straw, with gaps between: light that bounces
  gets by in part and lights them on both sides. Without it a few leaves count as a wall.
- **A game pays for what it wants.** `new_render(effort: simple())` is for a small and plain game: sun, sky, lamps and
  shadows close by, and nothing more. `middle()` adds shadows all the way out, dark corners, beams and glow, and `full()`
  light that bounces and mirrors of what is in the picture. A game that says nothing gets `by_device()`: `middle` on a
  telephone and `full` on others, less where that is what makes it too slow, and more again when it keeps up. `drawn_as`
  says which it is now. Any switch can be another: `Effort{..simple(), glow: true}`.
  `use_effort` changes it while the game goes on. What is switched off is neither made nor given room on the card.
- **How much there is of a thing goes by the level.** `quality("crowd", low: 0.3, medium: 0.6, epic: 1.5)` is 1 at "high", and the menu of
  `engine` has a row for each name that has been asked for. `set_quality` chooses the level, and another for a name alone.
  What is made once and kept is told with `follows_quality` when its level changes: so the materials get coarser in the same picture.
- **`use_edges` says how steps are taken off the edges**: "off", "fxaa", "msaa" or "taa". Left alone it is "taa" on a computer and "msaa" on a telephone.
- **On an HDR screen sun, fire and lamps are stronger than white**, up to three times, and the rest is as on any other.
  It is `dazzles` in the effort: on in `full`, and it costs nothing where the screen cannot. In a page only, so far.

  | on a telephone, `tests/speed/apples` | `simple` | `middle` | `full` |
  |---|---|---|---|
  | drawings in a picture | 18 | 34 | 45 |
  | pictures drawn on | 7.5 | 22 | 26 |
- **Light bounces** from what is lit to what is not, also from what is outside of the
  picture, and a room without windows is dark. `render.bounce` is 2 to begin with; 1 is less
  for the card to do, and 0 only takes light from what is in the picture.
- **Mirrors** show what is in the picture as it is, and what is beside or behind the eye as
  the blocks that light bounces on: right in place and colour, but without what is finer.
- **Mist** is what `render.fog` says, and it may be another for every picture:

  ```orion
  now.render.fog = some(Fog{..new_fog(0.08), banks: [Bank{at: torch, wide: 3, high: 2, thick: -0.3}]})
  ```

  Sun, shadows and lamps shine in it, it lies on the ground and drifts with `mist.wind`. A
  `Bank` is more of it at a place, or a hole when `thick` is below 0. `none` is no mist, and
  costs nothing.
- **A sky with clouds** is the orb [`heaven`](../../sky/README.md). It fills in `render.heaven`: how much
  of the sun the clouds let through to the land, and a picture of the whole sky for mirrors.
- **An eye that gets used to the light**: `r.pupil = some(new_pupil())`. Who comes into a cave
  sees little at first and more after some seconds, and is dazzled on the way out. After a cut,
  or when somebody is somewhere else at once, `see_anew(edit r)`. `none` costs nothing.
- **Each place its own colours**: `r.mood` is how the picture is coloured last, and `mood_at`
  mixes the moods of places as one goes between them:

  ```orion
  cold = Mood{..new_mood(), darks: vec3(0.8, 1, 1.2), contrast: 1.1}
  r.mood = some(mood_at(new_mood(), [MoodPlace{at: cave, within: 10, fades: 15, mood: cold}], eye.from))
  ```
- **What one sees through comes last** in the list, with `shade: false`. What has no look of its own is solid all the same.

## A look of your own

Grass, water, lava: write how it is coloured, and let `lit` do the light.

```orion
define paint_grass(s: Surface, air: Air, lamps: list of Lamp, near_shade: Picture, far_shade: Picture, lamp_shade: Picture, open: Picture) -> Vec4:
    green = mix(vec3(0.07, 0.13, 0.02), vec3(0.2, 0.2, 0.04), noise(s.place))
    k = Skin{colour: green, facing: norm(s.facing), rough: 0.95, metal: 0, glow: 0}
    finished(lit(k, s, air, lamps, near_shade, far_shade, lamp_shade, open), s.place, air)

grass = Copies{..copies(ground, items, matte), look: some(own_look(shader_of(paint_grass)))}
```

It asks for what it needs by name, in any order: `air`, `material`, `sheet`, `lamps`,
`near_shade`, `far_shade`, `lamp_shade`, `open`, `depths`, `before`, `before_air`, `blocks`, `behind`, `through`, `mist_picture`, and whatever is in `more`: `more: {"heights": given}`.

A look that adds the light of lamps in its own way goes through `lamps_at(place, lamps)`, as in
[`lamps`](lamps.md), and asks `lamp_gets_to(place, facing, its, lamp_shade)` for the shadow.

**Skin** is ready made: `look: some(skin_look())`. Light goes a few millimetres into it, so
shadows on it have a warm edge and an ear glows with the sun behind it. The same for wax, leaves and
marble in a look of your own is `lit_skin(k, s, lets, ...)`, where `lets` is how many metres each colour gets in, and
`sun_into(place, air, lets, near_shade, far_shade)` how much of the sun is left at a place inside.
They see no finer than the shadows are drawn: give a face from close by a `Daylight.reach` of 1.

What it answers is light, where twice as much is twice as much and nothing is too bright;
the picture is made into the colours of a screen when all is drawn. For water and glass:

- `mirrored(place, way, air, depths, before, before_air, blocks)` is what is seen from a place
  along a way: the things in the picture, the blocks, or the sky. Hand it to `lit_with` as what is `seen`.
- `behind_at(place, air, depths, behind)` is what is solid behind a place, and how far
  behind. Move the place a little and it is bent, as through waves.
- `seen_through(place, way, rough, splits, air, depths, through, blocks)` is what is seen through glass, clear or
  frosted, from where the light leaves it. `through` is what is drawn before that look in the list, in six
  sizes, and is only made when a look asks for it. The orb [`glass`](glass.md) is made with it.
- `in_mist(colour, place, air, mist_picture)` puts the mist before what has `shade: false`.
  Do it last. What throws shadows gets its mist by itself, and there it does nothing. What is added as light, as sparks,
  is multiplied by `through_mist(place, air, mist_picture)` instead.
- `whole_sky(way, air, blocks)` is the sky with its clouds when there are any, and `sky(way, air)` else.
- `uneven(facing, slope, much)` with the slope of `noise_slope` makes a surface rough to the
  light without more corners.
- `close_grain(own, pixel_wide(place, air))` is what one sees of stone, bark or earth only from close by: grain of
  14 and 5 millimetres as a slope, and in `.w` how much lighter it is. Farther off it is nothing. `slanted` is
  `noise_slope` turned aside, for a layer whose squares would be seen.
- `split_rock(own, bent, pixel_wide(place, air))` is rock that has split along three ways: how each side leans, for `uneven`,
  and in `.w` how deep in a crack the place is. Bend it by some noise.

A corner function of your own gets the corners packed, 16 bytes each: `corners: list of PackedCorner`, and
`unpacked_corner(corners[n])` is a `Corner`. Who fills in a `Model` by hand gives it `keep_data(packed_corners(mesh.corners))`.

| | |
|---|---|
| for a program | `new_render` `simple` `middle` `full` `by_device` `effort_named` `use_effort` `quality` `Quality` `qualities_asked` `quality_level` `quality_names` `set_quality` `follows_quality` `no_longer_follows` `use_edges` `drawn_as` `draw_scene` `view` `model` `fine_model` `copy` `copies` `ball_round` `coarser` `near_and_far` `in_steps` `leafy` `steadied` `only_shadow` `seen_bent` `bent_away` `matte` `grass` |
| eye and light | `eye_at` `eye_round` `look_through` and `eye_in_use` for a tool that sees with an eye of its own, `sharpen_at` for what is sharp in it, `at_hour`, `hour_seen` for its hour, `way_to` `day` `stands_still` |
| a world whose middle moves | `move_picture` |
| the picture as a whole | `picture_of` for one by itself beside the game's, `tone_with` for the colours of a tool's own, `picture_drawn` to paint with what was just drawn, `new_pupil` `see_anew` `new_mood` `mood_at` `mix_moods` |
| mist | `new_fog` `new_mist` `own_mist` `mist_at` |
| in a look of your own | `own_look` `stand_whole` `stand_cut` `own_form` `own_depth` `own_going` `write_going` `read_seen` `lit` `lit_leaf` `lit_blade` `lit_with` `lit_but_sun` `lit_skin` `skin_by_day` `lamp_gets_to` `sun_into` `skin_look` `mirrored` `behind_at` `seen_through` `sun_at` `finished` `in_mist` `through_mist` `sky` `whole_sky` `on_sky` `way_on_sky` `noise` `noise_slope` `slanted` `close_grain` `split_rock` `pixel_wide` `uneven` |

How thick the mist is can be a function of your own too, that reads what it wants from
`Fog.more`, by name:

```orion
define valley(s: InAir, mist: Mist, banks: list of Bank, heights: list of f32) -> Vec4:
    m = mist_at(s.place, mist, banks)
    vec4(m.x, m.y, m.z, m.w * (if s.place.y < ground(s.place, heights) + 2 then 1 else 0.1))

fog = Fog{..new_fog(), look: some(own_mist(shader_of(valley))), more: {"heights": given}}
```

## How a picture is made

1. What the sun sees, in up to four rings round what the eye looks at, each coarser than the one
   within, out to `Daylight.reach` metres, and one ring beyond that where there is room for a
   fourth. That gives the shadows. What stands still is kept, and drawn anew when a ring moves
   along, something in it changes, or after three seconds; what moves is laid over it. So say
   what stands still with `keep_data`. An edge is wider the farther the shadow falls, but not
   on a telephone.
2. How far away everything is, and from that how much sky each place sees: corners and
   the ground under things get darker, and get light from what stands there instead. That
   light is read in the picture before, so it goes on from thing to thing.
   With `bounce` it comes from blocks instead: the world round the eye as 64 by 32 by 64 of
   them, each with the light that leaves it on both its sides, a few layers drawn anew for every picture.
   Round those lie as many again, four times as large each way and drawn anew a fourth as often. Between
   the blocks lie points, one for two blocks each way, that send rays until they hit a block or the sky.
   They always send the same rays, so the light stands still where nothing changes, and
   what one sees reads the points round about. A lamp that is lit or put out, or a sun that moves,
   makes blocks and points hurry for a moment.
3. Where the haze misses the sun, a quarter as large: the rest are beams.
4. The picture, as light: sun, sky, lamps, mirrors, haze.
5. The mist, when there is any: the air out to `mist.reach` metres in 32 layers of 96 by 54,
   first how thick each is, then the light in it, then all of it on the way to the eye.
6. The glow around what is bright, near and far, then colours, and soft edges.

It is drawn with up to two pixels for each that is seen, sideways and down, and with fewer
when the card is late or the screen is so dense that nobody tells them apart. A card that is late
also gets coarser pieces, shadows that last for some pictures and less light to follow.
`new_render(1.5)` settles it, and leaves nothing out.

A look with corners of its own may move them farther out than the model reaches: say so in
`Model.reach`, or put 0 there and all of them are always drawn. `own_form(corners, pixels)` is
such a look. How deep it is, how it throws shadows and how it moves are worked out with the same corners, once
more with what they were given in the picture before, so nothing else has to be told. `moves: ["bones"]` names what
changes when not all of it does: a page gives corners at most 8 lists, and those from before are among them. What
changes and found no room is drawn right, but only with what one picture has: coarser edges and more flicker.
`clear: true` is for what one sees through. A look with holes gives `Copies.depth` and `Copies.went` itself:
`own_going(corners, moves, holes)`, where `holes` answers `write_going`. The number of an item in
such a look is its number among those that are drawn.

How a list moved is known by which model it is of and its order among the lists of that model. When lists of one
model come and go, give each thing a name that it keeps: `named("wolf 7", lists)`. Items of one list
that come and go or change places keep a number each: `with_numbers([4, 7, 9], lists)`.

What is seen of all lists is worked out in one go, however many they are. Things that move by themselves are
still best kept in few lists, since each is drawn by itself.

## The same things from elsewhere

`show_beside([SideView{name: "above", width: 600, height: 400, eye: eye, busy: false}])` before `draw_scene`, and `picture_beside("above")` is what is seen from there.
Give the list anew when it changes, and `[]` when nobody looks. At most one of them is drawn for each picture of the game, and none while nothing has changed.

## DLSS, FSR and pictures in between

`use_upscaler(by, detail)` lets NVIDIA's DLSS (`"dlss"`) or AMD's FSR 3.1 (`"fsr"`) make the sharp picture out of few pixels, in a Windows program where
their libraries lie beside the game. `"auto"` is DLSS on RTX 40 and newer (on an RTX 3050 it takes 3.5 ms at 3440 x 1280 against 0.8 for the engine's own way), and `"own"` the engine's own way, which is also what a page, a Mac and every other
card has: nothing has to be asked first. `detail` is how many pixels are drawn: `"native"` all of them (NVIDIA calls that DLAA), `"quality"` two of three each way,
`"balanced"`, `"performance"` one of two, `"ultra"` one of three, and `"auto"` goes by how fast the card is. `show_between(true)` shows pictures between those that are drawn, on every
card. That wants 60 drawn a second, and what is pressed is seen a little later. A game says all of it under `picture` in its [settings](../../ui/docs/settings.md).
How to get the libraries is in [`gpu`](../../gpu/docs/gpu.md).

## What it does not do

- Shadows from more than twenty-four lamps at once: the rest shine through what stands in the way.
- Soft shadows that follow how large a panel is: it throws them from its middle.
- Shadows from lamps that follow leaves in the wind, when nothing else in their list moves.
- Mirrors of what is outside of the blocks and not in the picture: there the sky takes over.
- Light from thing to thing outside of the blocks, 128 metres across when one looks at something
  close and more when it is far away: there it goes five metres, and only in the picture.
- See walls thinner than a block as thin, half a metre close by and two metres farther off: light may leak past them.
- Leave out what is hidden in a list of fewer than 64 items that is not cut in pieces.
- Mist that shades itself or the ground, and mist farther away than `mist.reach`: there it is
  as `haze` says.
- Things that throw shadows from more than 120 metres above what the eye looks at.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
