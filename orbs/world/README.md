# world

Many things at once: what each is made of, the scene they stand in, and who is near.

```orion
type Game: who: World, at: Column<Vec3>, speed: Column<Vec3>, fuse: Column<f32>

edit g = Game{who: new_world(), at: new_column(), speed: new_column(), fuse: new_column()}

id = create(edit g.who)
put(edit g.at, g.who, id, vec3(0, 10, 0))
put(edit g.speed, g.who, id, vec3(1, 0, 0))

update_with(edit g.at, g.speed, g.who, (at: Vec3, speed: Vec3) -> Vec3: add(at, scale(speed, dt)))
```

| | |
|---|---|
| [`world`](docs/world.md) | ids, columns and systems, on all cores |
| [`scene`](docs/scene.md) | a tree of things as text, put in a world |
| [`data_files`](docs/data_files.md) | the swords and foes of a game, in `.data` files |
| [`nearby`](docs/nearby.md) | who is near a place, among thousands |
