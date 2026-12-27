# Bramblewick

From this directory with Orion 1582fac7 on PATH, run `orbit run`.
For Windows web play, extract the ZIP, open a terminal beside index.html and run
`py -m http.server 8000 --bind 127.0.0.1` with Python 3 installed.
Open http://127.0.0.1:8000 in Chrome or Edge with WebGPU and graphics acceleration.
Use the same browser profile, host and port to keep local saves.

* Right-drag to orbit, wheel to zoom, View to reset. Aim at ground level.
* Try Erase (3) on the path in front of the gate. Undo (Z) restores the arch. Redo with Y.
* Clear, drag a bow with Wall (1), then drag Path (2) across the middle at an angle.
  Gold marks preview your stroke. Release commits it once. Escape cancels.
  Grazes, short overlaps and crossings too near an end or another arch leave the masonry intact.
* Save writes one garden. Load replaces the current garden and resets undo history.
  Only control points, stroke kinds and seeds persist. Scenery stays fixed.

Run `orbit run check.or` for geometry, history and save checks.
Build the web ZIP with `orbit package bramblewick.or web`.

The picking workflow comes from Orion's Draw a village (examples/town at 18389b3e).
Town's draw_town creates the lines. Rules' spline_of and line_near share their
shape and use the visible widths here. Bramblewick keeps its own small-scale
stone courses and crossing filters for the lower walls and oblique arches.
