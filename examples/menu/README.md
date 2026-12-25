# The lighthouse

A lighthouse at sea with all the menus of a game: a beginning, settings, a bag of things, a
pause and a question before one leaves. The menus are the orb `ui`, the sea is one shader
in `menu.or`, and the page adds nothing but a canvas.

```sh
orbit run examples/menu/menu.or                # in a window
orbit run examples/menu/menu.or -- read        # the menus as an AI reads them
orbit web examples/menu/menu.or
python3 -m http.server -d examples/menu 8099   # http://localhost:8099
```

Click the sky to send up a rocket. Mouse, finger, arrows and enter, or a pad.
