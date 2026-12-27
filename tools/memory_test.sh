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
(cd "$work" && "$ROOT/dist/orbit.exe" web memory.or --quick) > "$work/build.log" 2>&1 || { echo "  FAIL it does not build"; cat "$work/build.log"; exit 1; }
held() { node tools/speed.js "$work/memory.wasm" --held "$@"; }
fail=0
held set_way,0 || fail=1
held set_way,1 || fail=1
held --laps 48 set_way,2 || fail=1
held set_way,0 set_way,1 set_way,2 || fail=1
# One that does hold on to more and more has to be told of.
held set_way,3 > "$work/hoard.txt" && { echo "  FAIL a game that keeps more and more is not told of"; cat "$work/hoard.txt"; fail=1; }
[ "$fail" = 0 ] && echo "memory: ok"
exit "$fail"
