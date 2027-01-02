#!/usr/bin/env bash
# A number in a program's own code is another while it runs, when its editor says so: a fraction, a whole number made one, one behind a
# minus, and one in the system of a game. A whole number that stays whole does not change, and a program that is only built knows none of it.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work" || exit 1
cat > pace.or <<'O'
external define live_number_set(place: i64, now: f64) -> i64

define pace(y: f64) -> f64: if y < -9 then 0.5 else y * 2  # 7
define third(xs: list of f64) -> f64: xs[2]

# The line, and which number on it from the right, as `number_place` in orbs/editor.
define tell(line: number, nth: number, now: f64):
    _ = live_number_set(text_hash("pace.or") * 4294967296 + line * 4096 + nth, now)

define main() -> number:
    edit said = "{pace(-10)} {pace(3)}"
    tell(3, 3, 11)
    tell(3, 2, 0.75)
    tell(3, 1, 4)
    tell(4, 1, 0)
    print_line("{said} | {pace(-10)} {pace(-12)} {pace(3)} {third([1.5, 2.5, 3.5])}")
    0
O
fail=0
say() { if [ "$2" = "$3" ]; then echo "  ok  $1"; else echo "  RED $1: '$2' and not '$3'"; fail=1; fi; }
made=$("$ROOT/dist/orion.exe" pace.or pace.ll --live-numbers "$ROOT/orbs") || { echo "$made"; exit 1; }
grep -q "call double @orion_live_number" pace.ll && say "numbers have their places" yes yes || say "numbers have their places" no yes
"$ROOT/dist/orbit.exe" build pace.or --live > said 2>&1 || { cat said; exit 1; }
say "they are what the program was told" "$("$(ls ./pace ./pace.exe 2>/dev/null | head -1)" | tr -d '\r')" "0.5 6 | -40 0.75 12 3.5"
"$ROOT/dist/orbit.exe" build pace.or > said 2>&1 || { cat said; exit 1; }
say "without an editor they are as written" "$("$(ls ./pace ./pace.exe 2>/dev/null | head -1)" | tr -d '\r')" "0.5 6 | 0.5 0.5 6 3.5"
exit $fail
