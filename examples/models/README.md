# Your own models

A stage where files stand and move: models from Blender (`.glb`) and recorded sounds (`.wav`).
A whale, a dancing robot and a tune come with it, packed in the program by `embed` when it is
built. In the page one drops in files of one's own, and they never leave the browser.

```sh
orbit run examples/models/models.or                        # in a window
orbit run examples/models/models.or -- fox.glb steps.wav   # with files of your own
orbit web examples/models/models.or
python3 -m http.server -d examples/models 8099             # http://localhost:8099
```

Press a figure and drag it, or drag beside it to look around. In the window, left and right go
through its movements. The page has buttons for them, and for how many, how large and how
fast. A sound goes to the figure that is chosen: it is heard from where that one stands, and
follows its pace.

A model with arms and legs can also walk by itself: then it goes where it is dragged by the
rules of `motion`, and not as recorded. And a wooden man beside it can imitate all it does.

It is all in `models.or`: `glb` reads and draws, `sound` reads and plays, `assets` fetches what
was dropped, and going from one movement to another is `mix_stance`.
`puppet` is what lies between recorded movements and the figures of `motion`.

- `whale.glb` is made by `whale.py` in Blender (`blender -b -P whale.py`), and `tune.wav` by
  `tune.py`.
- `robot.glb` is RobotExpressive by Tomás Laulhé, with changes by Don McCurdy, from the
  examples of three.js. It is free for all use (CC0 1.0).
