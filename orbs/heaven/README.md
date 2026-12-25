# heaven

The sky for a world drawn with [`render`](../render/README.md): air that scatters the light of the
sun, clouds with volume that go with the wind, their shadows on the land, beams of sun between
them, sunrise, dusk, moon and stars. `examples/clouds` is a place to pull at it.

```orion
edit h = new_heaven()

# in every picture
o = overhead(hour, 0.5)
v = view(s, eye, heaven_light(o))
sky = show_heaven(edit h, edit r, v, o)
draw_scene(edit r, v, solid + [sky] + what_one_sees_through)
```

- **No colour is chosen.** Red evenings, blue noons and the dark blue after the sun has set are
  what is left of white light when it has gone through as much air as there is on its way. More
  `dust` makes the haze thicker and the evening redder.
- **`Overhead` is all there is to say**: the hour, `cover` for how much of the sky has clouds,
  `heavy` for how dark they are below, where they begin and how high they reach, the wind, thin
  ice clouds as `veil`, `dust`, and `flash` for lightning in them. Change it as often as you like.
- **Everything else meets it by itself.** `show_heaven` hands the shadows of clouds and a picture
  of the whole sky to `render`, so land, water, mist and beams get them, out to eight kilometres.
  A look of your own gets them through `sun_at`, `mirrored` and `whole_sky`.
- **The light has to come from `heaven_light`** for the same `Overhead`, or land and sky do not
  belong together.
- **Weather**: `sky_over` and `light_over` in [`scenery`](../scenery/README.md) make both from
  the sky of the orb `weather`, with rain and thunder.
- **A world whose middle moves** calls `move_heaven` where it calls `move_picture`.

| | |
|---|---|
| what there is overhead | `overhead` `heaven_light` |
| on the card | `new_heaven` `show_heaven` `move_heaven` |

## How it is made

1. The air's own light goes into a picture of the whole sky, only when the sun has moved.
2. How much of the sun comes through the clouds to the land, 16 kilometres across.
3. Clouds are followed along one way for each square of four by four pixels, or fewer in a small picture, and the light towards
   the sun from each place there. What lies between is there since the pictures before, moved to
   where it is seen now.
4. A sixteenth of a round picture of the sky with its clouds, for water and what shines.

When the card is late `render` draws fewer pixels, and the clouds follow with fewer steps: 64 at
the finest and 20 at the coarsest.

## Numbers

At 623 by 1350 pixels, as on a telephone, a sky took 23 of the 344 milliseconds of a picture of
`examples/clouds`, on a card made of software in the cloud. No real card has been measured.

## What it does not do

- Clouds one flies through or sees from above: the eye has to be below them.
- Clouds that stay where a mountain is, or that are drawn by hand.
- Rain that hangs down from a cloud far away.
