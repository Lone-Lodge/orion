# instruments

Eight recorded instruments that play your notes. Each is a recording of a real one, note by note, and the engine takes the
note nearest the one you ask for and turns it the last way there. A bowed or a blown one holds a note for as long as you say.

| | from | to | keys | in the program |
|---|---|---|---|---|
| `violin()` one fiddle, soft and hard | g3 | e7 | 14 | 354 kB |
| `strings()` violins and violas together | c3 | b5 | 20 | 536 kB |
| `cello()` cellos together | c2 | e4 | 9 | 226 kB |
| `flute()` | c4 | c7 | 10 | 210 kB |
| `horn()` French horn, soft and hard | g2 | d5 | 7 | 110 kB |
| `harp()` | d2 | e6 | 9 | 222 kB |
| `piano()` an old upright | a1 | a6 | 16 | 367 kB |
| `timpani()` four kettle drums | a1 | f2 | 4 | 67 kB |

A program holds only the ones it asks for.

```
take violin = "violin"
take harp = "harp"

part song:
    notes = "5 - 4 3 1 - - . | 3 - 4 5 7 - 5 -"
    keys(violin, 0.35) * 0.4
part under:
    step = 0.5
    notes = "1 5 8 5 3' 8 5 3"
    aside(keys(harp, 2.5), -0.4) * 0.5
```

```orion
read_tune(embed "song.tune", [Take{name: "violin", sound: violin()}, Take{name: "harp", sound: harp()}])
```

The number after the instrument is how many seconds a note takes to die when it is let go: 0.2 to 0.5 for a bow, 2 to 5 for a
harp or a piano with its pedal down. Six notes of a part ring at once. `!` and `~` after a note play it hard and soft, and on
the violin and the horn those are other recordings, not only louder and softer ones.

Without a tune it is `keyed(violin(), notes, count, 0.35)` in `sound`. Unpacking an instrument takes some tens of
milliseconds, so ask for it once and keep it.

## Where they come from

VSCO 2 Community Edition by Versilian Studios (Sam Gossner, Simon Dalzell, Elan Hickler and others), CC0 1.0: free for
anything, nobody has to be named. https://github.com/sgossner/VSCO-2-CE

`tools/instruments.py` makes the files again: it measures the pitch of every recording, so that none is out of tune, makes
them equally loud, and finds where a held note can go round without being heard.

## Your own

Any `.ogg` with a comment `KEYS` is an instrument: `pitch:hard:from:upto:again` for each note with `,` between, where pitch is
swings a second, hard is 1 for an ordinary note, and the rest count samples. `again` is where a held note goes on from when it
comes to `upto`, and 0 for one that dies away.

```sh
ffmpeg -i notes.wav -c:a libvorbis -metadata KEYS=440:1:0:96000:48000,880:1:96400:190000:140000 horn.ogg
```
