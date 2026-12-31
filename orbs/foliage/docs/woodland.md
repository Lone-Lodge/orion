# woodland

The trees of a [`terrain`](../../terrain/docs/terrain.md) as plants of [`flora`](flora.md): real leaves, that go with
the wind and the year. [`vista`](../../terrain/docs/vista.md) draws the rest of the country.

```orion
kinds = tree_kinds()
edit woods = new_woodland(kinds)
edit v = new_vista(1400, 400, style: some(leave_to(plain_style(), kinds)))
# For each picture:
follow_woods(edit woods, land, dt)
draw_scene(edit r, view, scenery(v) + woods_in(edit woods, eye.from, wind))
```

- **The land says where.** An oak, a crown, a bush or a fir of the land becomes one of the plants in
  `kinds`, chosen by the place, so the same land always has the same trees.
- **No two trees beside each other are alike.** Each has a tone of its own, from the yellow of the
  sun to blue-green.
- **Nothing pops up.** `woods_changed` says where the land became another. New trees shoot up and
  swing back a little, and those that are gone sink away. What the land has from the beginning
  stands there at once.
- **One walks round a trunk and through a bush.** `trunks_near` answers with bodies for `physics` near a place, as `things_under` in
  [`adventure`](../../character/docs/adventure.md) wants them, and `woods_in(.., nudges: nudges_in(t))` lets the leaves go aside.
- **The hand does not wait.** Where trees stand is found out on another core, a few squares of 64
  metres at a time, those nearest the middle first.

| | |
|---|---|
| what stands for what | `TreeKind` `leafy_kinds` `tree_kinds` `leave_to` |
| each picture | `Woodland` `new_woodland` `follow_woods` `woods_in` |
| when the land is shaped | `woods_changed` |
| what stands where | `trees_on` `trees_in` `is_wooded` `trunks_near` `is_in_leaves` |
| for things of your own | `springs_up` |

## What it does not do

- Firs, palms and cactuses are left to `vista`.
- It holds the trees within `reach` metres of the middle of the world, at most 2,000, and does not
  follow somebody who walks farther than that.
