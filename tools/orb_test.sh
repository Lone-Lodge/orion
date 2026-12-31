#!/usr/bin/env bash
# Every `define test_` in every orb actually runs.
#
#   bash tools/orb_test.sh
#   ONLY="flat ui" bash tools/orb_test.sh    # these orbs
#   SLICE=2/3 bash tools/orb_test.sh         # the second third of them
#
# `example_check.sh` already runs every `example` line, and that covers the
# one-line claims. It does NOT cover the test functions, and nobody noticed:
# thirty of them sit in eight orbs and not one had ever run in CI. A test that
# is never run is worse than no test, because it reads like a promise.
#
# `orbit test` only runs tests in orbs the PROJECT owns (`[orbs]` with a
# `path:`), not in stdlib orbs it merely uses - so this builds one throwaway
# project per orb that adopts it, which is also what keeps a failure named
# after the orb it came from.
#
# KNOWN_RED is a ratchet, not a mute. A test named there is allowed to fail -
# and is also REQUIRED to fail. The day it starts passing, this gate goes red
# and says to take it off the list. That is the difference between a known bug
# and a bug that quietly came back to life.
set -e
cd "$(dirname "$0")/.."
ORBIT="$PWD/dist/orbit.exe"
[ -x "$ORBIT" ] || ORBIT="$PWD/dist/orbit"

# Tests that cannot pass until a compiler bug is fixed. One per line:
#     <orb>/<test name>
KNOWN_RED=""

work="build/__orbtest"
rm -rf "$work"
mkdir -p "$work"

# One orb, in a folder of its own. What is said of it goes in a file, and the word there
# is of it: red, or the names of known red tests that pass now.
one() {
    local lib="$1" orb n proj rc=0 out broke known
    orb=$(basename "$(dirname "$lib")")
    # One that takes something is a helper of the others, and not run by itself.
    n=$(cat $(orb_files "$(dirname "$lib")") | grep -cE "^(public )?define test_[A-Za-z0-9_]*\(\)")
    proj="$work/$orb"
    mkdir -p "$proj/src"
    printf '[package]\nname = "orbtest_%s"\nversion = "0.0.1"\n\n[orbs]\n%s = "path:../../../%s"\n' "$orb" "$orb" "$(dirname "$lib")" > "$proj/Orbit.toml"
    printf 'use %s\n\ndefine main() -> number:\n    0\n' "$orb" > "$proj/src/main.or"

    out=$( (cd "$proj" && "$ORBIT" test) 2>&1 ) || rc=$?

    # Which test was running when it stopped. `orbit test` prints the name, the
    # failure on the same line, and then stops - so there is at most one.
    broke=$(printf '%s\n' "$out" | grep -E '\.\.\. .*(require failed|panicked)' | sed 's/[[:space:]]*\.\.\..*//' | head -1)

    if [ -n "$broke" ]; then
        if printf '%s\n' "$KNOWN_RED" | grep -qx "$orb/$broke"; then
            # The run stops there, so the tests after it never ran. Say that
            # rather than counting tests that were skipped.
            printf '  %s: %s red as expected\n        the rest of %s was not reached\n' "$orb" "$broke" "$orb"
        else
            printf '  %s: FAIL\n%s\n' "$orb" "$(printf '%s\n' "$out" | grep -E '\.\.\. ' | sed 's/^/    /')"
            touch "$proj.red"
        fi
    elif [ "$rc" != 0 ]; then
        printf '  %s: FAIL, orbit test exited %s\n%s\n' "$orb" "$rc" "$(printf '%s\n' "$out" | tail -8 | sed 's/^/    /')"
        touch "$proj.red"
    elif [ "$(printf '%s\n' "$out" | awk '/^[0-9]+ test\(s\).* passed$/ { n += $1 } END { print n + 0 }')" != "$n" ]; then
        # Green because nothing was asked is not green.
        printf '  %s: FAIL, %s tests are written and orbit test did not run them all\n%s\n' "$orb" "$n" "$(printf '%s\n' "$out" | tail -4 | sed 's/^/    /')"
        touch "$proj.red"
    else
        echo "  $orb: $n ok"
        for known in $KNOWN_RED; do
            case "$known" in "$orb"/*) echo "$known" >> "$proj.revived" ;; esac
        done
    fi
    echo "$n" > "$proj.done"
}
export -f one
export ORBIT KNOWN_RED work

. tools/orb_files.sh
libs=$(for dir in orbs/*/ kits/*/; do
    files="$(orb_files "${dir%/}")"
    [ -z "$files" ] || ! grep -q "^define test_\|^public define test_" $files || echo "${dir}lib.or"
done)
if [ -n "${ONLY:-}" ]; then
    libs=$(for lib in $libs; do case " $ONLY " in (*" $(basename "$(dirname "$lib")") "*) echo "$lib" ;; esac; done)
    [ -n "$libs" ] || { echo "orb tests: none in $ONLY"; exit 0; }
fi
[ -z "${SLICE:-}" ] || libs=$(printf '%s\n' $libs | awk -v at="${SLICE%/*}" -v of="${SLICE#*/}" 'NR % of == at % of')
JOBS=$(getconf _NPROCESSORS_ONLN); [ "$JOBS" -gt 16 ] && JOBS=16
fail=0
printf '%s\n' $libs | xargs -P "$JOBS" -I{} bash -c 'one {}' || fail=1

tested=$(printf '%s\n' $libs | wc -l | tr -d ' ')
total=$(cat "$work"/*.done | awk '{ n += $1 } END { print n + 0 }')
revived=$(cat "$work"/*.revived 2>/dev/null | tr '\n' ' ') || true
[ "$(ls "$work"/*.done | wc -l)" -eq "$tested" ] || { echo "  some orbs were never tested"; fail=1; }
if ls "$work"/*.red > /dev/null 2>&1; then fail=1; fi

rm -rf "$work"
echo

if [ -n "$revived" ]; then
    echo "orb tests: RED - $revived passes now."
    echo "  Good news. Take it out of KNOWN_RED in this file so it stays fixed."
    exit 1
fi
if [ "$fail" != "0" ]; then
    echo "orb tests: RED"
    exit 1
fi
all=$(ls -d orbs/*/ | wc -l | tr -d ' ')
# The second number is the more interesting one, and it is why this line prints
# it: most orbs have no test function at all. They are not untested - every
# `example` line is a claim `example_check.sh` runs - but a test function is
# where the cases an example cannot show go, and 40 orbs have none.
echo "orb tests: $total in $tested orbs ($all exist), 1 known red"
