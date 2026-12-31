#!/usr/bin/env bash
# learn.sh - Orion inside a page: the compiler and the runtime as WebAssembly.
#
#   bash tools/learn.sh base        dist/learn/base.wasm, the runtime. Seconds.
#   bash tools/learn.sh compiler    dist/learn/compiler.wasm, the compiler itself. About a minute.
#   bash tools/learn.sh page        dist/learn/site, the tab "Learn" with all it needs
#   ORBS="ui save" bash tools/learn.sh page    of these orbs
#
# With them docs/learn/run.js compiles and runs a program where it is read, with no server.
# Neither is committed.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/dist/learn"
CLANG="${ORION_WEB_CLANG:-${CLANG:-clang}}"
command -v "$CLANG" > /dev/null || CLANG=clang
mkdir -p "$OUT"
PAGE="--target=wasm32 -ffreestanding -mbulk-memory"

runtime() { "$CLANG" $PAGE -c "$ROOT/runtime/orion_wasm.c" -O2 -ffunction-sections -fdata-sections "${@:2}" -o "$OUT/$1"; }

base() {
    runtime base_rt.o '-DPROGRAM_MAIN="page_program"' -DPAGE_BASE
    "$CLANG" $PAGE -c "$ROOT/docs/learn/page_base.c" -O2 -o "$OUT/page_base.o"
    "$CLANG" $PAGE -nostdlib "$OUT/base_rt.o" "$OUT/page_base.o" -Wl,--no-entry -Wl,--export-all -Wl,--export=__stack_pointer -Wl,--strip-debug \
        -Wl,--allow-undefined -Wl,--export-table -Wl,--growable-table -Wl,--stack-first -Wl,-z,stack-size=1048576 -o "$OUT/base.wasm"
}

compiler() {
    runtime compiler_rt.o
    "$ROOT/dist/orion.exe" "$ROOT/tools/orion_driver.or" "$OUT/compiler.ll" --web --quiet "--lib=$ROOT/orbs" "$ROOT/orbs"
    # The compiler keeps numbers and values in the same untyped tables, and tells them apart by
    # where values lie. So they lie above the largest numbers it has, the lines of a program,
    # which count from 100 000 000. The room below is never touched, and costs nothing.
    # The text says what computer it is for, and clang says that it is another: that is meant.
    "$CLANG" $PAGE -Os -msimd128 -nostdlib -ffunction-sections -Wno-override-module "$OUT/compiler.ll" "$ROOT/docs/learn/page_compiler.c" \
        "$OUT/compiler_rt.o" -Wl,--no-entry -Wl,--gc-sections -Wl,--strip-debug -Wl,--export-memory -Wl,--export=__stack_pointer \
        -Wl,--export-table -Wl,--stack-first -Wl,-z,stack-size=8388608 -Wl,--global-base=134217728 -o "$OUT/compiler.wasm"
    rm -f "$OUT/compiler.ll"
}

# Is it there, and newer than all that it is made of?
is_new() { local it="$OUT/$1"; shift; [ -f "$it" ] && [ -z "$(cd "$ROOT" && find "$@" -type f -newer "$it" | head -1)" ]; }

page() {
    # All but the compiler's own, which nobody uses in a program.
    local orbs="${ORBS:-$(cd "$ROOT/orbs" && for it in */README.md; do case "$it" in orion_*) ;; *) [ ! -f "${it%/*}/Orb.toml" ] || printf '%s ' "${it%/*}" ;; esac; done)}"
    is_new base.wasm "$ROOT/runtime" "$ROOT/docs/learn/page_base.c" || base
    # shellcheck disable=SC2046
    is_new compiler.wasm "$ROOT/runtime" "$ROOT/docs/learn/page_compiler.c" "$ROOT/tools/orion_driver.or" $(cd "$ROOT" && dist/orion.exe tools/orion_driver.or orbs orbs | tr -d '\r' | sed -n 's#^ORB \(.*\)#orbs/\1#p') || compiler
    # shellcheck disable=SC2086
    (cd "$ROOT" && dist/orbit.exe run tools/learn.or main "$OUT/learn.json" $orbs > "$OUT/learn.log" 2>&1) || { cat "$OUT/learn.log"; exit 1; }
    node "$ROOT/tools/learn_make.mjs"
}

for part in "$@"; do "$part"; done
