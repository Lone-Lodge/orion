#!/usr/bin/env bash
# How much a picture of Orion Tech Demo asks of the graphics card at the two places where it costs the most, held against
# tools/places.txt: drawings, triangles and corners, shadows and all. The game is too large for a page, so it is drawn as on a
# computer, by a card made of software where there is no other. A picture is counted and not timed, so it is the same on each card.
#
#   bash tools/places_test.sh            # both
#   bash tools/places_test.sh --write    # the numbers are to be these from now on
#
# It takes ten minutes, so a pull request asks it only when it changes this file or its numbers, and GitHub asks it on dev.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
[ -z "${GITHUB_ACTIONS:-}" ] || [ "$(uname -s)" = Linux ] || { echo "  SKIP Linux asks it"; exit 0; }
work="$ROOT/dist/.places_test"
rm -rf "$work"; mkdir -p "$work"
cp -R games/darkwood "$work/game"; cd "$work/game" || exit 1
"$ROOT/dist/orbit.exe" build darkwood.or > ../build.log 2>&1 || { cat ../build.log; exit 1; }
: > ../now.txt
# One at a time: what the card tells is evened out, and the place before would be in it.
for place in square road; do
    ./build/darkwood_cli.exe still 640 360 ../ "$place" counts > "../$place.log" 2>&1
    if grep -q "no card" "../$place.log"; then echo "  SKIP no graphics card here"; exit 0; fi
    awk -v p="$place" '$1 == p && $2 == "counts" { for (i = 3; i < NF; i += 2) print p, $(i + 1), $i }' "../$place.log" >> ../now.txt
done
[ "$(wc -l < ../now.txt)" -eq 6 ] || { echo "  FAIL it ended before all was counted"; tail -5 ../*.log; exit 1; }
if [ "${1:-}" = --write ]; then
    { echo "# What a picture of Orion Tech Demo asks of the card, written by \`bash tools/places_test.sh --write\`: place, what, how many."; cat ../now.txt; } > "$ROOT/tools/places.txt"
    echo "places: written"
    exit 0
fi
awk '
    /^#/ { next }
    NR == FNR { was[$1 " " $2] = $3; next }
    { key = $1 " " $2; print "  " key ": " $3 ", and it was " was[key] }
    !(key in was) { print "  FAIL " key " is not in tools/places.txt"; bad = 1 }
    key in was && $3 > was[key] * 1.1 { print "  FAIL " key " are more than a tenth more"; bad = 1 }
    key in was && $3 < was[key] * 0.9 { print "  better: bash tools/places_test.sh --write keeps it so" }
    END { if (bad) print "  Mend it, or if it is worth it: bash tools/places_test.sh --write"; exit bad }
' "$ROOT/tools/places.txt" ../now.txt || exit 1
echo "places: ok"
