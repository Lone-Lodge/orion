#!/usr/bin/env bash
# What leaps in the picture of whole games: the castle Bramblewick, the templates, a wood in the plane and Orion Showcase,
# by day, at dusk and at night, while the eye stands still and while it goes slowly. It counts pixels that leap from one
# picture to the next and straight back, lit windows and edges too, and too many of them is a fault however many they were
# before: a picture that gets a little worse with each change is stopped here. See orbs/profiling.
#
#   bash tools/blinks_test.sh           # all
#   bash tools/blinks_test.sh night     # only the scenes whose name contains a word
#
# What a change touches (`gates.sh --touched`) is asked of the nights and the templates, and the rest on `dev`.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
orbit="$ROOT/dist/orbit.exe"
work="$ROOT/dist/.blinks_test"
# GitHub's Windows has no graphics card at all, so four games are not built there to find that out.
case "$(uname -s)" in MINGW*|MSYS*) [ -z "${GITHUB_ACTIONS:-}" ] || { echo "  SKIP no graphics card here"; exit 0; } ;; esac
rm -rf "$work"
mkdir -p "$work"
want="${1:-}"
# Of a million pixels, this many may leap: where all stands still, and where the eye goes slowly and thin lines go by.
still=100
creeps=600

wanted() { case "$1" in *"$want"*) return 0 ;; esac; return 1; }

# All are built at once, and then looked at: what is small in one row beside the castle, that takes the longest.
builds="" small="" large=""
# The folder it comes from, the program in it, the name it has here, and what it is looked at as and where.
game() {
    local from="$1" program="$2" name="$3"; shift 3
    wanted "$name" || return 0
    cp -R "$from" "$work/$name"
    builds="$builds $name:$program"
    local at
    for at in "$@"; do small="$small $name:$program:$at"; done
}
look() {
    local name program like at
    IFS=: read -r name program like at <<< "$1"
    (cd "$work/$name" && "./build/${program}_cli.exe" flaws "$like" "$at" blinks film > "$work/$name.$like.$at.txt" 2>&1; echo "ended $?" >> "$work/$name.$like.$at.txt")
}

# The template of a game in space when it is dark, with a lamp and a lit window.
game templates/3d start 3d_night late:start
if [ -d "$work/3d_night" ]; then
    sed -i.bak 's/^    sky = .*/    sky = (hour: 22)/' "$work/3d_night/scenes/start.scene"
    cat >> "$work/3d_night/scenes/start.scene" << 'END'

thing night_lamp:
    at = (2.4, 2.2, 2)
    light = (colour: (6, 3.4, 1.4), reach: 9)
thing lit_pane:
    at = (-5.4, 2.2, 1.2)
    form = box((0.1, 0.8, 0.5))
    paint = (1, 0.6, 0.25)
    coat.glow = 3
END
fi
game templates/2d start 2d computer:start
game tests/whole/wood wood wood_night computer:start
castle="night"
# `gates.sh --touched` says what is reached; without it all is asked.
if [ -z "${REACHED+x}" ]; then
    castle="night dusk day snow"
    game templates/3d start 3d computer:start late:start
    game examples/showcase showcase showcase late:room2 late:1.4
fi
for name in $castle; do
    wanted "castle_$name" || continue
    [ -d "$work/castle" ] || { cp -R games/bramblewick "$work/castle"; builds="$builds castle:bramblewick"; }
    large="$large castle:bramblewick:late:$name"
done

for one in $builds; do
    (cd "$work/${one%%:*}" && "$orbit" build "${one#*:}.or" > build.log 2>&1 || touch failed) &
done
wait
for one in $builds; do [ ! -e "$work/${one%%:*}/failed" ] || { cat "$work/${one%%:*}/build.log"; exit 1; }; done
(for one in $small; do look "$one"; done) &
for one in $large; do look "$one"; done
wait

if grep -q "SKIP" "$work"/*.txt; then echo "  SKIP no graphics card here"; exit 0; fi
bad=0
for told in "$work"/*.txt; do
    grep -q '^ended 0$' "$told" && [ "$(grep -c ' blinks ' "$told")" = 2 ] || { echo "  FAIL $(basename "$told" .txt) ended before all was seen"; tail -5 "$told"; bad=1; continue; }
    awk -F ' [|] ' -v name="$(basename "$told" .txt)" -v still=$still -v creeps=$creeps '/ blinks / {
        split($4, last, " "); most = $3 == "still" ? still : creeps
        print "  " (last[2] > most ? "FAIL " : "") name " " $3 ": " last[2] " of a million leap, " most " may"
        if (last[2] > most) bad = 1
    } END { exit bad }' "$told" || bad=1
done
[ "$bad" = 0 ] || { echo "  the pictures lie in dist/.blinks_test/*/build/flaws; what it comes from: orbit run <game> -- flaws"; exit 1; }
echo "blinks: ok"
