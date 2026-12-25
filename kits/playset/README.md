# playset

A painted toy world to build with: houses, town walls, castles, trees, wagons and folk. Made to be looked at from the
street and from so high up that a whole land is seen, in three lists to the card however much there is.

```orion
set = new_playset()                      # once: makes all forms
paint = far_look(land_things())          # once: `far_look` of `vista`, `land_things` of `mini`
town = [toy_at(Toy.cottage, vec3(0, 0, 0), 0.25, vec3(0.75, 0.3, 0.2)), toy_at(Toy.well, vec3(8, 0, 2))]
near = keep_data(toys_near(set, town)) # when the town changes
middle = keep_data(toys_middle(set, town))
far = keep_data(toys_far(set, town))

# each picture, for each town:
# a town closer than about 400 metres: the card takes the one or the other for each house
seen_far(vista, Copies{..copies(set.near.model, near, matte), until: 80}, some(paint))
seen_far(vista, Copies{..copies(set.middle.model, middle, matte), from: 80}, some(paint))
# farther away, 20 to 180 triangles each
seen_far(vista, copies(set.far.model, far, matte), some(paint))
```

`examples/playset` is all of it on a country.

- **Things** - `toys()` are all there are, `toy_room` how much ground each takes and how high it is. They are in metres, on y 0,
  with the door towards z. What is tinted takes the `paint` of its copy: roofs, cloth, banners. A `wall` goes 4 metres along x,
  and its foot goes 1.2 metres down, so that a slope does not show under it. A `fence` goes as far, and a `wicket` is a small gate to put in it: both take only wood's own colour. The `sails` of a `mill` are a thing of their own at
  `sails_at()`: turn them round z.
- **Goods** - `goods()` are what a place is dressed with: crates, sacks, bread, fish, firewood, benches, signs, washing, ferns and
  more. `toy_props` and `dressing("market homes")` are for the orb `dress`, and `toys_dressed` makes things of what it lays out.
  `toy_forms` and `toys_as` lay it all out in plain numbers, on another core if one likes. They have no far form: draw them up to about 100 metres.
- **castle** - a ring of walls with towers and a gate, a keep and three spires, as a list of things. `ground` answers how high
  the ground is.
- **Folk** - `folk_copies` from who, where, which way and how far they have gone: they need nothing that is kept. A crowd farther
  away than about 150 metres is `folk_far`. An `ox` goes 3.6 metres before a `wagon`.
- **Trees** - `tree_meshes`, `simple_trees` and `grove_meshes` are for `Style` in `vista`:

```orion
painted = Style{ground: land_ground(), water: land_water(), leaves: land_things(),
    trees: tree_meshes(), simple: simple_trees(), groves: grove_meshes()}
v = new_vista(9000, 1100, 4, 5000, some(painted))
```

Close by a house has 1,400 to 2,700 triangles, a wall 360, a tower 1,130, a keep 4,400 and a villager about 500. In `middle` a house
has 180 to 330, a wall 84, a tower 220 and a keep 840, and folk have what they have close by.
