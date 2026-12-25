# How the moves of people are made

`orbs/motion/person.moves` comes from here. Nobody needs to run it to use it.

It is made of two files by [Quaternius](https://quaternius.com), given to everybody (CC0 1.0):
`UAL1_Standard.glb` from
[Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and
`UAL2_Standard.glb` from
[Universal Animation Library 2](https://quaternius.com/packs/universalanimationlibrary2.html).

```sh
mkdir /tmp/moves && cp tools/moves/pack.or /tmp/moves    # and the two files
cd /tmp/moves && <orion>/dist/orbit.exe run pack.or
cp person.moves <orion>/orbs/motion/
```

It prints `first`, `count` and `rate` of every move: they are the `Move`s in `orbs/motion/lib.or`.
