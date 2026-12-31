# data

Data in and out as text, checked against the types of the program.

```orion
type Light: color: Vec3, reach: f32

light = embed "lamp.config" as Light                 # by the build
choose json_read(answer):                            # from outside
    ok(tree) then hear(tree)
    error(why) then log_warn(why)
```

| | |
|---|---|
| [`config`](docs/config.md) | settings and scenes as Orion text, read and written |
| [`json`](docs/json.md) | JSON in and out |
| [`encoding`](docs/encoding.md) | hex, base64 and SHA-256 |
| [`mirror`](docs/mirror.md) | what a value has inside: names, types and values |
