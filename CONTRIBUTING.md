# Contributing

The short version: build it, change it, prove it, and keep the diff small.

## Build

You need `clang`, and `bash` (Git Bash on Windows).

```sh
bash tools/bootstrap.sh
```

From a bare checkout: the committed seed builds a first compiler, that compiler
rebuilds itself to a fixpoint, `orbit` is built, and the smoke suite runs.

## Prove it

```sh
bash tools/gates.sh              # every gate, and exactly what CI runs
bash tools/gates.sh negative lsp # only the ones whose name contains a word
PART=2/4 bash tools/gates.sh     # the second of four shares; CI runs them on a machine each
```

Each gate is also a script of its own in `tools/`, run from the repo root. A new
`tools/<name>_test.sh` or `<name>_check.sh` is picked up by being there. The lsp
and wasm gates want `node`, the wasm gates a clang with the wasm32 target and
`wasm-ld`, and the docs gate all of them and `python`.

A change that adds behaviour adds a test that fails without it. A gate nobody
runs is worse than no gate: `tests/keywords` sat green for a month while the
language moved out from under it, and nothing said a word.

## The shape of a change

- **The simplest thing that works.** Fewer files, fewer concepts.
- **A comment says what the code cannot.** A why, a trap, a measured number. If
  it repeats the line below it, delete it.
- **One subject line, lower case, saying what is now true.** `parser: a rule
  body ends at patch and law`, not `fix parser bug`.
- **No retired spellings.** `orbit run tools/orbstat.or` reports them for
  every library orb (the compiler's own `orion_*` are skipped); keep it clean.

## Sending a change

Two branches, and that is all: **`dev`** is where work lands, **`main`** is what
has been released. Open your pull request against `dev` - it is the default
branch, so a fork targets it without you having to think about it.

You cannot push here, and that is the point: fork, branch off `dev`, and open a
pull request. CI runs the gates on every one, on Linux, Windows and macOS, and `dev`
will not take a merge until they are green. Nothing lands unread and unproven.

`main` only moves for a release, and only by the maintainer.

What gets merged: one thing at a time, small enough to read in a sitting, with
the gate that proves it. What does not: a rewrite nobody asked for, a change
with no way to tell whether it works, or a diff that mixes a fix with a
reformat. If you are unsure whether something is wanted, open an issue first
and ask - that costs you nothing and saves you an afternoon.

## When the seed will not build

The committed seed is a compiler, and a commit that renames a word the
compiler itself uses can leave it unable to build the sources that follow it.
Two scripts exist for exactly that, and nothing calls them because you only
reach for them when you are stuck:

```sh
bash tools/bootstrap_bridge.sh   # get past a commit that renames a builtin
bash tools/bootstrap_walk.sh     # the seed is older than the sources
```

## Where things live

```
orbs/       the libraries, and the compiler itself
kits/       things a game may choose: `use` finds them as it finds an orb
runtime/    the C runtime the emitted code links against
tools/      bootstrap, the gates, benches, the LSP, orbit
tests/      the smoke suite, the negatives, the project gates
examples/   Orion Showcase, the game of the guide, and ten_coins, a game in one file
docs/       the Field Guide and the library reference
```
