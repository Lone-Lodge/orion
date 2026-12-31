# flat

Games in the plane: a hundred thousand moving pictures in one draw, animated by the card, maps
of tiles, layers behind one another, mist, an eye that follows, and light with soft shadows on
all of it.

```orion
type Game: flat: Flat, eye: Scope, fox: number, at: Vec2

define begin(_s: Screen) -> Game:
    edit sheet = new_sheet(sharp: true)
    fox = add_moves(edit sheet, "fox", [pixel_drawing([".rr.", "rrrr"], {"r": 4280303808 as u32}), ...], 12)
    Game{flat: new_flat(sheet), eye: scope(vec2(0, 0), 12), fox: fox, at: vec2(0, 0)}

define frame(it: Game, s: Screen) -> Game:
    edit g = it
    glide(edit g.eye, g.at, s.step)
    fox = Sprite{..sprite(g.fox, g.at, vec2(2, 1)), solid: 3}
    lamp = Sprite{..sprite(g.fox, vec2(4, 3), vec2(0.3, 0.3)), glow: 60, tint: vec4(1, 0.7, 0.3, 1)}
    draw_flat(edit g.flat, g.eye, s, s.time, [backdrop(), haze(0.2), sprites(data([fox, lamp]))])
    g
```

- **A picture is a list of layers**, from the back to the front, and each is one draw, whatever
  it holds. `sprites` is a list of `Sprite`, `tile_map` a map, `haze` air that beams stand in, `backdrop`
  the sky with its sun.
- **Every layer can lie behind the plane.** `Layer{..sprites(trees), far: 0.6}` goes by slower the farther away
  it is, 1 not at all.
- **Light belongs to things, not to a list of lamps.** `glow` says how much light a metre of a
  sprite gives off, `solid` how much it stops. All of them light, shade and bounce, at no
  cost for each: see [`shine`](../shine).
- **`lit: 0` shows a layer as it was drawn**, in its very colours. Where every layer has it, no light is worked out at all.
- **The card does the moving.** Which drawing is next, grass in the wind and mist are worked out on the
  card. A list that is kept there, `sprites(kept)`, can be moved by a `work` of your own, and
  then a hundred thousand fireflies cost the program nothing.
- **It keeps up.** When pictures come late it draws fewer pixels, and says nothing about it. `fine` sets
  it by hand.

## Pictures

| | |
|---|---|
| `drawing_of(image)` | from a file, by way of `read_png` or `read_jpg` |
| `pixel_drawing(rows, colours)` | written as text, a sign for each pixel, so that a person or an AI can read it |
| `painted(width, height, paint)` | worked out, pixel by pixel |

They go on a `Sheet` with `add_drawing`, or `add_moves` for several that follow one another, and all are one
picture on the card. `round` in a `Drawing` makes it bulge, so that light falls on it as on a cushion, with
no other picture to paint. `glow` says which of its pixels glow: the glass of a lamp, not its iron. `drawing_leaning(image, lean)`
takes a second picture made with the first, in Blender for instance, that says how each pixel leans and glows.

**A picture with many in it** goes on as one, and is cut up there: `add_strip(edit s, "all", d, across, down)` for even squares,
`add_pieces(edit s, "all", d, pieces)` for pieces of any size with their empty edges cut off. Then
`add_moves_of(edit s, "runs", "all", from, count, 12)` is a move out of it, and with `once: true` it stops at its last picture. `Sprite.since` says when it began.

## Maps

`tile_map(cells, grid, kinds)` draws a kept list with a number for each tile, all of the map in one
draw, so a map of a million tiles costs no more than what is seen of it. A kind has **sixteen
drawings for its edges**, which lie *between* the tiles: each looks at the four tiles whose corners
it covers, and that is enough for every edge, corner and slope there is. `tile_shape` says where the
ground is in each of them. A `fill` that is seen through them can be many tiles wide, so nobody sees
that the ground repeats. Kinds with a higher number lie over those with a lower.

[`tiles`](../tiles) has the map itself, the ground of it for `physics`, and somebody who runs and jumps.

## The eye

`scope(at, high)` sees `high` metres from top to bottom. `glide` follows softly and as fast at any number of
pictures a second, `kept_within` stops at the end of the world, `jolt` shakes. `under` is where in the world
the mouse points, and `on_screen` the other way.

## Good to know

- Sprites are drawn in the order they lie in their list. Sort them yourself, by `at.y` in a game
  seen from above.
- What is drawn much smaller than it was painted flickers a little: nothing smaller is kept of it.
- `draw_flat(..., on: some(p))` draws on a picture instead of the screen.
- `ui` goes on top: call `draw_ui` after.

`tools/screen_test.sh`
looks at what it draws, natively and in a page.

## In a game of components

A game without `main` that uses `flat` is in the plane: `at` is two numbers, and what has `picture`, `size` and maybe `glow` and `tint` in the
scene is drawn. `singleton View` is what one sees: `view.at` and `view.high`. A system `-> list of Sprite` draws more. It is in [`start.or`](start.or).

| | |
|---|---|
| `send(edit world, PlaySound{sound: chime(), at: some(at), loud: 0.7})` | sounds once, from where it is in the picture. Without `at` it comes from everywhere |
| `system music(..) -> list of Playing` | what sounds all the time, `playing("music", ..)` |
| `edit pace: Pace` | `pace.speed = 0.3` is slow motion and 0 stands still; `pace.holds = 0.05` stops the game for a moment, as when a blow lands |
| `view.shaken = 0.3` | the picture shakes by so many metres, and calms down by itself |
| `stops()` | places for `orbit run -- still 1280 720 out_` and `orbit run -- flaws`, as in `engine` |

**The editor**, F1, takes hold of all that has a place in the scene: press it, pull it, turn it, size it, copy it, and put out new things from the ring on Space.
What is pulled is seen in the game at once and written in the scene's file. A thing in another goes with it. `editor_tools()` is a game's own tools,
`kit_tools()` those of a kit, and a kit whose things are not seen as `at` and `size` say defines `orion_room`, the room a thing takes in the picture.

**Light by hand.** Three more components, and *Light* and *Hour* in the rings of the editor write them:

```
thing lamp:
    at = (6, 4.5)
    light = (colour: (1, 0.72, 0.4), strong: 60, wide: 0.3)     # needs no picture. The wider, the softer its shadows
thing shade:
    at = (7, 3.4)
    size = (2, 0.3)
    casts = 30                                                   # stops light, seen or not: 3 is a bush, 30 is stone
thing hour:
    air = (up: (0.07, 0.09, 0.19), side: (0.09, 0.12, 0.23), sun: (0.14, 0.2, 0.36), sun_at: (0.45, 0.9))
```

A thing goes by itself with `goes = (over: 6, stops: [(when: 0, at: (0, 0, 0)), (when: 6, at: (9, 0, 0))])`, which *Draw its way* in the ring round it writes, see [`travel`](../camera/docs/travel.md).

The game's own pictures are the files that `pictures()` names, `.png` and `.aseprite`, see [`aseprite`](../images/docs/aseprite.md).

Fire, smoke and rain are `effect = (name: "fire")` in the scene, see [`particles`](../particles/README.md). A game that keeps a
sheet of its own gives it to `with_pictures` first, `keep_sheet(with_pictures(sheet))`, and has these and the files of `pictures()` too. *Physics shapes* in the ring shows what the game meets with: a kit or a game tells it in
`orion_bodies`, as `tiles` does.

A picture bends with `bends = (held: at_top)`: cloth and hair are held `at_top`, a flag `at_left`, and a tree or a tuft of grass `at_bottom`. `stiff` is 0 for cloth and 1 for a
board, `heavy` how much of the weight it feels and `light` how much of the wind. `hangs = (on: "hero", bone: "head", by: (0, 0.1))` lets it go with another thing, and with a bone
of it where the kit has an `orion_grip`. *Bend* in the ring round the thing sets all of it, and [`swing`](../swing/README.md) moves it. In a loop of your own it is `bent_along(sprite, points,
held)` in a layer of `bent_sprites`.

What `air` does not say is as the game or its kit has it. A kit that draws its pictures in their very colours gives its layers
`lit: orion_lit_by(g)`, as `arches` does: 0 when the scene says nothing of light, 1 when it has an `air`, and -1 when it has lamps but no `air`, which is by day. Then a lamp
makes what is near it brighter and nothing becomes darker. In a loop of your own it is `lamps_and_shades(f, lamps, shades)`, a layer that is only light.
