# jpg

The picture in the bytes of a `.jpg` file, which is what most photographs and many surfaces
of models are kept as.

```orion
choose read_jpg(read_file("bark.jpg") or ""):
    ok(bark) then picture(bark.width, bark.height, bark.pixels)
    error(why) then ...
```

The answer is an `Image`, the same as `read_png` in [`png`](png.md) gives. It reads
pictures in colour or grey, both those that are told square by square and those that come a
little at a time ("progressive"), but not the four colours of a printer. A picture of 2048 x
2048 takes about 0.25 s, and one that comes a little at a time 1 s. It does not write.

`open_jpg(bytes)` and `jpg_rows(edit reading, edit pixels)` read the same picture a few rows at a time, so that a game can go
on meanwhile. [`stream`](../../assets/docs/stream.md) does that.
