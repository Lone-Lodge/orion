# aseprite

Moves that were drawn picture by picture: `.aseprite` files as they are saved, and the sheets that Aseprite and TexturePacker write.

A game of components in the plane only names its files, and has them in the scene and in the editor's rings (Space, **Pictures**, and **Plays** in the ring round one):

```orion
define pictures() -> table of PictureFile:
    {"fox": PictureFile{file: embed "art/fox.aseprite"},
     "coin": PictureFile{file: embed "art/coin.png", across: 8, fast: 12},
     "knight": PictureFile{file: embed "art/knight.png", json: embed "art/knight.json", tall: 2}}

pixel_art = true        # a pixel stays a square with clean edges
```

```
thing fox:
    picture = "fox.run"
    size = (1.5, 1)
    at = (4, 2)
```

- **A tag in Aseprite is a move**: `fox.run` is the tag `run` of `fox`, and `fox` alone is all of the pictures. In a sheet without tags `run_01.png` and `run_02.png` are the move `run`.
- **Each picture is seen for as long as the file says**, and tags go forwards, backwards or there and back. One that is to repeat once stops at its last picture, and
  begins anew when `picture` becomes it again.
- **Read as Aseprite shows it**: layers, groups, hidden ones, how strong they are, colours by number, linked cels, tilemaps, and how layers are mixed. Hue, saturation, colour and
  luminosity are laid as usual colours.
- The air round a picture is cut away, and pictures that are the same lie on the card once.

In a loop of your own: `read_aseprite(bytes)`, `read_sheet(image, json)` or `reel_in_rows(image, across, down, fast)` gives a `Reel`, and `add_reel(edit sheet, "fox", reel)` lays it on a
sheet of [`flat`](../../flat/docs/flat.md).

## Watch out for

- A sheet whose pictures lie on their side is refused: save it without rotation.
- A move whose pictures have very different times is made of at most 240 steps, so they may be a few thousandths of a second out.
