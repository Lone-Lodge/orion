# oldwood

An old spruce forest, as dense as a real one. Every tree, plant, log and stone was measured from a
real one, and each leaf and needle is a shape of its own. Say how high the ground is and how open the
forest is at a place, and it answers what stands around the eye. It has no end.

```orion
edit w = oldwood()
loop:
    if not load_more(edit w): break
ground = wood_floor(w, copies(cut_model(mesh), items, matte))
draw_scene(edit r, v, [ground] + wood_round(edit w, v.eye.from, v.time, high_at, open_at))
```

| | |
|---|---|
| bring in | `oldwood` `load_more`, or `timber` on another core and then `oldwood_of` |
| draw | `wood_round` `wood_floor` `wood_crag` `wood_hewn` `grow_anew` `far_firs` `firs_from` `bushes_afar` |
| by hand | `plant_one` `far_one` `Lying` `lying` `on_slope` |
| light | `wood_light` `wood_fog` |
| a look of your own | `stand_tree` `stand_plant` `Blown` |

The world [`wildwood`](../wildwood/README.md) has it all round.

## How it works

- `snow`, from 0 to 1, is how much is left in patches on the ground, stones and logs. Here and there a tree has died and stands bare, and
  whole patches of the low bushes have turned red.
- `open_at(x, z)` is 0 where it is dense. From 0.5 there are no trees, from 0.75 the plants get low and
  few, and from 1 nothing grows. A path is 1 in its middle and goes down to 0 some metres off.
- What grows on a square of the ground is worked out once, from the numbers of the square. Only new
  squares cost anything when the eye goes on.
- Trees stand 115 metres round the eye and plants 46. The pieces come from `crown_in_pieces` of
  [`detail`](../../orbs/render/docs/detail.md): a leaf becomes two triangles some metres off, and then
  fewer and larger leaves. A picture of 960 x 540 draws 6.7 million triangles at `fault: 1.8`,
  counted on the card, and 2.3 million more for the sun's shadows close by.
- `load_more` brings in a part at a time, 42 in all, so that a page can tell that it goes on.

## Good to know

- **Plants give way** to who goes through, and lie down for a while after: hand `wood_round` what `tracks_given` of
  [`tracks`](../../orbs/foliage/docs/tracks.md) says.
- `lying` is logs, stumps, roots and rocks by hand, one list for each kind however many there are.
- `wood_floor` paints the ground with photographed needles and moss, trodden earth and old snow. `on` of a corner says how trodden
  it is there and how much of a roof is over it, each from 0 to 1.
- `wood_hewn` paints hewn stone that has stood outside for hundreds of years. `on.x` of its corners says how open it is there.
- `wood_crag` paints rock of your own making: beds, cracks, moss where it faces up, snow, and water that seeps down inside. What is `dry` has no snow.

- `Render.fault` is what decides how much the card gets to do: 1.2 is as fine as can be seen, 1.8 a
  good middle, also on a phone, where `render` draws coarser by itself. `oldwood(256)` has smaller pictures for
  it. With `few: true` there are half as many kinds, for a place where the forest is only what is far off.
- `wood.bin` and `sheets.bin` are 14 MB, about 8 when a page is sent packed, and are in every game that
  uses the kit.
- Do not draw before `load_more` has said no. `render` remembers the pictures before, and an empty sky
  is seen as light spots among the trees for half a second.

## Where it comes from

All of it is CC0: free for anything, and no one has to be named. We thank them anyway.

- [Poly Haven](https://polyhaven.com): fir_tree_01, pine_tree_01, fir_sapling, fir_sapling_medium, shrub_02, shrub_04,
  celandine_01, grass_medium_02, fern_02, periwinkle_plant, moss_01, dead_tree_trunk, dead_tree_trunk_02, tree_stump_01,
  tree_stump_02, pine_roots, rock_moss_set_01, rock_moss_set_02, dry_branches_medium_01, bark_debris_01 and forest_leaves_04.
- [ambientCG](https://ambientcg.com): Moss001.
