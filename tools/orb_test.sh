#!/usr/bin/env bash
# Every `define test_` and every `example` in every orb and kit holds.
#
#   bash tools/orb_test.sh
#   ONLY="2d ui" bash tools/orb_test.sh    # these orbs
#   SLICE=2/3 bash tools/orb_test.sh         # the second third of them
#
# `orbit test` does it for the orbs that a project owns, so each has a project of its own for a while, all at once.
set -e
cd "$(dirname "$0")/.."
export ORBIT="$PWD/dist/orbit.exe" work="$PWD/build/__orbtest"
. tools/orb_files.sh
rm -rf "$work"; mkdir -p "$work"

one() {
    local dir="$1" orb="${1##*/}" out
    mkdir -p "$work/$orb/src"; cd "$work/$orb"
    printf '[package]\nname = "orbtest_%s"\n\n[orbs]\n%s = "path:../../../%s"\n' "$orb" "$orb" "$dir" > Orbit.toml
    printf 'use %s\n\ndefine main() -> number:\n    0\n' "$orb" > src/main.or
    if out=$("$ORBIT" test 2>&1); then echo "  $orb: $out"; else echo "  FAIL  $orb"; printf '%s\n' "$out" | sed 's/^/    /'; touch "$work/red"; fi
    echo x > done
    rm -rf build
}
export -f one

dirs=$(for dir in orbs/*/ kits/*/ packs/*/; do
    dir="${dir%/}"; files="$(orb_files "$dir")"
    [ -z "$files" ] || ! grep -qE "^(public )?define test_|^ +example " $files || echo "$dir"
done)
if [ -n "${ONLY:-}" ]; then dirs=$(for dir in $dirs; do case " $ONLY " in (*" ${dir##*/} "*) echo "$dir" ;; esac; done); fi
[ -n "$dirs" ] || { echo "orb tests: none in $ONLY"; exit 0; }
[ -z "${SLICE:-}" ] || dirs=$(printf '%s\n' $dirs | awk -v at="${SLICE%/*}" -v of="${SLICE#*/}" 'NR % of == at % of')
JOBS=$(getconf _NPROCESSORS_ONLN); [ "$JOBS" -gt 16 ] && JOBS=16
printf '%s\n' $dirs | xargs -P "$JOBS" -I{} bash -c 'one {}' || touch "$work/red"
[ "$(ls "$work"/*/done | wc -l)" -eq "$(printf '%s\n' $dirs | wc -l)" ] || { echo "  FAIL  some orbs were never tested"; touch "$work/red"; }
[ ! -f "$work/red" ] || { echo "orb tests: RED"; exit 1; }
rm -rf "$work"
