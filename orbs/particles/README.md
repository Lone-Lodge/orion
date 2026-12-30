# particles

Fire, smoke, sparks, rain, snow, leaves, fireflies and what else flies about in the plane. In a game of components they are put out from the editor's rings (Space, **Effects**), and the
ring round one has how much there is of it, how large, how high, its colour and its glow. In the scene it is

```
thing camp_fire:
    effect = (name: "fire", high: 1.4)
    size = (1, 1)
    at = (12, 3)
thing weather:
    effect = (name: "rain", much: 2, behind: true)
    size = (30, 9)
    at = (15, 6)
```

The numbers are how many times as much as it is by itself: `much`, `size`, `high`, `life` and `glow`. `tint` is a colour laid on it. Rain, snow, leaves, dust and fireflies fill the `size` of
their thing, and the others rise from a line at its middle.

Once, where something happens: `send(edit world, PlayEffect{name: "puff", at: feet})`. `burst` and `puff` are over by themselves.

One's own are data:

```orion
define effects() -> table of ParticleEffect:
    {"steam": ParticleEffect{parts: [Particles{a_second: 12, lasts: 2, go: vec2(0, 1.5), from: 0.2, to: 0.9,
        colours: [vec4(1, 1, 1, 0), vec4(1, 1, 1, 0.4), vec4(1, 1, 1, 0)]}]}}
```

`look` is any picture on the sheet, so a drawing of the game's own can fly too.

- **What glows lights what is round it**, by the light of [`flat`](../flat/README.md).
- **Nothing is kept between pictures.** Where each one is comes from the clock alone: it stands still when the game does, goes backwards on the time line, and is the same on every computer.
- In a loop of your own: `add_particle_pictures(edit sheet)` before `keep_sheet`, and `particles_at(effect, EffectSeen{at: at, size: size}, clock)` for each picture.

## Watch out for

- One part has at most 600 at once. For the hundred thousand of a game in space there is [`vfx`](../vfx/README.md), on the graphics card.
- They do not meet the ground: rain falls through it, unless the room of its thing ends there.
