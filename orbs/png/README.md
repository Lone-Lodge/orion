# png

A picture as the bytes of a `.png` file, that every program opens, and back again.

```orion
file_write("boat.png", png_of(width, height, pixels))
```

`pixels` go row by row from the top, each as `0xAABBGGRR`: what `screen_pixels` and
`read_pixels` in `gpu` answer. How see-through a pixel is does not come along.

It is made for pictures of a running game, so it is quick rather than small: 1280 x 800
takes about 80 ms.

```orion
choose read_png(file_read("boat.png")):
    ok(boat) then picture(boat.width, boat.height, boat.pixels)
    error(why) then ...
```

`read_png` reads every kind but the interlaced, and there how see-through a pixel is does
come along. 2048 x 2048 takes about 0.2 s. For `.jpg` there is [`jpg`](../jpg/README.md).

`zlib_of` and `crc_of` are what it is made with, for other files that are too: `ship` makes
`.zip` with them.
