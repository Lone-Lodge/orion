# orion_count

Where a program holds its values and where it gives them back. Every text, list,
table, record and function value counts its holders (`runtime/orion_heap.c`); this
pass reads the finished IR and says, for each instruction, which counts change.

```
orion_ast_to_ir -> orion_pack -> orion_lanes -> orion_count -> orion_emit_llvm
```

- A **variable** holds what is stored in it until something else is, or the
  function returns.
- A **value** made or read in a block is given back after its last use there. One
  that is used in another block is given back when the function returns, or when
  the instruction that made it runs again. A list, table or record that was read out of
  something goes earlier, at the first label after its last use and the loops around
  that (`gone_at`): what a loop has gone over may be changed in place after it.
- An **argument** is held by the caller, a **result** is handed over to it.
- What goes with `edit` is let go of by the variable it lies in (`var_lend`), and
  taken over by the function's own. So its count says whether anyone else has it,
  and it is copied only then (`own_given`). A field that is written in leaves its
  record for as long as that takes (`field_move`, `field_back`).
- `p.xs = append(p.xs, v)` asks once: does nobody else have the list or the record, and is there room? Then the
  item is written where the list lies, and nothing leaves the record or is counted (`lent_lists`).
- `edit row = rows[i]` copies the row, but where `rows[i] = ...` comes before `row` is
  used, the count is asked for after that write, and nothing is copied (`taken_out`).
- A value read from a variable, list, table or record needs no count of its own
  while nothing between the read and its last use can give anything back. For a variable
  that goes for every way between the two, through loops and past an `if`.
- A **write** in a list that nobody reads the answer of is not counted: who holds the list
  still does.
- A word that **may be a number** is counted by what it was when it came: a number can
  equal the address some value gets later, in a web page often. `orion_hold_sure`
  answers with the word when it is a value and with 0 when it is not, and that answer
  (`.h` beside a value, `.k` beside a variable) is what is dropped. A function that is
  called as a value hands over its answer held, if it is a value when it is handed over.
  Lists, tables and records write down what they hold (`runtime/orion_heap.c`).
- A **plain** value, a number most of all, is never counted. `count_facts` finds
  the arguments and results that are plain in every call of the program.

`count_values` answers with a plan; `orion_emit_llvm` writes it out.
