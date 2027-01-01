# live_link

The link between a running game, its files, and whoever asks it: you or an AI.

```orion
wind = dial("wind", 3, 0, 10)                        # 3 until it is turned, 0 to 10
if dial_switch("shadows", true): draw_shadows(s)
sky = dial_choice("sky", ["day", "evening", "night"])
if dial_press("again"): g = new_game()
```

| | |
|---|---|
| [`live_link`](docs/live_link.md) | a scene that is changed in its file, in the game or from outside |
| [`dial`](docs/dial.md) | a value that is turned while the program runs |
| [`mcp`](docs/mcp.md) | Claude and other tools in the game |
| [`merge`](docs/merge.md) | two changes of one scene joined, thing by thing |
