# The lighthouse

A lighthouse at sea with all the menus of a game: a beginning, settings, a bag of things, a
pause and a question before one leaves. It speaks seven languages, one of them from right to left, and begins in
that of the computer or the browser. What it says stands in `lines/`. The menus are the orb `ui`, the sea is one shader
in `menu.or`, and the page adds nothing but a canvas.

```sh
orbit run examples/menu/menu.or                # in a window
orbit run examples/menu/menu.or -- read        # the menus as an AI reads them
orbit run examples/menu/menu.or -- faults      # what is missing in lines/
orbit web examples/menu/menu.or
python3 -m http.server -d examples/menu 8099   # http://localhost:8099
```

Click the sky to send up a rocket. Mouse, finger, arrows and enter, or a pad.

The settings also have a language called `[Éñĝļîšĥ ~~~]`: every line longer and strange, to see what has too little room.
A line with new letters needs the fonts made anew with `tools/font_for.py`, `europe.ttf` with `--stretched`.
