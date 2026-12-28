# skydial

Fog that lies in a layer, light that is painted by the hour, and the dials that turn them, white on the picture itself and
with no panel behind. For games where one looks at what one has made.

```orion
d = new_skydial(16.2)

# In each step: what nobody holds goes by itself, the fog with the weather and the morning, the hour with the sun.
dial_on(edit d, sky, dt)

# In each picture, beside `scenery` and `heaven`:
over = dialled_sky(sky_over(d.now.hour, sky, seen), d)
light = painted_light(light_over(over, sky, seen), d.now.hour)
r.fog = layer_fog(d, sky, ground)
r.mood = some(painted_mood(d.now.hour))

# In the view, where `Wish` has `dials(SkyWish)`:
pinned(Edge.centre, heard_as(sky_dials(d, wide), (w: SkyWish) -> Wish: dials(w)))

# And what is done with it:
choose did.what:
    dials(w) then: sky_did(edit d, w, did.place)
```

- **The fog has three dials**: how thick it is, how high it reaches and how soft its edge is, 0 to 1. What is far off goes into
  it and what is near stays clear. Its colour is that of the light: pink in the evening, blue at night.
- **The light has two**: the hour, with noon at the top, and the way the sun comes from. The clouds, the shadows and the
  moon turn with it.
- **Nothing jumps.** `d.set` is where the dials stand, and follows the finger. `d.now` is what one sees, and glides there in
  about a second, over midnight too: draw from `d.now`. `set_at` is for a place that opens with its own light.
- **A lock** says who decides. What somebody turns is locked, and stays. Press the lock, and it goes by itself again.
- **`much`** in `painted_light` and `painted_mood` goes from 0, as the light really is, to 1.

| | |
|---|---|
| the state | `SkyDial` `Dialled` `new_skydial` `set_at` `dial_on` |
| to see | `dialled_sky` `painted_light` `painted_mood` `layer_fog` |
| the dials | `SkyWish` `sky_dials` `sky_did` |

## What it does not do

- The fog follows no hills: `ground` is one height, that of what one looks at.
- The dials are turned with a mouse or a finger, not with keys or a pad.
