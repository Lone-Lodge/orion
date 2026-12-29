#!/usr/bin/env bash
# The tests that the games have in their own files, such as that a castle from every version is opened.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# `orbit test` runs the tests of every file beside the one it is given, so it is asked once for each game: of its `main`,
# or of any file where there is none.
for game in $(cd "$ROOT" && grep -l "^define test_" games/*/*.or | grep -v "/__" | xargs -n1 dirname | sort -u); do
    cd "$ROOT/$game" || exit 1
    file="$(grep -l "^define main(" ./*.or | grep -v "/__" | head -1)"
    [ -n "$file" ] || file="$(grep -l "^define test_" ./*.or | grep -v "/__" | head -1)"
    if ORION_SAVES="$work" "$ROOT/dist/orbit.exe" test "$(basename "$file")" > "$work/out.txt" 2>&1; then echo "  ok    $game ($(grep -c "^test_.* ok$" "$work/out.txt") tests)"
    else echo "  FAIL  $game"; cat "$work/out.txt"; fail=1; fi
done
exit "$fail"
