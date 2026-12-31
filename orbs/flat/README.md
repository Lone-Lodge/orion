# flat

Games in the plane: a hundred thousand moving pictures in one draw, with light and soft shadows.

```orion
edit sheet = new_sheet(sharp: true)
fox = add_moves(edit sheet, "fox", [pixel_drawing([".rr.", "rrrr"], {"r": 4280303808 as u32})], 12)
edit world = new_flat(sheet)

# In each picture:
runs = Sprite{..sprite(fox, at, vec2(2, 1)), solid: 3}
draw_flat(edit world, eye, s, s.time, [backdrop(), haze(0.2), sprites(data([runs]))])
```

| | |
|---|---|
| [`flat`](docs/flat.md) | pictures, light and layers in one draw |
| [`shine`](docs/shine.md) | light and soft shadows in the plane |
| [`particles`](docs/particles.md) | fire, rain, snow and leaves as things in a scene |
| [`cutout`](docs/cutout.md) | figures in pieces that turn at their joints |
| [`swing`](docs/swing.md) | capes, tails and branches that sway |
| [`tiles`](docs/tiles.md) | worlds of tiles, and somebody who runs and jumps there |
