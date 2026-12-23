# Open faults

Programs that give a wrong answer, crash, hang or are refused although they are
right. Found by attacking `428b678`; no gate runs them. Most print `want` and
what they got: `dist/orbit.exe run tests/open/<name>.or`.

Fix in the order of the numbers in the file names, one smoke or negative test
per cause, and delete the program here in the same commit. `lib.or` below is
`orbs/orion_ast_to_ir/lib.or`; look functions up by name.

`python tests/open/fuzz.py 0 20` runs random list programs against a Python
model with deep copies. It knows every shape that once let two names share a
list. 100 programs held.

## 5. The docs promise what is not so

Done.

## 6. Single faults

- Arena reset across `yield_now` is not settled.

## 7. Right code refused

Done.

## Also seen

- `100000000 / 1` prints `1e+08`.
- The line after `resume(v)` never runs, silently.
- Lists are never freed: 67 bytes a turn for a new four-item list.
- The compiler copies 103 of its own lists on every append.
- `use core.option` is accepted and does nothing.
- Effect operations are never compared with their handler.
- About one broken program in 200 is refused at `line 0:0`: `ITERS=2500 bash tools/fuzz.sh`
  prints them as UNLOCATED.

## Afterwards

A smaller attack round, then speed (the compiler on itself, then finished
programs against Rust), then random programs at scale and memory tooling for the
C runtime. The old web backend (`orion_ast_to_wasm`, `orion_emit_wasm`) stays
until its owner has decided.
