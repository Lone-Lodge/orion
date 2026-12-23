# Open faults

Programs that give a wrong answer, crash, hang or are refused although they are
right. Found by attacking `428b678`; no gate runs them. Most print `want` and
what they got: `dist/orbit.exe run tests/open/<name>.or`.

Fix in the order of the numbers in the file names, one smoke or negative test
per cause, and delete the program here in the same commit. `lib.or` below is
`orbs/orion_ast_to_ir/lib.or`; look functions up by name.

`python tests/open/fuzz.py 0 20` runs random list programs against a Python
model with deep copies. 180 programs held. It does not know the shapes under 1
yet: teach `gen.py` them once they are fixed.

## 1. Two names share a list

A list is a value, but the pass that removes needless copies (`own_*`, `upp_*`)
answers "no copy" for shapes it does not recognise. Turn that round: copy when
unsure. Measure `tools/compile_bench.sh` and `tools/runtime_bench.sh` before and
after.

- `arm_answers_param`, `last_line_binds`: `own_ends_fresh` should recurse only
  into `Block`, `If`, `IfBlock` and `Match`, and ask `own_fresh` about the rest.
  `own_born_fresh` must not say yes for a name with no binding it has seen.
- `shadow_in_branches`: the `If` path of `own_branches` must join `after` into
  live, as the `Match` path does.
- `function_field`: `own_keeps` and `own_fresh` judge `b.get(xs)` by a global of
  the same name. The `ffargs` note knows the function-typed fields.
- `loop_over_if`: `own_loop` copies only a bare name. Copy whenever the body
  writes a name the walked expression mentions and that is not `own_fresh`.
- `spread_not_walked`, `spread_run_per_field`: nine walkers skip the `spread` key
  of `StructCons` (`subst_expr`, `nlam_expr_caps`, `nlam_lift`, `nlam_has`,
  `upp_bad_expr`, `own_kids`, `own_expr`, `num_scan_expr`, `num_rewrite_call`),
  and lowering evaluates it once per missing field. The old web backend reads the
  same key. Compare all the parser's node kinds with what `own_kids` walks.
- `append_after_if`: `upp_ordered_block` should be strict before the last push.
- `nested_if_in_arm`: `upp_bad_arms` must look at the tails of a nested `if`.
- `slot_get_annotated`: lowering of `is_own` copies by the expression's type; it
  needs the binding's declared type, and to refuse when neither tells.
- `later_argument`: in `own_args`, copy an argument that a later one writes. Rare.

## 2. Parallel loops

- `table_in_parallel`: entries lost, sometimes a crash or a hang. `slot_set` too.
- `nested_parallel`: hangs, `orion_par_run` has one static task pool. A loop
  directly inside another gives "unhandled Lambda".
- `return_in_parallel`: ignored.
- `neighbour_read`: the answer depends on timing; `docs/index.html` promises
  deterministic.

## 3. Types mixed up

- `type_var_mismatch`, `arm_types_differ`, `inline_if_types_differ`: crash.
- `bare_function_answer`: the answer of a parameter typed `function` is believed.
- `function_from_list`, `lambda_from_list`, `write_to_answer`: a function taken
  from a list, `some` or a loop loses its answer type. `lambda_from_list` was
  right in `49662f7`.
- `number_list_function_field`: a whole number is read as a real.
- `lambda_named_like_builtin`: the builtin wins, silently since `428b678`.
- `untold_some_struct`: invalid IR.

## 4. Lowercase types become `number`

As a field, in lists, and inside `maybe`, `result`, `list of`, `table of`.
Three of five programs written from the docs met this first.

## 5. The docs promise what is not so

- `edit_parameter`: decided to be in-out and marked at the call,
  `update(edit xs)`. Today `edit` counts as an extra parameter.
- `write_without_edit`: accepted, and lost for the caller.
- `ensure_at_exit`: decided to be checked when the function answers.
- No syntax in the docs for `loop parallel`, effects, `{..p, x: 4}`, variant
  payloads or `function(a) -> b`.

## 6. Single faults

- `avg_fraction`: `orbs/list/lib.or` divides with `//`.
- `defer_shadowed`: `defer` reads a loop variable of the same name.
- `arena_*`: a list or table born outside an arena and grown inside is
  overwritten after `arena_reset`. Slots have a check. Arena reset across
  `yield_now` is not settled.
- `variant_named_add`: an enum variant named `add` breaks `orbs/math`.

## 7. Right code refused

- The programs here: fractions in `ok`, `some` and own generics, `ok(round(x))`,
  an unannotated `ok(struct)`, branches of an `if` statement that end in
  different types, collecting a loop of lists, a lambda with untold parameters
  in a struct field.
- A list literal, call arguments and `+` cannot continue on the next line.
- `then:` in an arm; `collect` first; `u, v = v, u` without parentheses.
- A lambda in a `choose` arm, a table literal or another lambda.
- `-> (list of number, number)` answered with whole lists.
- List functions take numbers only: `reversed` on a list of structs.
- Messages teach retired words (`mut`, `->`, `fn`, `yield`), point at 0:0, or say
  `[number]` but `[number]`. `{{` in text gets no hint of `\{`.

## Also seen

- `100000000 / 1` prints `1e+08`. `round(-2.5)` is -3, which no doc says.
- The line after `resume(v)` never runs, silently.
- Lists are never freed: 67 bytes a turn for a new four-item list.
- The compiler copies 103 of its own lists on every append.
- `use core.option` is accepted and does nothing.
- Effect operations are never compared with their handler.

## Afterwards

A smaller attack round, then speed (the compiler on itself, then finished
programs against Rust), then random programs at scale and memory tooling for the
C runtime. The old web backend (`orion_ast_to_wasm`, `orion_emit_wasm`) stays
until its owner has decided.
