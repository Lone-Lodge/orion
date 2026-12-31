#!/usr/bin/env bash
# ensure_test.sh - an `ensure` the compiler can prove is not checked when the
# program runs, and one it cannot prove is.
set -u
cd "$(dirname "$0")/.."
OUT="dist/.ensure"; mkdir -p "$OUT"
FILE=tools/fixtures/ensure_proven.or
dist/orion.exe "$FILE" "$OUT/out.ll" --lib=orbs orbs > "$OUT/log" 2>&1 || { cat "$OUT/log"; exit 1; }
got="$(tr -d '\r' < "$OUT/out.ll" | awk '/^define/ { f = $0; sub(/\(.*/, "", f); sub(/.*[^A-Za-z0-9_]/, "", f) } /call i64 @orion_ensure_at/ { print f }' | sed 's/^prog__//')"
[ "$got" = asked_sum ] || { printf 'checked when it runs, and only asked_sum should be:\n%s\n' "$got"; exit 1; }
# In a folder of its own: in the root it would share build/orion_cli.ll with other gates that run now.
cp "$FILE" "$OUT/"
said="$(cd "$OUT" && ../orbit.exe run ensure_proven.or 2>&1 | tr -d '\r' | tail -1)"
[ "$said" = "2 2 7 2 10 13" ] || { echo "wrong answer: $said"; exit 1; }
echo "ensure_test: ok"
