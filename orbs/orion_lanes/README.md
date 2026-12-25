# orion_lanes

Loops over lists of numbers that ask once, before they start, instead of at every item.

```
orion_ast_to_ir -> orion_pack -> orion_lanes -> orion_count -> orion_emit_llvm
```

```
loop i in 0 until length(xs):
    xs[i] = xs[i] + vs[i] * 0.5
```

Each `xs[i]` asks whether `i` is inside the list. Those questions stand in the way of
reckoning with several numbers at a time, which a processor does as fast as with one.
So a loop like this is written twice, with a question in front: do all lists it reads
and writes hold what they should, and are they long enough for the whole loop? If so
the copy runs, which asks nothing and which clang makes run four `f32` at a time. If
not, the loop runs as written and stops where it should. The answers are the same.

`short_loops` does another thing: a `loop parallel` whose turns only reckon and write their
own is called as `orion_par_short`. The runtime sees how long its turns take, and when all of
them are over in less than it takes to wake the other threads, they run where they are. A turn
that may wait for another, by reading a file, a slot or the net, always has threads.

A loop gets a copy when

- it goes over whole numbers, up to an end that is known when it starts, and has no
  loop inside it,
- it does nothing but reckon, choose and read and write lists: no calls but those
  to `sqrt` and the like, no texts, nothing that makes a list longer,
- the lists stay the same ones through the loop,
- at least one of them is read or written at the loop's own number: `xs[i]`.

Every other loop is left as it is. So is an `xs[i + 1]` in the copy: it asks as before,
and then the loop is quicker but goes one item at a time. A sum of `f32` or `number`
does too, since adding in another order gives another answer.
