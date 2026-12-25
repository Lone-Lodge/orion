# A house to walk through with the ears

A stone hall, a parlour with carpets and a tiled kitchen, seen from above. Music plays in the
parlour, a tap drips in the kitchen, a cricket sings, and a motorcycle goes by on the road.
[`sound`](../../orbs/sound/README.md) finds out from the walls what is dulled, which door a
sound comes through and how each room rings.

```sh
orbit run examples/listen/listen.or        # walks through the house without speakers, and says what is heard
orbit web examples/listen/listen.or
python3 -m http.server -d examples/listen 8099      # http://localhost:8099
```

Press where you want to walk, drag what sounds, press a door, clap, and build the wall of
something else. Headphones tell the directions best.

`dance.ogg` is `examples/tunes/dance.tune`, written down.
