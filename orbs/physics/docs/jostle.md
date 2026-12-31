# jostle

Barrels, boxes and baskets that stand about in a large place and are pushed by whoever goes there. Only what is near somebody
is reckoned with, so a town may have hundreds.

```orion
edit j = new_jostle([LooseKind{size: vec3(0.6, 0.85, 0.6), round: true, mass: 25}], stands)
# For each picture, with who goes there and what stands firm round a place:
jostles(edit j, [Passer{key: 0, at: hero.at, room: 0.34, high: 1.8}], (x: f32, z: f32) -> f32: high_at(x, z), (at: Vec3) -> list of Body: walls_by(at), s.step)
barrels = Copies{..copies(barrel_model, data(jostled(j, 0)), oak), stays: false}
```

A model stands with its foot in the middle at 0, as large as its `size`. `knocks` says what met what and how hard, to be heard.

| | |
|---|---|
| what there is | `LooseKind` `LooseThing` `Jostle` `new_jostle` |
| each picture | `Passer` `jostles` `jostled` |
| to be heard | `Knock`, in `knocks` of `Jostle` |
