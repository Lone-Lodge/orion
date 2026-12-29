# mirror

A program that knows its own types: the names, types and values of what a value has inside,
and one of them changed by its path. For tools that show any value there is, without a line
written for each type.

```orion
type Monster: name: text, hp: number, at: Vec3, home: maybe Vec3

loop f in fields_of(monster):
    print_line("{f.name}: {f.type_name} = {f.value}")       # hp: number = 12

choose change_at(edit game, "monsters[3].hp", "40"):
    ok(_done) then say("changed")
    error(why) then say(why)       # `monsters[3].hp` is a whole number (…), and this is the text "x"
```

- **Nothing to mark or list.** The compiler writes the way into each type that somebody asks
  about, private fields too. A program that does not use `mirror` has nothing of it.
- **A path is what one would write**: `monsters[3].at.x`, `costs["oak"]`, and `mood[0]` for the
  first value a choice holds. Every `FieldInfo` has its whole `path`, ready to be handed back.
- **A value is written as in a file** of [`config`](../config/README.md): `12`, `"Ada"`, `oak`,
  `door(2)`, `(1, 0, 2)`, `none`. What `written_at` gives, `change_at` takes.
- **What does not fit is refused**, with the reason, and then nothing has changed. A path that
  leads nowhere is told with what there is instead.
- **A `maybe` is told as what it holds**, so a tool knows what may be written where there is `none`.

| | |
|---|---|
| look | `fields_of` `fields_at` `field_at` `written_at` |
| change | `change_at` |
| what is told | `FieldInfo` `FieldKind` |
| from a stranger | `outside_bounds` `Bounds`: the first number, list or text inside that is larger than the program will have |

All that a choice may be is in the language itself: `loop c in all_choices(Colour):`.

## Good to know

- A path is followed straight to its place and nothing else is read: 100,000 `field_at` into a list
  of 100,000 take 0.14 s (cloud Linux). `change_at` makes the lists on the way anew, 1 ms for one
  of 100,000.
- A long list can be asked for in pieces: `fields_at(game, "monsters", from: 200, most: 50)`.
- A function, and a bare `table`, is `kind_closed`: it is seen to be there, and cannot be changed.
- A saved game does not need this: see [`save`](../save/README.md).
- A choice where nothing holds a value is only a number when it is handed over alone. In a record or a
  list it is told by its name.
