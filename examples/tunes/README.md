# Music by a fire

Three tunes, each a text (`camp.tune`, `dance.tune`, `machine.tune`), read by
[`tune`](../../orbs/tune/README.md) and played by [`sound`](../../orbs/sound/README.md).
Nothing is recorded.

```sh
orbit run examples/tunes/tunes.or                                   # eight seconds without speakers, and their sum
orbit run examples/tunes/tunes.or main examples/tunes/camp.tune     # plays it, and follows the file when it is saved
```

In a page, where the wolf, the cloud and the moon steer the music, and the notes, the parts
and the text can be changed while it plays:

```sh
orbit web examples/tunes/tunes.or
python3 -m http.server -d examples/tunes 8099      # http://localhost:8099
```

The sum is the same in the page.
