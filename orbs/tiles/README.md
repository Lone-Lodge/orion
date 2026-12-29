# tiles

Worlds of tiles: the map as text, the ground of it for [`physics`](../physics) that can be dug in and
built on, and somebody who runs and jumps there as one expects. It needs no graphics card.

```orion
map = tiles_from([
    "............",
    "......##....",
    "############"], ".#")

edit rock = new_bedrock(vec2(0, 0), 1, [false, true])      # kind 1 is solid
_ = lay_bedrock(edit rock, map, edit bodies, edit who)

edit fox = new_runner()
put_runner(edit fox, edit bodies, edit who, vec2(2, 1))

# for each step
run_and_jump(edit fox, edit bodies, space, who, go, jump, 1 / 60)
simulate(edit bodies, edit space, who, 1 / 60)
```

- **A map is a number for each tile**, from the lower left corner and row by row, and 0 is nothing. It
  is the list that `tile_map` in [`flat`](../flat) draws. `tiles_as_text` gives the text back: to save, and
  for an AI to read.
- **Dig and build with `set_tile`**, and call `lay_bedrock` again: only the rows about it are made anew.
- **Nobody stumbles on a seam.** Tiles beside one another are one piece from end to end, so a
  crate that slides over the ground slides on.

## Who runs

A `Runner` is a body like the others: it pushes crates, rides on lifts, swings a bridge and can be thrown.
The numbers in it are in metres and seconds and may be changed at any time.

- **`leaps` is how high it jumps**, to a few centimetres. Let go of the button, and it is lower.
- **It forgives.** One can jump a tenth of a second after the edge, or press a tenth too early
  before landing, `forgives`.
- **It comes down faster than it went up**, or it would feel as if it floats.
- **Thin floors**: bodies whose `group` has a bit in `thin` are gone up through and stood on, and let go of with
  `drop`.
- `stands`, `faces`, `leapt`, `landed` and `landed_at` are to draw and sound by.

For a game seen from above set the speed of a body yourself: there is nothing to stand on.

## In a game of components

`use tiles` in a game without `main` brings the ground and who runs: `rows` in the scene is the ground (`.` air, `#` and `%` two kinds), `runs = true`
with `player = 1` goes with the keys, and `crate = true` is a crate to push. The eye goes along. How it looks is for a kit that draws
it, such as [`arches`](../../kits/arches) or [`lampwood`](../../kits/lampwood). It is in [`systems.or`](systems.or).

| | |
|---|---|
| maps | `new_tiles` `tiles_from` `tiles_as_text` `tile_there` `set_tile` `tile_under` `tile_middle` |
| ground | `new_bedrock` `lay_bedrock` |
| who runs | `new_runner` `put_runner` `run_and_jump` `feet_of` |
