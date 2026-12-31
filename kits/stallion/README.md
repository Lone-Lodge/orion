# stallion

A horse of bone and muscle, 1.6 metres at the withers, that stands, walks, trots, canters and gallops.

```orion
use stallion

body = horse_flesh()
it = stallions_on_card(body)
edit s = new_stallion(body, vec3(0, 0, 0), vec3(0, 0, 1))

# A step: which way, and how many metres a second
move_stallion(edit s, body, RideAsked{way: vec3(0, 0, 1), fast: 6}, ground, 1 / 60)

# A picture
draw_scene(edit r, v, scene + drawn_stallion(it, [living_stallion(s, bay)]))
```

- **Ask for a speed and the gait follows**: 1.6 is a walk, 3.8 a trot, 6 a canter and 12 a gallop, and between
  them it goes over from one to the next.
- **A hoof stands where it came down** until it is lifted. The legs are bent from there, as those of a horse
  can be: the knee is locked while the leg carries, and stifle and hock bend together.
- **`leaps(edit s, 0.9)`** takes it over something so high, at the speed it has, and it goes on as it lands. `leap_now` is how high it is then.
- **`rears_up(edit s)`** has it stand on its hind legs for a while, frightened. `rears_now` is how far up it is.
- **`nimble`** above 1 is a horse with a good rider: quicker away, quicker to stop and to turn.
- **`ground`** is how high the ground is at a place, so it walks on hills too.
- **`saddle_of(s, body)`** is where a rider sits, and how the back leans there. There is no saddle yet.
- **The muscles work by themselves**, by which legs carry and how fast it goes. `tense` makes it work harder than that.
- **`lunges`, `winces` and `lies`**, 0 to 1, throw the head forward, jerk it aside and lay it on its side: the right one, or the left when `falls` is -1.
- **A `HorseCoat`** is a colour, how dark the legs and nose are, how much it shines, and its dapples: `bay`, `black_coat`, `chestnut`
  and `grey`, or your own.
- **It has no mane or tail hair.** That is [`hair`](../../orbs/people/docs/hair.md), as in `examples/sinews`.

[`ride`](../../orbs/character/docs/ride.md) has a horse one sits on, of wood and with its own way of moving. They are not joined yet.

## Where it comes from

`horse.flesh` is made by [`tools/horse`](../../tools/horse/README.md). The bones, muscles and gaits are Orion's own. The shape of the
head is `horse_head` by Tina at [Poly Haven](https://polyhaven.com/a/horse_head), CC0.
