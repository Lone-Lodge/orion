# A path to walk with the ears

Dry leaves, grass, gravel, a jetty, water, sand, a cave, a house with three floors, and snow, seen from the side.
Every step sounds as what is underfoot, and so does what is dragged, dropped and rolled: a crate, a stone, a pan, a
bottle and a plank. The wood, the sea, the cave, the house and the snow are zones of
[`sound`](../../orbs/sound/README.md) with a background, a room and a mix of their own, and
[`clatter`](../../orbs/clatter/README.md) hears the things out of the physics.

```sh
orbit run examples/outing/outing.or                 # walks the path without speakers; `-- keep` writes outing.wav
orbit web examples/outing/outing.or
python3 -m http.server -d examples/outing 8099      # http://localhost:8099
```

Press where you want to walk or use the arrows, and drag the things. The music and the rain make way
when somebody speaks. The boat's motor is a text of [`tune`](../../orbs/tune/README.md) that is heard
as you change it.

`dance.ogg` is `examples/tunes/dance.tune`, written down.
