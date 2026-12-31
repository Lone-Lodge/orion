# physics

Bodies that fall, meet and break, the same way every time.

```orion
type Game: who: World, bodies: Column<Body>, space: Space

edit g = Game{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0))}
id = create(edit g.who)
put(edit g.bodies, g.who, id, body(ball(0.5), vec3(0, 10, 0)))

# In each step:
simulate(edit g.bodies, edit g.space, g.who, 1 / 60)
```

| | |
|---|---|
| [`physics`](docs/physics.md) | bodies that fall, meet, stack and rest |
| [`fracture`](docs/fracture.md) | walls and houses that break as they are built |
| [`pile`](docs/pile.md) | what carries what, and what hangs in the air |
| [`firm`](docs/firm.md) | the things of a scene can be stood on and walked into |
| [`threaded`](docs/threaded.md) | the same on a thread of its own, for many bodies |
| [`drawn`](docs/drawn.md) | a mesh as drawn, a whole town, can be walked into |
| [`jostle`](docs/jostle.md) | barrels and boxes pushed by who goes there |
