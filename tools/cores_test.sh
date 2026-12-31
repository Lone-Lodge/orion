#!/usr/bin/env bash
# cores_test.sh - is the program the same whether one core wrote it or all of them?
# The passes of the compiler go through many functions at a time (`at_once` in orbs/orion_ir). What one notes and
# another reads must be as if they had gone one by one, or a game would be another one each time it is built.
set -eu
cd "$(dirname "$0")/.."
work=dist/.corestest; mkdir -p "$work"
fail=0
same() { if cmp -s "$2" "$3"; then echo "  $1: ok"; else echo "  $1: FAIL, all cores wrote something else than one did"; diff "$2" "$3" | head -6 | cut -c1-200; fail=1; fi; }

# Rules and values of a real program. Three times, since it is chance who comes first.
game=tests/suite/tests/test_42_named_value_tells_its_own_place.or
dist/orion.exe "$game" "$work/one.ll" orbs --lib=orbs --quiet --alone
for turn in 1 2 3; do
    dist/orion.exe "$game" "$work/all.ll" orbs --lib=orbs --turns > "$work/turns.txt"
    same "a program, turn $turn" "$work/one.ll" "$work/all.ll"
done

# A machine with one core has nothing to share.
if [ "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 2)" -gt 1 ]; then
    if grep -q 'turns again' "$work/turns.txt"; then echo "  all cores: ok"; else echo "  all cores: FAIL, the passes went on one"; fail=1; fi
fi

# What is wrong is told once, in the order it stands.
{
    echo 'define main():'
    for i in 1 2 3 4 5 6 7 8 9; do echo "    print_line(wrong$i() as text)"; done
    for i in 1 2 3 4 5 6 7 8 9; do printf 'define wrong%s() -> number:\n    edit x = %s\n    x = "%s"\n    x\n' "$i" "$i" "$i"; done
} > "$work/wrong.or"
for how in one all; do
    flag=""; [ "$how" = all ] || flag=--alone
    ! dist/orion.exe "$work/wrong.or" "$work/$how.ll" orbs --lib=orbs --quiet $flag > "$work/$how.txt" 2>&1 || { echo "  mistakes: FAIL, it compiles"; fail=1; }
done
same mistakes "$work/one.txt" "$work/all.txt"
[ "$(grep -c 'ERROR' "$work/all.txt")" -ge 9 ] || { echo "  mistakes: FAIL, not all are told"; cat "$work/all.txt"; fail=1; }
exit $fail
