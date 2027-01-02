# images

Pictures from files and as files, in Orion alone.

```orion
choose read_png(read_file("boat.png") or ""):
    ok(boat) then picture(boat.width, boat.height, boat.pixels)
    error(why) then log_warn(why)
```

All that reads gives an `Image`: its width, its height and its pixels row by row from the top, each `0xAABBGGRR`.

| | |
|---|---|
| [`png`](docs/png.md) | reads and writes `.png` |
| [`jpg`](docs/jpg.md) | reads `.jpg`, whole or a few rows at a time |
| [`svg`](docs/svg.md) | reads a drawing of outlines at any size |
| [`aseprite`](docs/aseprite.md) | reads pictures that move, `.aseprite` and sheets |
| [`film`](docs/film.md) | says what leaps, jerks and stands still in a film or a running game |
| [`texels`](docs/texels.md) | packs pictures on the graphics card |
| [`qr`](docs/qr.md) | makes an address into a square for a phone's camera |
