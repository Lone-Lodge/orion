# orion_split

Cuts the program that the compiler wrote into parts that clang takes at the same time.
A part whose code did not change has the same text as last time, so its object is still
good: after a change in a game one part of twenty is made again.

```
split_program(ir) -> list of Part{name, ir}
```

While a game is worked on, `split_loosely(ir)` gives parts where any function can be replaced, and
`changed_part(ir)` makes of a few functions what is linked before them, so nothing else is made again.

`orbit build`, `run` and `web` use it for a program of 3 MB or more, and keep the objects
in `dist/rtcache/parts` for three days. So does `orbit package`: a game of the 3D template ran its tests as fast in parts as whole,
and came out in 2 minutes for three systems and not in 9.

The 3D template on four cores, 1 January 2027: 92 s the first time, 10 s after a change in it when the compiler stays
(`orbit build` in a project, see orion_driver), and before that 41 s.
Ten thousand things that move take as long for each picture as before, 6 ms.

How a part is made stands in `lib.or`.
