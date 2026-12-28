#!/usr/bin/env bash
# A game that is played for hours has no more memory taken than after a minute, neither in the program nor on the graphics
# card: it walks to and fro in a large scene, is made anew again and again, and has things that change, in a window that
# changes its size. In a page on a card that does nothing (tools/speed.js), so it is the same on every computer. That the
# drivers' own code gives back what it is told to is seen in tools/screen_test.sh.
#
#   bash tools/memory_test.sh
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
work="$ROOT/dist/.memory_test"
command -v node > /dev/null || { echo "  SKIP no node here"; exit 0; }
command -v wasm-ld > /dev/null || { echo "  SKIP no wasm-ld here"; exit 0; }
rm -rf "$work" && mkdir -p "$work" && cp tests/speed/memory/memory.or "$work" || exit 1
(cd "$work" && "$ROOT/dist/orbit.exe" web memory.or --quick --live) > "$work/build.log" 2>&1 || { echo "  FAIL it does not build"; cat "$work/build.log"; exit 1; }
# Each on a core of its own, and what it said is told when all are done.
held() { local out="$1"; shift; node tools/speed.js "$work/memory.wasm" --held "$@" > "$work/$out.txt" 2>&1; echo $? > "$work/$out.rc"; }
held anew set_way,1 &
held changes --laps 48 set_way,2 &
held all set_way,0 set_way,1 set_way,2 &
# Close to five minutes of the game: a walk there and back is no growing, and one that does keep more and more has to be told of,
# both here and by the program itself while it is worked on (runtime/record.c).
held walk --laps 125 set_way,0 &
held card --laps 125 set_way,3 &
held heap --laps 125 set_way,4 &
wait
fail=0
for it in walk anew changes all; do
    cat "$work/$it.txt"
    [ "$(cat "$work/$it.rc")" = 0 ] || fail=1
    grep -q "more and more" "$work/$it.txt" && { echo "  FAIL it is told of memory that does not grow"; fail=1; }
done
for it in card heap; do
    [ "$(cat "$work/$it.rc")" = 1 ] && grep -q "FAIL .* goes on taking memory" "$work/$it.txt" || { echo "  FAIL a game that keeps more and more is not told of ($it)"; cat "$work/$it.txt"; fail=1; }
    grep -q "it says warn memory" "$work/$it.txt" || { echo "  FAIL the program does not say itself that it keeps more and more ($it)"; cat "$work/$it.txt"; fail=1; }
done
[ "$fail" = 0 ] && echo "memory: ok"
exit "$fail"
