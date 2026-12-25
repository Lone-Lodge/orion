# png

A picture as the bytes of a `.png` file, that every program opens.

```orion
file_write("boat.png", png_of(width, height, pixels))
```

`pixels` go row by row from the top, each as `0xAABBGGRR`: what `screen_pixels` and
`read_pixels` in `gpu` answer. How see-through a pixel is does not come along.

It is made for pictures of a running game, so it is quick rather than small: 1280 x 800
takes about 80 ms. It only writes.

`zlib_of` and `crc_of` are what it is made with, for other files that are too: `ship` makes
`.zip` with them.
