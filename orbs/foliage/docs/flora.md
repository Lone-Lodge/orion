# flora

Plants of your own: trees, bushes, palms, ferns and flowers, each grown from a recipe in text, with trunk,
limbs, twigs and every leaf. They stand by the thousand, move in the wind and follow the year.

```orion
t = planted(grown(oak(), 3))
edit g = grove(t, [copy(vec3(0, 0, 0), vec3(1, 1, 1), vec3(1, 1, 1))])

# For each picture:
draw_scene(edit r, v, standing_plants(edit g, v.eye.from, Wind{way: vec3(1, 0, 0), time: time}, season: Season{..summer(), turned: 0.6}))
```

| | |
|---|---|
| kinds | `plant_names` `plant_text` `plant_named`, and each by its own name: `oak` `apple` `hydrangea` `grass_plant` ... |
| styles | `style_names` `style_text` `style_named` `Style`: `real` `painted_style` `glade` `toy` `wild` `dream` |
| a recipe | `Plant` `Shoot` `Sits` `Outline` `buds_of` `Bud` |
| grow | `grown` `GrownPlant` `GrownPart` `PlantLimb` `Tinted` `put_together` `flecks_of` |
| draw | `planted` `Planted` `grove` `Grove` `standing_plants` `Wind` `Season` `summer` `forget_grove` `forget_planted` `repainted` `same_form` |
| on another core | `made_ready` `Prepared` `planted_from` |

## A plant of your own

The first thing is what comes out of the ground. What stands under a thing grows out of it, as deep as one likes.

```
thing stem:
    long = 0.6
    thick = 0.004
    many = 7            # seven stems
    apart = 0.12
    open = 0.3
    colour = (0.3, 0.5, 0.12)
    thing petal:
        leaf = oval
        many = 5
        from = 1        # at the tip
        until = 1
        sits = in_a_ring
        long = 0.05
        wide = 1.1
        colour = (0.8, 0.05, 0.03)
```

`embed "poppy.plant" as Plant` makes it part of the program, and `config_from(path) as result Plant` reads it while the
program runs. What each word means stands at `Shoot` in `lib.or`, and `plants/` has thirty-five to begin from.
The orb [`nursery`](../../editor/docs/nursery.md) shapes one with sliders.

## Good to know

- **The same plant and number give the same shape**, everywhere. `grown` needs no graphics card. Its third
  parameter is the age: `grown(oak(), 3, 0.3)` is a young oak.
- **`made_ready` is the slow part** and needs no card either, so give it to [`aside`](../../tasks/docs/aside.md) while a game goes on,
  and what comes back to `planted_from`.
- **Same shapes, again and again.** A plant has a few shapes of limb (`shapes`), turned and of different size.
  [`detail`](../../render/docs/detail.md) cuts each shape in pieces, and the card picks: every leaf near the eye, fewer and larger
  farther away.
- **It gives way for who goes there**: `standing_plants(.., nudges: nudges_in(t))`, with the `Tracks` of [`tracks`](tracks.md).
- **Far away it is a cloud of flecks**, as large as the leaves in it. `standing_plants(.., near: 80)` says where they begin.
- **How it is drawn is a style**, a text of its own for any plant: `grown(oak(), 3, style: glade())`. One line each for how much
  the leaves lie on round crowns, their size, the colours of light and shade, how soft the light is and more; see `Style`.
  Only its colours and light changed? `repainted` does that at once, without growing anew.
- **As things in a scene**, with all of this done for you: the orb [`garden`](garden.md).
- **The wind takes each branch by itself**: a twig goes with its bough, that with its limb and that with the stem, each in
  a time of its own, long and thick ones slowly. Gusts travel over the land. From 60 metres off only the stem bends.
- **`Season`**: `turned` goes from summer to autumn, `bare` to a tree without leaves. Leaves turn and fall one at a time, and
  those that `stays` do not fall. `fresh` is the light green of spring, `snow` lies on what faces up, and `up` lets flowers come up out of
  the ground. `bloom` is how much of a tree's flowers are left, and `later` in the plant's text what they become. The orb [`seasons`](../../weather/docs/seasons.md) counts out all of them.
- Forget the grove before the plant when it is no longer wanted.
