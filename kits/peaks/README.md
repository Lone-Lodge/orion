# peaks

Mountains round a valley, kilometres away: ridge behind ridge in blue haze, snow where it can lie, clouds between
them and castles on the crags.

```orion
far = peaks(Range{middle: vec3(0, 0, -250), sun: heaven_light(overhead(17)).sun})
draw_scene(edit r, v, scene + [peaks_seen(far, v.light.above)])
```

- **All of it is one model**, about 60,000 triangles, and it throws no shadow and takes none.
- It is drawn at the end of what a picture reaches, however far off it is, so nothing near is ever behind it.
- `sun` is where the light comes from when the mountains are made: their own shadows are laid then. The light itself follows the picture.
- `open` is the way one sees farthest, as down a valley: there the first ridges stand farther off.
- `peak_high` is how high it is at a place, for whoever wants to put something there.

It stands round the wood in `games/darkwood`.
