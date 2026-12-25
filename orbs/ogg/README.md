# ogg

The sound in the bytes of an `.ogg` file (Vorbis), which takes a tenth of what a `.wav` does.
It is unpacked a little at a time, so a song never has to lie unpacked in memory.

```orion
choose read_ogg(file_read("song.ogg")):
    error(why) then ...
    ok(song) then:
        edit u = unpacking(song)
        loop:
            many = unpack(edit u, song)      # some hundred samples, first in u.left and u.right
            if many is 0: break
```

To hear one in a game, give it to [`sound`](../sound/README.md): `recording_in` takes `.ogg`
as it takes `.wav`.

- **The same samples on every machine**, for it is made of `+` and `*` alone. They differ from
  those of the reference decoder by less than a millionth.
- **A song costs about 0.6 % of a processor core** while it is heard (measured in the cloud:
  120 seconds in 0.7), and 8 ms to read.
- **A file that is broken** is refused with the reason, or sounds wrong. It stops nothing.

One ear or two. Files packed as Opus, which are often called `.opus` and at times `.ogg`, are
refused with that reason: `ffmpeg -i in.opus -q:a 5 out.ogg` makes them over. The oldest kind of
Vorbis files, from before 2001 ("floor 0"), are not read either. It does not write.

Proven by the tests in `lib.or`, one of which reads files that are broken at chance.
