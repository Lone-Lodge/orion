# wildlife

Red deer and wolves of bone and muscle. They stand, graze, walk, trot and run with the gaits of [`stallion`](../stallion/README.md),
quicker as they are smaller.

```orion
use wildlife

edit wild = wildlife()
edit it = new_beast(wild, stag, vec3(0, 0, 0), vec3(0, 0, 1))
move_beast(edit it, wild, vec3(0, 0, 1), 9, ground, 1 / 60)      # which way, and how many metres a second
draw_scene(edit r, v, scene + drawn_beasts(wild, [it], v))
```

- `stag`, `hind` and `wolf` are what there is. `it.body.grazes` is how far down to the grass its head is, 0 to 1.
- Within 17 metres a wolf has its fur and a stag its mane, strand by strand, from [`hair`](../../orbs/hair/README.md).
- `deer.flesh` and `wolf.flesh` are made by [`tools/wilds`](../../tools/wilds/README.md).
