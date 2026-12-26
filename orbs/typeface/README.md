# typeface

Real font rendering from TrueType (.ttf) files.

The parser covers the sfnt tables, cmap (format 4: what is in Unicode's first 65,536), glyf outlines and kerning. It answers with outlines
and measures, and [`ui`](../ui) draws them on the graphics card.

Writing that is more than one sign after the other is here too:

- `directions` and `seen_order` say in which order a line with both directions is seen, by Unicode's rules
  (UAX 9, without the old signs that embed and override). `may_break` says where one without gaps can be broken.
- `joined_glyphs` gives Arabic letters the shapes they have beside each other, and `mark_spot` says where a mark stands,
  from the font's own GSUB and GPOS. Lookups that depend on more than the letters beside each other are not
  read, so choose a font that does without for Arabic: Almarai, Tajawal, Cairo and Vazirmatn give the same as HarfBuzz.
- `lacks` tells which letters of a text a font does not have.

A .ttf is big-endian binary. Fonts arrive as EMBEDDED blobs, so
a game binary carries its letters the way it carries its art.
