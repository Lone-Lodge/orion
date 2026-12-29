# Orion

[På svenska](README.sv.md)

A small, indentation-structured language that compiles to LLVM IR and then to a
native binary. No null, no exceptions, no garbage collector: every value
counts who holds it and is given back when nobody does. The compiler is written in Orion and compiles itself.

```python
define main() -> number:
    name = "world"
    print_line("hello {name}")
    0
```

**[Field Guide](https://lone-lodge.github.io/orion/)** - the whole language on
one page, in ten minutes, most samples runnable in the browser.
**[Library reference](https://lone-lodge.github.io/orion/reference.html)** -
every orb and every function it exports, generated from the source so it cannot
drift. Both are plain HTML in [docs/](docs/) as well: open the file, no server
and no network needed.

## Build

You need `clang`, and `bash` (Git Bash on Windows). Nothing else to build and use
Orion. The lsp and wasm gates and the playground also want `node`, the last two
a clang with the wasm32 target and `wasm-ld`, and the docs gate all of them and
`python`.

```sh
bash tools/bootstrap.sh
```

From a bare checkout to a working toolchain: the checked-in seed IR builds a
first compiler, that compiler rebuilds itself to a fixpoint, `orbit` is built,
and the smoke suite runs.

```sh
orbit run hello.or      # compile, link, run
orbit build hello.or    # leaves ./hello beside the source
orbit phone hello.or    # a game on a phone on the same wifi: scan the code it shows
orbit launch            # the same from a window, with your projects as cards
orbit learn             # the documentation of this Orion, with examples to change and run
orbit new mygame        # an empty game; `orbit new mygame 3d` or `2d` has somebody to steer
cd mygame && orbit run
```

No project file, no output path to name, no clang line to write.

## Check

```sh
bash tools/gates.sh              # every gate, a few at a time
bash tools/gates.sh negative lsp # only the ones whose name contains a word
```

The ones worth knowing by name:

| gate | what it proves |
|---|---|
| `tools/seed_check.sh` | the committed seed still builds the compiler, so a fresh clone can bootstrap |
| `tools/test.sh` | the smoke suite, one feature per program |
| `tools/project_test.sh` | the gates that need a project: the deterministic certificate, orb visibility |
| `tools/negative_test.sh` | programs that must be *rejected*, with the right message |
| `tools/combo_test.sh` | every pair of features used together |
| `tools/demos_smoke.sh` | the demo programs still run |
| `tools/docs_check.sh` | every code sample in the Field Guide compiles |
| `tools/wasm_conformance.sh` | the smoke tests answer the same in a web page |
| `tools/lsp_test.sh` | the editor server answers the way an editor asks |
| `tools/count_test.sh` | every value is given back, and none while it is still used |
| `tools/speed_test.sh` | a picture of the games gives the card and the program no more to do than before, also with the editor open |
| `tools/play_test.sh` | the games go on when somebody presses this and that for minutes, and take no more memory when left alone |
| `tools/fuzz_test.sh` | damaged programs are refused with a place, and what is taken is code that clang takes too |
| `tools/flaws_test.sh` | the picture of Orion Showcase flickers and trails no more than before |
| `tools/times_test.sh` | `--times` names the function that takes the time |
| `tools/compile_bench.sh` | how fast the compiler runs |
| `tools/health.or` | gates, speed, memory, leaks and open faults as CSV |
| `tools/health_ci.py` | the same from a CI run, for Windows and macOS |
| `tools/compare.py` | the same small programs in Orion, C, Rust, Go, Java, JavaScript and Python |
| `tools/runtime_bench.sh` | how fast the code it emits runs |

CI runs the same file on Linux, Windows and macOS, from a checkout with no binary on
disk, by hand from the Actions tab and on every pull request. The first time it
ever ran it found eleven real faults: unguarded Windows APIs in the runtime,
MSVC linker flags handed to the macOS linker, a stale seed, and five gates that
had been teaching words the language retired. Nine of the eleven failed on the
author's machine too. That is what a gate nobody runs is worth.

## Where the time goes

```sh
dist/orbit.exe run --record game.or                             # what it measures, counts and says itself, and game.trace
dist/orbit.exe run --times game.or                              # and game.times.txt, new every other second
dist/orbit.exe build --nsight game.or                           # an exe to start from NVIDIA Nsight Graphics
dist/orbit.exe web --times game.or                              # in the page's meter, `<canvas data-meter>`
node tools/speed.js game.wasm                                   # the same page without a browser, as on a telephone
```

A program measures itself with `measure "find paths":` and the lines to time under it, counts with `log_number`, and
says things with `log_warn`: see [`log`](orbs/log). `orbit run --record game.or` ends with what took the longest, and
`game.trace` opens at [ui.perfetto.dev](https://ui.perfetto.dev) with every core on one time line.

Each picture's time by orb and by function, on average and for the longest picture, and by shader on
the card (not on a Mac). A program built without `--times` has nothing of it.

The page's meter also has "Measure all": it leaves out one part of the picture at a time, first what is
drawn and then each function inside the shader that costs the most, and lists what the card saved by it.
That takes about ten seconds and only the dearest parts; afterwards it offers all of them, in about a minute.

## WebAssembly

```sh
dist/orbit.exe web prog.or     # prog.wasm, and orion_host.js beside it
```

It is the same compiler and the same runtime as a native program, built for the
browser with clang and `wasm-ld`. The page gets what the program's `external define`
lines ask for from its own JavaScript, calls `main` and the `public` functions of the
file, and hands over the rest with `orionHost` from `orion_host.js`;
`tests/page/wasm_demo` shows the first half and `docs/playground.js` the second. An
Orion `int` or whole `number` crosses as a BigInt, a real as a number.
Called through `host.start(instance)`, a function that calls itself too deep stops
with the same message as natively.

What a page does not have (sockets, processes, tasks that wait) is refused by name
when it is built. `node tools/playground.js` serves the Field Guide with its samples
runnable in the browser.

## Layout

```
orbs/       the libraries, and the compiler itself (lex, parse, ir, emit)
kits/       things a game may choose: `use` finds them as it finds an orb
runtime/    the C runtime the emitted code links against
vendor/     third-party C an orb links against: sqlite, whisper.cpp
tools/      bootstrap, test harnesses, benches, the LSP, orbit, the playground
tests/      the smoke suite, the negatives, and the gates that need a project
examples/   Orion Showcase, the game of the guide, and ten_coins, a small whole game
docs/       the Field Guide, the library reference, the syntax, how to port Orion
```

## Status

v0.1. Self-hosting, green on Linux, Windows and macOS. The same source emits the
same IR on either host.

Known gaps:

- **`x = append(x, v)` copies** when the compiler cannot prove `x` is uniquely
  owned. The common `edit x = []` build-in-a-loop is proven and appends in place;
  a list that is aliased, stored or captured stays a copy.
- **Multi-shot effects are experimental.** One-shot (`perform` / `handle` /
  `resume`) is the supported core and works everywhere. `ask` / `resume_with`
  runs on Windows fibers only; elsewhere `resumable_ok()` reports 0 and `ask`
  refuses rather than pretending.
- **Interactive terminal input** works on Windows and through a pipe anywhere.
  On a POSIX TTY, `orion_console_readline` returns nothing.

## License

Apache 2.0. Copyright 2026 Lone Lodge. See [LICENSE](LICENSE) and
[NOTICE](NOTICE).
