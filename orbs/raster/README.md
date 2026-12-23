# raster

The first render block behind the ORI 3D seam (`ori_scene`). Pure software:
world-space triangles in, flat-shaded pixels out, plus BMP and PNG encoders so
a frame can become a file anywhere. That is the whole `orbit shot` story.

No window, no GPU. A block that draws is a block that can be replaced by one
that draws faster.

## The pipeline

View transform (translate, yaw, pitch) -> cheap near-plane cull -> perspective
projection -> z-buffered edge-function fill with one fixed light. Every step is
the simplest version that makes a correct, legible picture.

## Watch out for

`bmp_of(pixels, w, h)` builds a whole image in ONE call, and that is
deliberate. The header and the body used to be two public lists that a caller
joined, and the picture died at that boundary: the bytes were written whole
inside and read real at the caller's `text_of`, so every byte came back a
denormal and the image was black at exactly the right file size.
