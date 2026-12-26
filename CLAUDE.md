# Orion

A self-hosted language: `orbs/` holds both the libraries and the compiler
(`orion_lex` -> `orion_parse` -> `orion_ast_to_ir` -> `orion_emit_llvm`), `runtime/` the C it links against.
CONTRIBUTING.md has the branch, commit and diff rules.

```sh
bash tools/bootstrap.sh          # fresh clone -> dist/orion.exe, dist/orbit.exe
dist/orbit.exe run file.or       # compile, link, run; exit code is what main returns
dist/orbit.exe map quat_mix      # what a name is, what it uses, who uses it
bash tools/test.sh sum_types     # smoke tests whose name contains the word
bash tools/gates.sh [word...]    # every gate, or the matching ones; same as CI
```

- Ask `orbit map` before grep or reading a `lib.or` whole: `map name` or `map orb.name`
  before a change, `map orb` for what an orb offers, `map wave height` when the name is
  not known. It costs a third to a tenth of the tokens. Then read only the lines it names.
- The binaries are named `.exe` on every platform. On Windows, run the scripts in Git Bash.
- Everything under `dist/` is generated. So are `docs/reference.html`,
  `docs/samples.json`, `docs/syntax.sv.html`, `docs/first_game.sv.html`,
  `lyktorna.or` and `island.scene` in `examples/first` and `tools/shapes.txt`: a red gate
  names the script that rewrites them.
- Orion looks like Python and is not. Use the `write-orion` skill before writing
  any `.or`, and `change-compiler` before touching `orbs/orion_*` or `runtime/`.
