# models

Models and movements from files, with their pictures, bones and shapes.

```orion
type State: render: Render, fox: Glb, foxes: GlbModel

define begin(_s: Screen) -> State:
    fox = model_in(embed "fox.glb")
    State{render: new_render(), fox: fox, foxes: on_card(fox)}

define frame(it: State, s: Screen) -> State:
    edit now = it
    runs = actor(vec3(0, 0, 0), stance(it.fox, "Run", s.time))
    draw_scene(edit now.render, view(s, eye_round(vec3(0, 1, 0), 0.6, 0.3, 6), day(10)), actors_of(now.foxes, [runs]))
    now
```

A game on [`engine`](../engine/docs/engine.md) puts its files in the folder `models` and calls nothing here.

| | |
|---|---|
| [`glb`](docs/glb.md) | reads `.glb`, holds the bones in a movement and draws it |
| [`convert`](docs/convert.md) | makes `.gltf` and `.obj` into `.glb` |
| [`bvh`](docs/bvh.md) | reads recorded movements, `.bvh`, as a model with bones |
