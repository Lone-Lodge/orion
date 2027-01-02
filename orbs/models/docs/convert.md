# convert

Models as others hand them out, made into the `.glb` that [`glb`](glb.md) reads.

```orion
choose to_glb("chair.gltf", bytes, (file: text) -> text: (read_file("models/{file}") or "")):
    ok(glb) then _ = write_file("models/chair.glb", glb)
    error(why) then print_line(why)
```

| | |
|---|---|
| `.gltf` | with its `.bin` and pictures beside it, or inside it as base64 |
| `.obj` | with its `.mtl`: colours, a picture, how rough, how clear, what glows, and colours on the corners |
| `.glb` | with pictures that lie outside: they are put in |

`to_glb(name, bytes, beside)` and `files_beside(name, bytes, beside)`, which says what it will ask for.

`orbit` does it for what is put in the folder `models` of a project, and asks Blender for the rest (`.fbx`, `.blend`, `.stl`, `.ply`). An `.obj`
does not say which way is up or how large a one is: here y is up and one is a metre.
