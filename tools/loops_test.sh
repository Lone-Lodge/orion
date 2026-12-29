#!/usr/bin/env bash
# loops_test.sh - are the loops that ought to be fast still so?
# The smoke tests show that the answers are right, and this that nothing is done twice:
# without it everything is right and slow. It reads what the compiler writes.
set -eu
cd "$(dirname "$0")/.."
work=dist/.loopstest; mkdir -p "$work"
fail=0

compile() { dist/orion.exe "tests/suite/tests/$1.or" "$work/$1.ll" orbs --lib=orbs --quiet; }
body() { sed -n "/^define .*@prog__$2(/,/^}/p" "$work/$1.ll"; }
say() { if [ "$1" = 0 ]; then echo "  $2: ok"; else echo "  $2: FAIL, $3"; fail=1; fi; }

# Several items at a time (orbs/orion_lanes): a copy of the loop that asks nothing.
test=test_98_loops_in_a_part_of_a_list
compile "$test"
for name in add_from shift row_out change near whole; do
    rc=0; body "$test" "$name" | grep -q '^for_.*\.lanes:' || rc=1
    say "$rc" "$name" "one item at a time"
done

# No list is copied (orbs/orion_count): one taken out of another asks who has it, and
# one that a loop went over is let go of where the loop ends.
test=test_96_a_list_taken_out_of_another
compile "$test"
rc=0; body "$test" turn | grep -q 'orion_list_slice' && rc=1
say "$rc" turn "a list that is taken out is copied each time"
rc=0; body "$test" count_on | sed -n '/^fin_.*_end:/,$p' | sed '/orion_own_held/,$d' | grep -q 'store i64 0, ptr %v.*\.o$' || rc=1
say "$rc" count_on "the list of the loop is held to the end of the function"

# The compiler goes through each function for its fractions first and last, and in between only
# those that something new was told to (`num_pass`): 3.0 times each in this game, 3.9 before.
rc=0; dist/orion.exe examples/ten_coins/ten_coins.or "$work/coins.ll" orbs --lib=orbs --reals |
    awk '/^round /{n = $3; all += n; if (!first) first = n; if (n == first) whole++} END {print "  " all " of " first; exit !(first && all < 3.3 * first && whole == 2)}' || rc=1
say "$rc" num_pass "functions are gone through again for nothing"
exit $fail
