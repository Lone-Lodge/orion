# turf

Grass by the million blades. What lies in memory is only the ground: how high it is in each
spot, how high the grass is there and which colour it has. The graphics card makes the blades
themselves, where it draws them, and moves them in the wind.

```orion
sods = loop n in 0 until 257 * 257: collect Sod{ground: .., high: 0.4, paint: vec3(0.3, 0.5, 0.15)}
edit field = turf(sods, 257, 4, vec2(-512, -512))          # 257 in a row, 4 metres apart, from this corner
draw_scene(edit r, v, append(growing_turf(edit field, v.eye.from), ground))
```

| | |
|---|---|
| make | `Sod` `turf` `regrown` `forget_turf` `blades_in` |
| while a hand pulls | `regrow` `regrow_on` `is_regrown` |
| in a land without an end | `grass_follows` |
| draw | `growing_turf` |
| a look of your own | `growing_as` `stand_blade` `paint_blade` |

## How it works

- There is an item for each patch of 4 by 4 metres where something grows. `growing_turf` finds those
  near the eye, anew when it has gone 4 metres, and the card leaves out what is not seen. A patch has 4,096 blades, 256 on a square metre.
- Three and a half metres off the card begins to leave blades out, one at a time: twice as far away there
  are less than half as many, and each is twice as wide. So the ground is as covered as
  before, and nobody sees a blade go. A patch has five lists, with a fourth of the blades in
  each after the first, and goes over to the next when no more than that are left.
- Where a blade stands comes from its number, so that the first 16 of a patch lie as evenly
  on it as all 4,096 do.
- A blade is a part of a circle, as long as it is however it bends. Those beside each other lean nearly the same way, in tufts,
  and a few are dry.

## When something changes

`regrown` mends the grass between two places and leaves all the rest as it is, so it can follow a hand that draws a road,
puts up a house or lifts the ground:

```orion
grass = (at: Vec3) -> Sod: Sod{ground: high_at(land, at), high: if ground_at(land, at).bare > 0.5 then 0 else 0.3, paint: green}
regrown(edit field, vec3(-10, 0, 4), vec3(12, 0, 20), grass)
```

That is done before the next line, and a road through half the land has thousands of spots to ask the ground about. While
a hand pulls, say `regrow` for each change instead, and `regrow_on` in every picture: another core makes the grass and it is
laid on the card when it comes, a few pictures later. Changes that lie on top of each other become one.

```orion
regrow(edit field, low, top)                                # for each change
regrow_on(edit field, land, grass_on)                       # in every picture: grass_on(land, at) -> Sod
```

`grass_follows(edit field, at)` in every picture, before `regrow_on`, takes the grass along with who walks. It wants a field
that is a whole number of patches of four metres wide.

## Good to know

- `growing_turf(edit field, eye, trodden: some(seen.tracks))` lies down where somebody has gone: `seen` is the `Scenery` that
  `follow_tracks` was told of, or give it `tracks_given(edit t)` of [`tracks`](tracks.md) yourself.
- `growing_turf(edit field, eye, much: 0.6)` is fewer and wider blades, for a phone. `wind: 0` is still.
- The last of the grass is gone at `far` metres, 300 to begin with: give the ground the
  colour of the grass.
- The ground should have its corners where the sods are, or blades stand over it or in it.
- It throws no shadow, and the light that goes from thing to thing does not see it.
