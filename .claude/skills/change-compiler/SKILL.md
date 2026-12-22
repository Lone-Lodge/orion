---
name: change-compiler
description: Change the Orion compiler or its C runtime safely - rebuild to a fixpoint, keep both backends and the seed working. Use when editing orbs/orion_* or runtime/, when a gate such as seed_check, wasm_conformance or docs_check is red, or when the user says "fix the compiler", "add a language feature", "bootstrap fails", "ändra kompilatorn", "ny syntax", "wasm-felet", "fröet är gammalt".
---

The compiler compiles itself, so an edit does nothing until it is rebuilt, and a
broken one can take away the binary you need to fix it.

## Steps
1. Write the failing test first (`write-orion` skill): a smoke test for new
   behaviour, a negative test for a new error.
2. Edit. Lowering lives twice: `orion_ast_to_ir` (native) and `orion_ast_to_wasm`.
   Change both, or make wasm refuse with `compile_error`.
3. Rebuild: `bash tools/self_bootstrap.sh && bash tools/build_orbit.sh`. It must
   end in "fixpoint reached".
4. `bash tools/gates.sh`. All of it: compiler bugs show up far from the edit.
5. Regenerate what a gate calls stale, with the command it names, and read the diff.

## The seed
`tools/seed/orion.ll` is an old compiler that builds the current sources on a
fresh clone. So the compiler's own source may only use syntax the seed knows.
- `seed_check` red: run the refresh command in the header of `tools/seed_check.sh`.
- New syntax used by the compiler itself takes two steps: teach it, refresh the
  seed, then use it.
- `dist/orion.exe` broken: `bash tools/bootstrap.sh` starts over from the seed. If
  the seed cannot build the sources, see `bootstrap_bridge.sh` and
  `bootstrap_walk.sh` in CONTRIBUTING.md.

## Gotchas
- `wasm_conformance` counts passes against `BASELINE_OK` in
  `tools/wasm_conformance.js`. Raise it when the count rises; never lower it.
- A wasm module that "compiled ok" may still be refused by the browser: every
  expression must leave exactly the stack its type says. The gate loads each one.
- `docs/samples.json` holds compiled wasm, so any wasm change makes it stale:
  `bash tools/playground_bake.sh`. The "N of M samples baked" count may not fall.
- C that links `runtime/orion_rt.c` alone needs stubs for the names the compiler
  emits; copy them from `tools/png_test.sh`.
- `compile_bench` is only meaningful on an idle machine, against the same machine.
