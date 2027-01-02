# bvh

Reads `.bvh`, the plain text that recorded movements are often given away in. What comes out
is a [`glb`](glb.md) model with bones, no shape and one movement, so all that takes such a model
takes this one: [`puppet`](../../motion/docs/puppet.md) and [`mimic`](../../motion/docs/mimic.md).

```orion
choose read_bvh("walk", read_file("16_15.bvh") or ""):
    ok(somebody) then why = learn(edit habits, somebody)
    error(why) then print_line(why)
```

- Lengths are as in the file, often inches or centimetres. `puppet` and `mimic` go by how long
  the legs are, so it does not matter.
- At rest the skeleton stands on the floor, also when the file has its hips at 0.
- The first moment is left out: it is often somebody who stands with the arms out before it
  begins. So are moments with nothing but noughts. At least 30 a second are kept.
- Up has to be y, as it is in nearly every file.

Free recordings: Carnegie Mellon University has 2,500 at [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu),
free for all use, and [they are there as .bvh](https://github.com/una-dinosauria/cmu-mocap).
