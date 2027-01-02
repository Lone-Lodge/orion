# config

Settings and scenes as Orion text. A file is checked against a type of the program's
own, holds nothing that runs, and becomes binary when the program is built.

```orion
type Light: color: Vec3, reach: f32
type Lamp: at: Vec3, model: text, light: maybe Light

lamp = embed "lamp.config" as Lamp                    # by the build
choose config_from("lamp.config") as result Lamp:     # while the program runs
    ok(lamp) then ...
    error(why) then print_line(why)
```

```
# lamp.config
at = (2, 1.5, 0)
model = "lamp.glb"
light:
    color = (1, 0.8, 0.5)
    reach = 6
```

`reech = 6` does not build: ``lamp.config:6:12 - a `Light` has no `reech` (there is
`color`, `reach`)``. The two ways of reading use the same reader and say the same.

## How it is written

| | |
|---|---|
| `reach = 6` | a field; `light.reach = 6` is a field in a field |
| `light:` and lines moved in | a type with fields of its own, as a block |
| `(1, 0.8, 0.5)`, `(x: 1, y: 2)` | the same on one line: all the fields in order, or by name |
| `"text"` `6` `-1.5` `true` `[1, 2]` `{"oak": 3}` | as in a program |
| `oak`, `door(3)` | a choice, `type Tile: oak, door(number)` |
| `none` | nothing; a `maybe` that is not said is `none`, a field with a value of its own in the type (`hp: number = 100`) has that, any other field has to be said |

A text with `{x}` in it, a sum or a call is refused, so a file from anybody is safe to
read. How much it can make is limited too: a small text cannot fill the memory.

## Things and templates

A type with a field `things` takes things, each with a name and under each other as they
stand. `orbs/world` has the type and puts them in a world.

```
use "lamps.scene"                 # templates from another file

template street_lamp like lamp:   # all of `lamp`, but for what is said here
    light.reach = 14

thing house:                      # made from nothing
    at = (0, 0, 0)
    lamp by_door:                 # made from the template `lamp`
        at = (1.5, 0, 0.2)
        change glow:              # something that is in the template
            at.y = 2.1
        remove smoke
    lamp by_window
```

A thing can be like another thing as well, and then it follows when that one is changed:

```
sword plain:
    harm = 10
    model = "plain"

sword fire like plain:            # a plain sword that burns
    burns = 4
```

In a game such files are made with one line of code: see [`data_files`](../../world/docs/data_files.md).

## JSON

A text that begins as JSON does is read as JSON, against the same types: `(read_file("save.json") or "") as result Save`.
A record is an object, and may say more than the type asks for; `null` is `none`; `"red"` is the choice `red`,
`{"ball": 3}` is `ball(3)` and `{"box": [1, 2]}` is `box(1, 2)`. What is wrong is told with line and column.
`write_json(value)` writes any value so. Where the type is not known beforehand, `json` reads into a table.

## Binary

`embed "file" as T` puts the value in the program packed, and unpacking it is all that is
left to do. `pack(value)` gives the same bytes, and `bytes as result T` reads them: the same words read
text and binary. Bytes that were packed for another type, or were cut or changed, are
refused with an error. A scene of 32,000 things is read from text in about half a second
and unpacked in about 12 ms.

## Changing a file

`change_config(source, "house.by_door", "light.reach", "9")` writes one value and leaves
every other line as it was, comments too. What comes from a template is written as a
`change`. `add_to_config` and `remove_from_config` do the same for a thing,
`piece_of_config` gives one as it is written, with all in it, `add_before_in_config` puts that right
before another thing, `rename_in_config` gives a thing another name, and
`unsay_in_config(source, "fire", "harm")` takes one value away, so that it is as in what it is like,
`entries_of_config(source)` gives the things as they are written, not read against a type,
`write_value(value)` gives a value as it stands after `=`,
and `write_config(value)` a whole file.

## One file over another

`laid_over(source, "winter", top) as result T` reads `source` with what `top` says on it: a
choice of the player's, a mod, a harder level. `top` holds only what differs.

```
ability fire:                     # there is one, so the rest of it stays
    wait = 0.1
remove rain
ability snow:                     # there is none, so this is new
    do = [give("frozen")]
```

A table keeps the keys that are not said anew. Every other value is said whole. A fault is told with
the name and line of the file it stands in. `config_lines(top)` lists what a file says, to see
where two of them do not agree.

## Watch out for

- A `number` that is never given a fraction in the program is a whole number, and the
  file cannot give it one either. Write `f32` for what may have one.
- `config_from` reads the files a file uses as well. A text on its own cannot `use`.
- `texts_as_one({"a.rules": .., "b.rules": ..})` makes one text of several, where all may hold things, and what is wrong is told with the file it is in.
