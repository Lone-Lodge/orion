# orion_inline

Small functions over records of numbers are put where they are called.

```
orion_ast_to_ir -> orion_inline -> orion_pack -> orion_lanes -> orion_count -> orion_emit_llvm
```

`at[i] = add(at[i], scale(speed[i], dt))` hands a record from function to function,
and a record that is handed over needs memory of its own. With the bodies in place of
the calls, `orion_pack` sees that they are only read from, and makes none of them.
Nobody asks for it, and no program can tell but by its speed.

**Put in place** is a function that is given or answers a record that a list keeps
packed (`orbs/orion_pack`), when it

- is given nothing but such records, numbers and functions,
- has one way out, at its end: `if` and `choose` that answer are fine, an early
  `return` is not,
- has no loop, and no `edit` variable but of numbers and such records,
- does not call itself, and is not over 1,500 instructions with those it calls.

Any other is called as before. Numbers alone travel without memory, so functions of
those are left to LLVM, but for small ones, such as `abs` and `clamp`, called in a small
loop, also by a function that itself is put there: they would keep `orion_lanes` from running several items at a time. Functions that are handed over as values go the same way when
the compiler knows which one it is.
