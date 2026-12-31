# texels

Packs pictures on the graphics card, so that they take a quarter of the room there and are read faster. [`material`](../../materials/README.md)
packs what it has cooked with it, and [`stream`](../../assets/docs/stream.md) what it has fetched.

```orion
kind = packing_for("colour")                 # "bc7" on a computer, "astc" on a phone, "colour" where neither is
p = press_pixels(kind)
sheet = new_layers(kind, 1024, 1024, 1)
press_level(p, sheet, 0, 0, words, pixel_rows(kind, 1024, 1024))   # `words`: a kept list of pixels, 0xAABBGGRR
```

- **`packing_for`** takes `colour`, `plain` for other numbers from 0 to 1, or `pairs` for two numbers at a time.
- **Part of a level:** the last argument of `press_level` is the row that `words` begins with, a whole number of fours.
- One press packs any number of pictures of its kind. `forget_press` when no more are coming.
