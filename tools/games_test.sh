#!/usr/bin/env bash
# The tests that the games have in their own files, such as that a castle from every version is opened.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for game in $(cd "$ROOT" && grep -l "^define test_" games/*/*.or | grep -v "/__" | xargs -n1 dirname | sort -u); do
    cd "$ROOT/$game" || exit 1
    if ORION_SAVES="$work" "$ROOT/dist/orbit.exe" test > "$work/out.txt" 2>&1; then echo "  ok    $game: $(cat "$work/out.txt")"
    else echo "  FAIL  $game"; cat "$work/out.txt"; fail=1; fi
done
exit "$fail"
