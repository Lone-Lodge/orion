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
  to `sqrt` and the like and to small functions over numbers, such as `abs` and `clamp`
  (`orion_inline`), no texts, nothing that makes a list longer,
- the lists stay the same ones through the loop,
- at least one of them is read or written at the loop's own number, `xs[i]`, or at that
  with something added that stays the same: `xs[at + i]`, `xs[row * wide + i]`, `xs[i - 1]`,
  or always at one place: `bodies[i]` in a loop over `j`.

A row, `rows[y][x]` in a loop over `x`, is found once and asked about as any other list. A whole number
is written without a question when the list holds nothing that has to be given back.

What is added is asked about too: it has to be under 268 million, so that no sum
on the way can be too large. A list in a record, `b.weights[at + i] = v`, is written where
it lies when the record and the list belong to `b` alone, which `orion_lanes_own` in the
runtime tells. A loop with such questions first asks if it has 8 turns, since fewer are
over sooner than the questions.

`at[i] = add(at[i], scale(speed[i], dt))` does the same with x, y and z, which lie in a row. When every
number of a record is made alike, of its own place in the other records and of what stays the same, the copy
is one loop over all the numbers (`as_a_row`): three times as fast, as nothing is sorted into four x, four y and
four z first. The records must hold `f32` only, as many of them in each list, and all be read at `i`.

Every other loop is left as it is. So is an `xs[2 * i]` or `xs[js[i]]` in the copy: it
asks for its place as before, but not for what the list is made of, and then the loop is quicker but goes one item at a time. A sum of `f32` or `number`
does too, since adding in another order gives another answer.
