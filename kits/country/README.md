# country

A whole country to look at and walk in: the ground, rivers, towns, forests and caves of a
[`plan`](../plan), made near the eye while one goes and drawn with [`render`](../../orbs/render).

```orion
edit c = new_country(new_terrain(7, usual_nature(), plan_biomes()), 600)
change_lines(edit c, [draw_plan(1, "town", ring), draw_plan(2, "river", bends)])
edit art = new_country_art()

# In each picture:
news = make_near(edit c, eye.from, at, 70, 2)
show_country(edit art, c, news)
light = country_light(edit art, c, eye.from, hour, far, s.step)
v = view(s, eye, light, country_lamps(art, c, at, light.stars, false, 0))
draw_scene(edit render, v, country_copies(art, light.stars) + my_own)
```

- **What is near has all its stones**, and what is far away is plain. `make_near` makes a
  little in each picture, so nobody has to wait, and what stands there is changed all at once.
- **`change_lines` may be called at any time**, also while somebody drags a line. Set `held`
  while they do.
- **It is an ordinary list of `Copies`**: put the game's own things after it.
- Windows and lanterns shine at night, all of them, and lanterns throw shadows. Under the ground the eye gets used to the dark.

| | |
|---|---|
| what there is | `new_country` `change_lines` `make_near` |
| to see it | `new_country_art` `show_country` `country_light` `country_copies` `country_lamps` |
| to be in it | `top_at` `walk_there` |

`examples/realm` is a country to draw on, and `examples/told` one that is told in words.

Whoever walks goes through houses and walls: use `physics` or `path` for more than a look.
