#!/usr/bin/env bash
# What flickers and trails at two stands of Orion Showcase, held against tools/flaws.txt: a change that makes the
# picture clearly less steady is told here, and not by the one who plays. See orbs/flaws.
#
#   bash tools/flaws_test.sh            # both
#   bash tools/flaws_test.sh --write    # the numbers are to be these from now on
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
work="$ROOT/dist/.flaws_test"
rm -rf "$work"
mkdir -p "$work"
cp -R examples/showcase/. "$work"
cd "$work"
"$ROOT/dist/orbit.exe" build showcase.or > build.log 2>&1 || { cat build.log; exit 1; }
# One where shadows go and one where the light between the walls does. Not 1.4: the software card of LLVM 22 draws
# black squares in moss and snow there. That a changed material leaves the rest alone is tests/screen/flaws.or.
./build/showcase_cli.exe flaws 2.1 computer measure > one.txt 2>&1 &
./build/showcase_cli.exe flaws 2.3 telephone measure > two.txt 2>&1 &
wait
if grep -q SKIP one.txt two.txt; then echo "  SKIP no graphics card here"; exit 0; fi
# place and move, then flicker, its mean, and trail or shimmer
awk -F ' [|] ' '/ flicker / && / mean / {
    split($4, flicker, " "); split($5, last, " ")
    mean = $4; sub(/.* mean /, "", mean)
    at = $1 " " $2 " " $3 " "
    print at "flicker " flicker[2]; print at "mean " mean; print at last[1] " " last[2]
}' one.txt two.txt > now.txt
[ "$(wc -l < now.txt)" -eq 24 ] || { echo "  FAIL it ended before all was seen"; cat one.txt two.txt; exit 1; }
if [ "${1:-}" = --write ]; then
    { echo "# How steady the picture is, written by \`bash tools/flaws_test.sh --write\`: machine, stand, what moves, what, how much of 255."; cat now.txt; } > "$ROOT/tools/flaws.txt"
    echo "flaws: written"
    exit 0
fi
# Another processor draws a little otherwise, so less than a quarter more, and less than what is seen, is nothing.
awk '
    /^#/ { next }
    { key = $1 " " $2 " " $3 " " $4 }
    NR == FNR { was[key] = $5; next }
    {
        least = $4 == "mean" ? 0.1 : $4 == "flicker" ? 0.5 : 3
        if (!(key in was)) { print "  FAIL " key " is not in tools/flaws.txt"; bad = 1 }
        else if ($5 > was[key] * 1.25 + least) { print "  FAIL " key ": " $5 ", was " was[key]; bad = 1 }
    }
    END { if (bad) print "  what it comes from: orbit run examples/showcase/showcase.or -- flaws <stand>"; exit bad }
' "$ROOT/tools/flaws.txt" now.txt || { cat one.txt two.txt; exit 1; }
echo "flaws: ok"
