#!/usr/bin/env bash
# lanes_test.sh - do the loops that can run several items at a time still do it?
# The smoke test shows that the answers are right, and this that the fast copy is there
# (orbs/orion_lanes): without it everything is right and slow.
set -eu
cd "$(dirname "$0")/.."
work=dist/.lanestest; mkdir -p "$work"
test=tests/suite/tests/test_98_loops_in_a_part_of_a_list.or
dist/orion.exe "$test" "$work/lanes.ll" orbs --lib=orbs --quiet
fail=0
for name in add_from shift row_out change near whole; do
    if sed -n "/^define .*@prog__$name(/,/^}/p" "$work/lanes.ll" | grep -q '^for_.*\.lanes:'; then echo "  $name: ok"
    else echo "  $name: FAIL, one item at a time"; fail=1; fi
done
exit $fail
