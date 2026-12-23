#!/usr/bin/env bash
# gates.sh - every gate, the same ones here and in CI.
#
#   bash tools/gates.sh                 # all of them
#   bash tools/gates.sh negative lsp    # only gates whose name contains a word
#   JOBS=2 bash tools/gates.sh          # fewer at a time
#
# A tools/*_test.sh or *_check.sh is a gate by being there: a list kept by hand
# forgets. The few that are named otherwise are added below.
# Needs dist/orion.exe and dist/orbit.exe: bash tools/bootstrap.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
[ -x dist/orion.exe ] && [ -x dist/orbit.exe ] || { echo "build first: bash tools/bootstrap.sh"; exit 1; }
export LOGS="$ROOT/dist/.gates"
mkdir -p "$LOGS"

GATES="demos_smoke test_workspace wasm_conformance orb_shapes"
for f in tools/*_test.sh tools/*_check.sh; do GATES="$GATES $(basename "$f" .sh)"; done
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) ;;
    *) GATES="${GATES/ setup_test/}" ;;   # the setup exe is Windows only
esac

run_gate() {
    local gate="$1" arg="" t=$SECONDS rc
    [ "$gate" = orb_shapes ] && arg=--check
    bash "tools/$gate.sh" $arg > "$LOGS/$gate.log" 2>&1; rc=$?
    if [ "$rc" = 0 ]; then
        printf '  ok    %-22s %4ds%s\n' "$gate" $((SECONDS - t)) "$(sed -n -e 's/^.*\(SKIP.*\)/  \1/p' -e 's/^skip  /  skip /p' "$LOGS/$gate.log" | head -1)"
    else
        printf '  FAIL  %-22s %4ds\n%s\n' "$gate" $((SECONDS - t)) "$(tail -15 "$LOGS/$gate.log" | sed 's/^/        /')"
        return 1
    fi
}
export -f run_gate

wanted() {
    [ "$#" = 1 ] && return 0
    local gate="$1" word; shift
    for word in "$@"; do case "$gate" in *"$word"*) return 0 ;; esac; done
    return 1
}

picked=""
for gate in $GATES; do wanted "$gate" "$@" && picked="$picked $gate"; done
[ -n "$picked" ] || wanted test "$@" || { echo "no gate matches: $*"; exit 1; }

fail=0
# The smoke suite takes every core, so it goes first and alone.
if wanted test "$@"; then run_gate test || fail=1; fi
case "$picked" in *lsp_test*) bash tools/build_lsp.sh > "$LOGS/build_lsp.log" 2>&1 || { echo "  FAIL  build_lsp, see $LOGS/build_lsp.log"; fail=1; } ;; esac

# Several gates are parallel inside; a few at a time is what keeps timings honest.
JOBS="${JOBS:-$(( $(getconf _NPROCESSORS_ONLN) / 8 ))}"
[ "$JOBS" -gt 5 ] && JOBS=5; [ "$JOBS" -lt 1 ] && JOBS=1
[ -z "$picked" ] || printf '%s\n' $picked | xargs -P "$JOBS" -I{} bash -c 'run_gate {}' || fail=1

echo
if [ "$fail" = 0 ]; then echo "  gates: green"; else echo "  gates: RED, full logs in dist/.gates/"; fi
exit "$fail"
