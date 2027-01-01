# orion_driver

The self-hosted driver - the top of the graph, and the program the rest of the
compiler is a library to.

```
orion_self <input.or> [output.ll] [orb-root...]
```

## Multi-orb

It scans the entry file for `use NAME` lines, resolves each name to an orb
source (the `.or` files in the folder `NAME` under a set of search roots), recursively discovers that
orb's own uses, and compiles everything as one program. That replaced
`tools/bundle_orbs.sh`: no bash, one command builds a whole dependency graph.

Resolution roots, first hit wins:

```
any extra argv paths
<entry-dir>/orbs/
<entry-dir>/../orbs/
<entry-dir>/../../orbs/
orbs/
../orbs/
```

Unresolved names print a note and are skipped, because builtins - bytes, io,
fs and friends - live in the compiler and not in orb files.

## The compiler that stays

`--stay=folder` is what `orbit run` uses, so that a change in a game is seen at once: after the
program is written the compiler stays, with all it knows, and makes only the changed functions
again. The program is the one that a whole compile gives; `tools/stay_test.sh` holds it to that.
They talk through files in the folder, where N is 1, 2, 3...:

| file | who writes it | what it says |
|---|---|---|
| `ready` or `over` | the compiler | the first program is written, or it had errors or has ended |
| `ask.N` | `orbit` | compile again, to the path in the file |
| `soon.N` | the compiler | `<path>.changed.ll` has only the functions that are other than in the program with this number |
| `said.N` | the compiler | `ok`, `wrong` with what is wrong, or `no` with why; the last line is `end` |
| `alive` | `orbit` | must change every 20 seconds, or the compiler ends |
| `heard.N` | the compiler | it is at work with `ask.N`; without it in five seconds nobody is there |

`orbit build` has one of its own in a project, with `--stay-whole=5000`: each time all of the program is written, as a
whole compile writes it, so that what clang made of the parts is still good. It stays for five minutes when the first
compile took more than five seconds, and not when less than 4 GB of memory would be left (2 GB while it waits), nor
where `CI` is set. `ORION_STAY_FROM` is another number of milliseconds than 5000.

After `no` it ends, and the whole is compiled: a type was changed, a new orb is used, a function
takes numbers with fractions that it did not take before. A pass that keeps something about a
function must do so in a slot while `made_by` tells whose it is, so that it can be let go of.

`--open=folder` has the files that an editor has open, as they are there: `list` says a number and a path on each
line, and the text is in the file with that number. `has` gets the paths of all that the program is made of. For
`check` a function that only stands on another line than before is not made again (`src:moved`).

## Watch out for

Declaration order does not matter: `ast_program_to_ir` collects all signatures
before lowering any body, so orbs concatenate in discovery order with the entry
last.

Fail-fast: any `compile_error()` during lowering or emit means no output and a
non-zero exit.
