# assets

What a game loads while it goes on.

```orion
edit files = new_assets()
want(edit files, "cave.pack")

# In each picture:
loop path in arrivals(edit files): put_out(asset_or(files, path, ""))
```

| | |
|---|---|
| [`assets`](docs/assets.md) | files read in the background, and again when they change |
| [`stream`](docs/stream.md) | pictures and models that get sharp as one comes near |
