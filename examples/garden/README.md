# A garden that remembers

Flowers to plant, kept with `save`. There are two versions of the game: `garden_before.or`, and
`garden.or`, which has bees and evenings, other names for some fields and for one flower, and opens
what the first has saved.

```sh
orbit web examples/garden/garden_before.or
orbit web examples/garden/garden.or
python3 -m http.server -d examples/garden 8099      # http://localhost:8099
```

Plant, save, close the page and open it again. Then press "Nya versionen".
