# materials

A bench of ten materials that are a few lines of text each: brick, bark, planks, rusty iron, copper,
cobbles, roof tiles, denim, leather and concrete. No picture lies behind any of them.

```sh
orbit run materials.or    # in a window
orbit web materials.or    # then open index.html from a web server
```

- 1 to 0 chooses the material, and left and right how worn it is: the recipe is cooked again on the card while
  one drags.
- M, S, W and L lay moss, snow, water or yellow lacquer on it, and up and down how much.
- The page shows the recipe beside what it becomes.

Each is a function from a place to a `Grain`, put together out of the parts of the orb
[`material`](../../orbs/material).
