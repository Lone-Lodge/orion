# orion_parts

What goes into a function and comes out of it goes as it is, with no record made to
carry it.

```
orion_ast_to_ir -> orion_inline -> orion_parts -> orion_pack -> orion_lanes -> orion_count -> orion_emit_llvm
```

A record needs memory of its own, and three times it was only made to be carried over a
call. Nobody asks for this, and no program can tell but by its speed.

```
define middle(a: Vec3, b: Vec3) -> Vec3: ...       # six numbers in, three out
define grow(edit xs: list of Vec3, by: f32) -> number: ...   # answers a number and a list
```

- **An answer** that is a record of numbers (`orbs/orion_pack`) comes back as its numbers.
  Who called makes a record of them only when something needs one.
- **An argument** that is such a record, of at most 32 numbers, goes in as its numbers.
- **`edit`** with an answer, or with more than one `edit`, comes back as a record of the
  answer and what was edited (`__Edits_..`). That record is never made: each comes back
  by itself, also a list or a text.

A function that is also used as a value, or called from a page, keeps the way it was: whoever
calls it cannot see how it is made. So does one where a call or an answer has another
type than it says.

In the IR a `return` with `args` answers all of them, the function's type is then
`parts:` with theirs, and `call_part` is number `lhs` of what call `value` answered.
