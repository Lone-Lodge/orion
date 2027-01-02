# Contributing

The short version: build it, change it, prove it, and keep the diff small.

## Build

You need `clang`, and `bash` (Git Bash on Windows).

```sh
bash tools/bootstrap.sh
```

From a bare checkout: the committed seed builds a first compiler, that compiler
rebuilds itself to a fixpoint, `orbit` is built, and the smoke suite runs. After that it
starts from the compiler that is there: one that writes itself from today's source is
today's, so nothing is built or tested again (9 s). `--fresh` begins from the seed.

## Prove it

```sh
ONLY="2d ui" bash tools/gates.sh orb_test    # these orbs, while you work
bash tools/gates.sh --touched    # what your change touches and reaches: once, when it is done
bash tools/gates.sh              # every gate, as CI runs them on `dev`
bash tools/gates.sh negative lsp # only the ones whose name contains a word
PART=2/4 bash tools/gates.sh     # the second of four shares; CI runs them on a machine each
```

What a change reaches is asked of the compiler (`tools/touched.sh`): the claims and tests of
the orbs you changed are run, and every program and orb that is made with them is read by it.
Do not run the whole suite to be sure. It runs on GitHub after the merge, and a green gate
says the same thing the second time.

`bash tools/covers.sh` runs the gates with a compiler that tells of each line it comes to, and
`orbit run tools/covers_view.or` shows what no test runs yet, orb by orb and line by line. It takes
a quarter of an hour, so it is for finding what to test and not for every change.

`python3 tools/twin.py` makes programs by lot, each in Orion and in Python, and both must say the same. It finds what
goes wrong when forms that work by themselves are used together. `--less 7:3:5` gives the few lines a finding needs.
`python3 tools/copies.py` does the same for one promise: a copy stays as it was, however the other is written.

Each gate is also a script of its own in `tools/`, run from the repo root. A new
`tools/<name>_test.sh` or `<name>_check.sh` is picked up by being there. The lsp
and wasm gates want `node`, the wasm gates a clang with the wasm32 target and
`wasm-ld`, and the docs gate all of them and `python`.

A change that adds behaviour adds a test that fails without it. A gate nobody
runs is worse than no gate: `tests/keywords` sat green for a month while the
language moved out from under it, and nothing said a word.

An orb is its folder, and nothing else decides what is in it: `Orb.toml` says name, version, a line on what it is,
the `group` it is found in and its `layer`. The layers are 1 base, 2 what touches the computer, 3 the parts of a game,
4 the engine, 5 the tools, and an orb uses only its own and those below. Nobody raises an orb's version by hand:
`tools/cl.sh version` does it, by what has changed in what the orb offers.

A program that shows what an orb is for lies in `orbs/<orb>/examples/<name>.or`: a title in its first
comment, below it what to try, then the code. `orbit map <orb>` lists it, `orbit learn` shows it
in a browser, where it can be changed and run, and `tools/learn_test.sh` runs it. Beside one with a
picture may lie `<name>.jpg`, shown until it draws, and `<name>.json`, which says what in the picture
belongs to which line and `dial`: see `orbs/effects/examples`.

## The shape of a change

- **The simplest thing that works.** Fewer files, fewer concepts.
- **A comment says what the code cannot.** A why, a trap, a measured number. If
  it repeats the line below it, delete it.
- **One pull request, one commit.** Its words follow the form below.
- **No retired spellings.** `orbit run tools/orbstat.or` reports them for
  every library orb (the compiler's own `orion_*` are skipped); keep it clean.

## Sending a change

Two branches, and that is all: **`dev`** is where work lands, **`main`** is what
has been released. Open your pull request against `dev` - it is the default
branch, so a fork targets it without you having to think about it.

You cannot push here, and that is the point: fork, branch off `dev`, and open a
pull request. CI runs `gates.sh --touched` on every one, on Linux and Windows, against `dev` as it is
that minute, so a newer `dev` need not be taken in unless the two clash. After the merge every
gate runs on `dev`, on macOS too. Is it red, it is mended or the change taken back before
anything else goes in: `quick` lets through only a title that begins with "!Update Mend dev", or the tag `#Undo`.

### The words of a change

A pull request goes into `dev` as one commit, and its number is the CL number:

```
!Update CL-494 Fix black menu while a game loads

- Menu is drawn before the world

#Build
```

- **`!Add`, `!Update` or `!Del`**, then a short clear title: a capital letter first, no full stop, 72
  characters at most. The pull request has the same title, with the number or without.
- **A few short points** when there is more to say: what it is or why, not how. Leave them out otherwise.
- **Tags last**, if any. Put points and tags first in the pull request's text, before any heading.

| Tag | What it does |
|---|---|
| `#Build` | packs the games for Windows, Linux and Mac after the merge |
| `#Pages` | packs the games as web pages after the merge |
| `#Docs` | makes the docs again from the code after the merge |
| `#Major` `#Minor` `#Patch` | the change raises the version: `bash tools/cl.sh version minor` |
| `#Slow` | every gate is run before the merge, not only what is touched |
| `#Perf` | measures what a picture costs before and after, and warns of what got slower |
| `#Undo CL-494` | takes that change back: `bash tools/cl.sh undo 494` |
| the name of a DLC | the change belongs to that DLC |

What `#Build`, `#Pages` and `#Docs` make lies in the run `tags` on GitHub for two weeks. Push after you
have written `#Slow`: words alone do not start the gates again.

Write nothing in `CHANGELOG.md`: `bash tools/cl.sh version minor` makes its list from these words when the version is
raised, and `bash tools/cl.sh news` shows what will stand there.

`bash tools/cl.sh merge 494` checks the words, writes the commit and merges. Use it and not the button.

In a private repository GitHub's machines cost money, and stand still by themselves. Then the same is asked here:

| When | What |
|---|---|
| before a merge | `bash tools/prove.sh` on Linux, in place of `gates.sh --touched`. `cl.sh merge` refuses without it |
| once a day | `bash tools/prove.sh dev all` on Linux, `bash tools/prove.sh dev` on Windows. Red holds back all but the mend |
| before a release | every gate on GitHub, by the pull request to `main`; the Mac by hand, under Actions |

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
examples/   Orion Showcase, the game of the guide, and ten_coins, a small whole game
docs/       the Field Guide and the library reference
```
