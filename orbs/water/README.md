# water

Water that runs over the ground, finds its way, carries what floats and brings down what does
not hold. It meets the ground through a function, walls through [`fracture`](../fracture/README.md)
and everything loose through [`physics`](../physics/README.md), and is drawn with
[`render`](../render/README.md).

```orion
edit w = new_water(vec3(-32, 0, -32), 128, 128, 0.5, (p: Vec3) -> f32: high_at(land, p))
w.springs = [spring_at(vec3(10, 0, 4), 3)]
fill_to(edit w, vec3(-20, 0, 0), 6)

# In each step, before `crumble`:
wash(edit w, edit ruins, edit bodies, who, 1 / 60)
crumble(edit ruins, edit bodies, edit space, edit who, 1 / 60)
```

- **It stands in columns**, one for each square of the ground: how deep it is there, and how
  fast it runs over each side. That gives waves, floods, rapids and lakes that stand level. It
  does not give waves that curl over: a column has only one surface.
- **Not a drop is made or lost** on the way, except over the edge when `edge_open` is true.
- **It presses on what stands**, with its weight and its speed. A wall holds as long as it is
  thick enough, and breaks by itself when it is not (`press` in `fracture`).
- **It goes through holes**, under what still stands above them, and it gets in between loose
  stones, lifts them and tears them along.
- **What is lighter than water floats**, and heavy things go with it when it runs hard. What
  lies in it lifts the surface.
- **The same every time, everywhere**: only `+ - * /`, `sqrt` and `floor` in 32 bits.
- **Calm water costs nothing**: it sleeps until something wakes it, and only the wet part of
  the ground is gone through. Water that runs slowly costs half as much as fast water, what
  floats comes to rest, and stones that the water gets nowhere with are tried more and more
  seldom.

| | |
|---|---|
| ground and water | `new_water` `pour` `fill_to` `drain` |
| where it comes up | `spring_at` |
| a step of time | `wash` with walls and bodies, `flow` for the water alone |
| what a game asks | `surface_at` `deep_at` `speed_at` `water_left` `is_calm_water` `falls` |
| to see it | `new_water_view` `draw_water` |

`falls` says where water drops, for spray and noise. `draw_water` gives a look for `draw_scene`,
to be put last since one sees through it: the bottom is bent by the waves, and what stands by
the water is mirrored in it. `clear` is how many metres down one sees.

`holds_back` in a `Water` is how much the ground slows it, `heavy` how many kilos a cubic metre
weighs, `tires` how fast sloshing dies away and `dries` how fast thin puddles go.

128 by 128 squares, all wet, take about 1.2 ms a step on four cores. `examples/dam` is a lake
above a village, with a dam to break.
