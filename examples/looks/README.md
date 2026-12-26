# Four looks

One game's menus as stone, neon, a storybook and candy. The program is the same; each look is a
file, `stone.theme` and so on. The bag, the talk, the settings and what stands on the screen
while one plays come from the orb `widgets`.

```sh
orbit run examples/looks/looks.or               # in a window
orbit run examples/looks/looks.or -- read       # every screen as an AI reads it
orbit run examples/looks/looks.or -- check      # what cannot be read or has no room; nothing is good
orbit web examples/looks/looks.or
python3 -m http.server -d examples/looks 8099   # http://localhost:8099
```

- **1 to 4** strike, **I** is the bag, **Q** the ring of feelings, **O** the settings, **E** talks to
  Rut. Mouse, finger and pad do the same.
- **The settings** change the look while one watches: corners, room, letters, speed. Change to
  German, whose words are long, and everything makes room.

Icons: Phosphor (MIT, `phosphor.LICENSE.txt`). Fonts: `fonts.LICENSE.txt` (SIL Open Font License).
