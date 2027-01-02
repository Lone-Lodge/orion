# Orion

A self-hosted language: `orbs/` holds both the libraries and the compiler
(`orion_lex` -> `orion_parse` -> `orion_ast_to_ir` -> `orion_emit_llvm`), `runtime/` the C it links against.
CONTRIBUTING.md has the branch, commit and diff rules.

```sh
bash tools/bootstrap.sh          # fresh clone -> dist/orion.exe, dist/orbit.exe
dist/orbit.exe run file.or       # compile, link, run; exit code is what main returns
dist/orbit.exe check file.or     # all that is wrong, and nothing is made; in a project the second time takes 2 s
dist/orbit.exe worst             # what is slow or wrong in the program that runs now, with file and line
dist/orbit.exe watch film.mp4    # what leaps, jerks and stands still in a film, or `watch 5` in the game that runs; see orbs/images/docs/film.md
dist/orbit.exe map quat_mix      # what a name is, what it uses, who uses it
bash tools/test.sh sum_types     # smoke tests whose name contains the word
bash tools/gates.sh --touched    # what your change touches and reaches; same as a pull request
bash tools/gates.sh [word...]    # every gate, or the matching ones; GitHub does it on dev
```

- Ask `orbit map` before grep or reading a `lib.or` whole: `map name` or `map orb.name`
  before a change, `map orb` for what an orb offers, `map wave height` when the name is
  not known. It costs a third to a tenth of the tokens. Then read only the lines it names.
- While you work, run only what you touched: `ONLY="2d ui" bash tools/gates.sh orb_test`,
  `SCREENS=flat bash tools/screen_test.sh`, `bash tools/test.sh word`. `--touched` once at the
  end. Never the whole suite by hand, and never again what is green and has not changed.
- Is the repository private, GitHub runs no gates: push, then `bash tools/prove.sh` in place of `--touched`.
- Write nothing in `CHANGELOG.md`: it is made from the title and points of each pull request.
- The binaries are named `.exe` on every platform. On Windows, run the scripts in Git Bash.
- Everything under `dist/` is generated, and what `tools/site.sh` makes in `docs/` (not committed). So are
  `lyktorna.or`, `scenes/start.scene` and `ui/lanterns.ui` in `examples/first`: a red gate
  names the script that rewrites them.
- Orion looks like Python and is not. Use the `write-orion` skill before writing
  any `.or`, and `change-compiler` before touching `orbs/orion_*` or `runtime/`.
- The other skills: `build-game` says where each part of a game is written and read about, `see-game`
  how to look at it without a screen, `speed-up-game` how to find what is slow, and `send-change`
  the way from a branch to `dev`.
