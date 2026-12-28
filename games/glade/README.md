# Bramblewick

From this directory with Orion 9804c6b8 on PATH, run `orbit run`.
For Windows web play, extract the ZIP, open a terminal beside index.html and run
`py -m http.server 8000 --bind 127.0.0.1` with Python 3 installed.
Open http://127.0.0.1:8000 in Chrome or Edge with WebGPU and graphics acceleration.
Use the same browser profile, host and port to keep local saves.

* Right-drag to orbit, wheel to zoom, View to reset. Aim at the ground surface.
* L switches daylight and dusk. P enters photo mode at full resolution. Orbit and zoom as usual, then press P or Escape to resume building.
* M toggles full (default) and middle rendering. I prints the active mode and average frame time over five intervals to the console.
* Castle opens the editable academy. Glade loads the small wall and path. Both are undoable.
* Tower (4) places a spire at the start of a drag. Drag farther for a taller tower.
* Hall (5) joins the drag endpoints with a pitched roof. Drag at least two world units.
* Pick Glade, then try Erase (3) on the path in front of the gate. Undo (Z) restores the arch. Redo with Y.
* Clear, drag a bow with Wall (1), then drag Path (2) across the middle at an angle.
  Gold marks preview your stroke. Release commits it once. Escape cancels.
  Grazes, short overlaps and crossings too near an end or another arch leave the masonry intact.
* Save writes one garden. Load replaces the current garden and resets undo history.
  Saves store terrain heights, stroke kinds, control points, seeds and building dimensions and angles. Trees stay fixed. Erase buildings by their ground footprint.

Run `orbit run check.or` for geometry, history and save checks.
Build the web ZIP with `orbit package bramblewick.or web`.

The picking workflow comes from Orion's Draw a village (examples/town at 18389b3e).
Town's draw_town creates the lines. Rules' spline_of and line_near share their
shape and use the visible widths here. Bramblewick keeps its own small-scale
stone courses and crossing filters for the lower walls and oblique arches.

### Edit walls and buildings

Choose Edit (6) and click a wall. Drag its gold points to reshape the wall and update gates.
Click a hall or tower and drag its body to move. Pull the gold handle vertically for wall height,
blue sideways for width, or pink vertically for roof height. A supporting hall has no roof handle.
Snap (N) uses a half-metre grid for wall points and half-metre steps along building axes.
Release commits one move. Escape cancels a drag. Each key press is a separate edit.

| Keys | Change |
| --- | --- |
| Q / E | Rotate in 7.5 degree steps |
| A / D | Narrow / widen |
| S / W | Shorten / lengthen a hall |
| F / R | Lower / raise the walls |
| G / T | Lower / raise the roof independently |

Load reads earlier Academy saves. Missing dimensions use the original stroke defaults.
Save writes the new dimensions in the same slot. Undo history lasts until Load or exit.
Matching collinear halls share a roof and facade. For a cross roof, clear the plot
and draw two long halls through each other's middles with Hall (5). Leave the
defaults on both. Each hall remains separately editable. Moving either away
restores the full roof. A valley needs equal width, eaves, rise and base elevation,
an angle of at least 30 degrees and room for the full crossing before both gables.
Short overlaps, T joins, stacked halls and mismatched roofs keep their previous
overlapping surfaces. This is exterior detail, with no walkable interior.
View restores the wide headland camera.

### The headland

Castle opens the terraced headland. Glade and Clear start flat. Pick Raise (7) or
Lower (8), then drag over land or water. The ring follows the ground and the dots
show the sweep. Release to apply one stroke. Escape cancels. Cycle Fine, Medium
and Wide with the size button or 9. Repeat a stroke to build higher or dig deeper.

The editable area is 30 × 30 metres. The 49 × 49 height grid spans −2 to 7 metres.
Sea level stays at −0.4. Lower land to flood it, or raise the bed to reclaim it.
Buildings stay level on foundations. Paths and walls follow local samples.
Steep changes can leave steps in paths. Older saves load flat. Load resets the
camera to the wide view for saved terrain.

### Hall finishes

Draw a hall at least 3.6 m long. Choose Door or Window and click a long wall
away from its corners. Town fits the nearest bay, with doors on the ground floor.
White / Red and Brick / Slate change the walls and roof together. The first
finish replaces the original facade with Town bays. The roof stays editable.
Move, turn or resize with Edit. Z and Y undo and redo. Fittings follow the hall
and are withheld when buried or too close to an end. Custom facades are separate
from automatic collinear merging. Stacking or shortening below 3.6 m suspends
customization until the hall is eligible again.
