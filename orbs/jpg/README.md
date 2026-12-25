# jpg

The picture in the bytes of a `.jpg` file, which is what most photographs and many surfaces
of models are kept as.

```orion
choose read_jpg(file_read("bark.jpg")):
    ok(bark) then picture(bark.width, bark.height, bark.pixels)
    error(why) then ...
```

The answer is an `Image`, the same as `read_png` in [`png`](../png/README.md) gives. It reads
the ordinary kind, in colour or grey, and says so when it is given the kind that comes a
little at a time ("progressive"). A picture of 2048 x 2048 takes about 160 ms. It does not
write.
