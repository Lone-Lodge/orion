# typeface

Real font rendering from TrueType (.ttf) files.

The parser covers the sfnt tables, cmap, glyf outlines and kerning. It answers with outlines
and measures, and [`ui`](../ui) draws them on the graphics card.

A .ttf is big-endian binary. Fonts arrive as EMBEDDED blobs, so
a game binary carries its letters the way it carries its art.
