# typeface

Real font rendering from TrueType (.ttf) files.

The parser covers the sfnt tables, cmap, glyf outlines and scanline fill. On top
of it sits the LABEL SPRITE: a whole line of text
rasterized into one keyed `Texture`, wrapped in a field-space `Sprite`. The
renderer's bilinear minification then scales it smoothly to any window size,
along the same path every other sprite takes.

A .ttf is big-endian binary. Fonts arrive as EMBEDDED blobs, so
a game binary carries its letters the way it carries its art.
