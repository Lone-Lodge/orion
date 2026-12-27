# Game parts verification

The branch integrates origin/dev at e9bd5a9c and the existing remote
chatgpt/game-parts work. The compiler was rebuilt on Windows. The tests
ran sequentially without opening a window. The final report commit follows
the code commit b76a7bc7.

## Findings, highest severity first

| Cause and smallest example | Result |
| --- | --- |
| A quest could finish an opened dependent goal after its held prerequisite was lost. Oil is held, then lost before `lit` becomes true. | Recheck prerequisites on completion. An alternative goal also satisfies a dependency without inventing the skipped fact. Tests in quest. |
| A negative transfer acted like a request to move the whole stack. Move count -1 from slot 0 to slot 1. | Reject negative transfers. Nonpositive additions return zero and leave the bag unchanged. Tests in inventory. |
| An unknown action could remove a key from another action. Rebind `missing` to `f`. | Leave bindings unchanged for unknown or empty inputs. Protect the last key when a same-device swap is impossible. Tests in steer. Shared default keys still activate both actions. |
| Two usable buttons named `Same` made a headless press select the first. | Return an ambiguity error. UI tests also cover long words in mirrored menus. |
| A payload-free enum passed to `say` lost its name in a generic call. `repros/plain_enum.or` shows it. | Return a diagnostic directing the caller to `say_named` and flag it in `line_faults`. Full typed lookup needs enum metadata in generic calls. Compiler changes are outside scope. |

Repeated and missing-target casts, missing translations and right-to-left
text, invalid talk links and cycles, quest order and repeated completion,
and the combined save/load all have windowless checks. The ability suite
checks that rejected casts do not spend mana. The combined programs check
the saved state and the restored world, bag, quest, conversation and
cooldown. No changes were needed in dialogue or widgets beyond examples.

## README observations

- The bag widget expects `list of maybe Item`. Inventory removal takes
  a bag, name and count. The insertion and atomic operations have different
  return values.
- Quest and talk constructors take no book. The book goes to each operation.
  Unused results must be consumed, and mutable bindings need `edit`.
- A talk answer uses the full line/answer name and waits for the final page.
  The game applies the returned news.
- Ability participants must join the effects system. Cooldown display is a
  fraction from 1 to 0. A rejected cast leaves mana unchanged.
- Key reassignment returns the displaced action. A swap cannot remove
  another action's last key when the requested kind has no key to trade.
- A screen is a record. Keyboard activation needs focus. The headless press
  helper requires a unique label.
- A plain enum loses its name in the generic language API. The diagnostic
  recommends `say_named`; a typed variant with arguments also works.
- The examples now include runnable windowless programs. The original
  guesses and additional observations are in tests/game_parts/README.md.

## Verification

Run from the repository root unless shown otherwise.

```powershell
git fetch origin
git merge --no-edit origin/dev
bash tools/bootstrap.sh --no-tests
python tests/game_parts/run_probes.py
python tests/game_parts/check_examples.py
python tests/game_parts/check_readmes.py
bash tools/negative_test.sh
bash tools/docs_check.sh
```

The merge brought dev to e9bd5a9c. Bootstrap converged at stage 2/3.
All nine probes, eight marked README examples and the additional README
check passed. Negative tests rejected all 259 inputs. Documentation checks
passed 13 samples, contrast and reference checks. The final fetch and merge
reported already up to date.

For the individual orb suites, enter each `tests/game_parts/targets/<orb>`
directory and run `../../../../dist/orbit.exe test`. Results were inventory 17, quest 8,
dialogue 5, steer 11, ability 13, ui 55, widgets 6 and language 14.
One initial merged steer run failed on conflicting device-swap expectations.
The implementation and its new test were aligned with the existing
same-device rule, and all 11 steer tests then passed.

The existing remote branch was merged with `git merge --no-edit
origin/chatgpt/game-parts` to preserve its work. README conflicts retained
the upstream text and the verified examples. No force push was used.
The plain-enum reproduction was also run with
`../../dist/orbit.exe run repros/plain_enum.or` from tests/game_parts.
It exits 1 because the desired typed translation is still unavailable.

No full repository test suite, graphical rendering, browser build, other
operating systems or live input devices were tested. The tests use simulated
input. The compiler and protected directories were left unchanged relative
to origin/dev.
