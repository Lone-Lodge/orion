# kings

A ruined hall open to the sky, with three seated kings of stone twenty metres high: one with a bowl in his lap, one hooded over his
staff, and one whose head lies on the floor. Round them are pointed arches, some broken, walls, a stair, paving, creepers and torn
banners, and a small fire burns at their feet.

```orion
h = Hall{at: vec3(0, 6.5, 0), out: vec3(0, 0, 1)}
high = hall_floor(h, p, land)
draw_scene(edit r, v, (loop c in hall_stones(h): collect wood_hewn(w, c)) + hall_creepers(h) + hall_banners(h))
```

- **`Hall` is where it stands**: the middle of its floor, and which way it is open. `hall_place` and `in_hall` go between it and the world.
- **`hall_floor` shapes the land for it**: level under the floor, cut into a slope behind, and a ramp under the stair. `hall_free` is 1
  where nothing is to grow.
- **`hall_stones` is all stone**, for `wood_hewn` of [`oldwood`](../oldwood) to paint with rain, lichen, moss and snow.
- **`hall_stubs` is what one can not go through**, and `hall_fire` where the fire burns. Its flames and light are the game's.

[`vale`](../vale) places it as `kings_hall`, and it stands in `games/tech_demo`. `tools/wilds/kings.py` makes `kings.bin`.
