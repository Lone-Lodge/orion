# orion_facts

What is sure to stop the program when it runs is refused when it is built.

```
orion_ast_to_ir -> orion_facts
```

`sure_faults` follows the finished IR once, from the top, and keeps what is known
about each value:

- the **least and the most** a whole number can be, and how long a list can be
- which **keys** a table has, when it was written out here or `has` was asked
- what an `if`, a `require` or a loop has **settled** on the way

It answers with every index, key, division, sum, shift, `require` and `ensure` that
stops each time it is reached. What it cannot settle it says nothing about: the
check stays in the program. A line that no run can reach is left alone, and so is a
`require` that is the word `false`.

`open_questions` is for a function marked `proven`, and turns this round: it answers
with everything it cannot settle. To settle more it also keeps how far apart two
numbers are (`i` is less than `length(xs)`), guesses what holds round a loop and
tries the guess, and follows the functions that are called, by what they `require`
first and what they answer.

`settled_promises` is the same proof for every `ensure` in the program: one that always
holds is not checked when the program runs, and one that is broken on a way out is
refused. The rest are checked as before. It does nothing in a program without `ensure`.

A call is held against the `require` lines that open the function it calls.
