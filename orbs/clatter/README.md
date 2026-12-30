# clatter

What happens in [`physics`](../physics/README.md) is heard by itself, through
[`sound`](../sound/README.md): what falls knocks, what is pushed scrapes, and what is round rolls. A
crate sounds as wood on a stone floor and as wood on gravel when it comes out in the yard.

```orion
define stuff_of(id: Id) -> maybe HeardStuff:
    some(HeardStuff{what: material_of(name_of(id)), size: size_of(id)})

before = bodies.items
simulate(edit bodies, edit space, who, tick)
notice(edit c, before, bodies, space, stuff_of)     # after each step
hear_clatter(edit c, edit ears)                     # once a turn, before `speak`
```

- **The name of a surface is enough.** `material_of("gravel")` in `sound` knows some twenty, so the
  same name that picks a material in the picture tells how it sounds.
- **Both are heard**, the one that moves and what it moves on. `none` is somebody who is not heard.
- **The hardest five blows a turn** are heard, and the twelve first that slide or roll. A thing that trembles does
  not knock again for four turns.

Not here: what breaks (`rubble` in `sound`), and what bends as a sheet of iron does.
