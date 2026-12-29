#!/usr/bin/env bash
# The tests that the games have in their own files, such as that a castle from every version is opened.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for file in $(cd "$ROOT" && grep -l "^define test_" games/*/*.or); do
    # A game without a `main` runs the tests of all its files at once, in the game as it is.
    game="$ROOT/$(dirname "$file")/$(basename "$(dirname "$file")").or"
    grep -q "^define main" "$game" || [ "$ROOT/$file" = "$game" ] || continue
    cd "$ROOT/$(dirname "$file")" || exit 1
    if ORION_SAVES="$work" "$ROOT/dist/orbit.exe" test "$(basename "$file")" > "$work/out.txt" 2>&1; then echo "  ok    $file"
    else echo "  FAIL  $file"; cat "$work/out.txt"; fail=1; fi
done
exit "$fail"
