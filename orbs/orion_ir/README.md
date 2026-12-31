# orion_ir

The typed IR for orion-self.

- **SSA form.** Each instruction PRODUCES exactly one value.
- Other instructions REFERENCE values by id, an index into the function's
  instruction list.
- **Typed.** Every value has a type: `i64`, `ptr`, `truth`, `void`.

Its place in the pipeline:

```
lex -> parse -> AST -> IR -> orion_emit_llvm -> .ll -> clang -> .exe
```

## On all cores

A pass that goes through the functions one by one says `at_once("its name", n, work)`, or
`fns_at_once` for a list of functions. Each core takes a turn of eight and writes its slots in
a draft of its own (`runtime/orion_drafts.c`). The drafts are taken one by one in the order of
the functions. Did a turn read what one before it wrote, it is done over again, so the program
is the same to the last byte as if one core had made it.

- `work` may read and write slots. It may not write in lists that others have.
- A counter that every turn moves makes every turn wait for the one before. Note it by the function's
  own name, or start it anew for each function.
- `at_once_by` lets the rest see what the first told, and runs `told` after each turn, in order.
- What only remembers an answer is read inside `slots_draft_remembers`, and is nothing to redo a turn for.
- `dist/orion.exe file.or out.ll orbs --turns` says how long each pass took, how many turns were
  done over again and what they had read. `--alone` does all on one core. `tools/cores_test.sh`
  asks that both write the same.
