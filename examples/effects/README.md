# Effects among standing stones

Fireworks, a portal, a volcano, a whirlwind, candles and a horse of embers, each a few lines of text
in [show.effects](show.effects) that can be changed while they go on. It shows the orb
[`vfx`](../../orbs/vfx/README.md).

```sh
orbit run examples/effects/effects.or            # a window: 1 to 8 choose, H a hundred rockets
orbit web examples/effects/effects.or
python3 -m http.server -d examples/effects 8099  # http://localhost:8099
```

Drag to look around, press where the effect should be. On the page the text is open beside the picture:
touch a number in it and drag. A phone gets fewer motes, each a little larger, by `go_easy`.
