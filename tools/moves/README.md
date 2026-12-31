# How the moves of people are made

`orbs/motion/person.moves` comes from here. Nobody needs to run it to use it.

How they walk, run and sprint is one stride each out of the recordings that `mimic` has: `stride.or` finds the one
that is most even, and makes it the same to both sides. How they jump and land are recordings too: `jumps.acts`, which [`tools/people`](../people) makes. "The data
used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

The rest is made of two files by [Quaternius](https://quaternius.com), given to everybody (CC0 1.0):
`UAL1_Standard.glb` from
[Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and
`UAL2_Standard.glb` from
[Universal Animation Library 2](https://quaternius.com/packs/universalanimationlibrary2.html).

```sh
mkdir /tmp/moves && cp tools/moves/pack.or /tmp/moves    # and the three files
cd /tmp/moves && <orion>/dist/orbit.exe run pack.or
cp person.moves <orion>/orbs/motion/
cd <orion> && dist/orbit.exe run tools/moves/stride.or    # writes the strides into it, and needs none of the files
dist/orbit.exe run tools/moves/rise.or -- <folder>        # and how they get up, out of 140_01.bvh and 140_09.bvh
```

It prints `first`, `count` and `rate` of every move: they are the `Move`s in `orbs/motion/motion.or`.
