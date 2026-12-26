# flesh

Bodies with muscles under the skin. They shorten and swell as the body moves, tighten when they work, tremble when a
foot lands, and the skin goes with them.

```orion
use flesh

body = read_flesh(embed "horse.flesh")
it = flesh_on_card(body)
edit tone = new_tone(body)

# A step: how the bones are held, and how hard each muscle is asked to work, 0 to 1
held = bones_held(body, turns, at, turned)
flex(edit tone, body, held, wants, 1 / 60)

# A picture
draw_scene(edit r, v, scene + drawn_flesh(it, [living(held, tone, paint)]))
```

[`stallion`](../../kits/stallion/README.md) is a horse made with it and [`brawn`](../../kits/brawn/README.md) a person. `examples/sinews` and `examples/brawn` show them.

- **What a muscle does was worked out beforehand.** `tools/horse` puts the whole body together anew from its parts
  in 130 ways of standing, and learns at each corner of the skin which six things matter there: how short a muscle
  is, or how tight. A game only adds those six together. Skin that slides over a shoulder blade costs no more
  than skin that does not.
- **`flex`** finds how long each muscle is from the bones, so nobody has to say how it swells. Say only how hard
  it works: a leg that carries is tight, and one that swings is not. Each belly also hangs on a spring.
- **`strike(edit tone, at, push, reach)`** sends a blow through the flesh: a hoof that lands, or a hand that pats.
- **It does not flicker as it moves**: `render` is told where each corner was in the picture before.
- **`flesh_with(body, look)`** gives it a coat of your own. The comment over it says what the look is told.
- **`drawn_muscles(it, one, peep)`** shows what is under the skin, in a round window. Put it last in the scene.
- **`swells` in a `Living`** is how much of it shows. 0 is a body with bones only, to compare with.

## What it takes

A horse of 31 bones and 82 muscles, with 274 hanging hairs and its walk, takes 0.4 to 0.5 ms a step natively in the cloud. It is drawn with 62,000
triangles near by, 17,000 from 9 metres and 14,000 from 24. The file is 3 MB.

## What it does not do

The skin does not know what it touches, so a hand does not press a dent in it; [`soft`](../soft/README.md) does that. What was learnt
misses what the whole body would have given by 4 mm on average, most in the folds.
