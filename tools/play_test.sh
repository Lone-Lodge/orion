#!/usr/bin/env bash
# The games are played for some minutes each by somebody who presses this and that without a thought, on a telephone and on
# a computer, and are then left alone. One that stops is told of with the picture it stopped at and what was pressed before,
# and so is one that goes on taking memory when nobody does anything. `By hand` once stopped for everybody after half a
# minute though every test was green: no test had looked at a game for that long.
#
#   bash tools/play_test.sh                          # all of them, always the same way
#   bash tools/play_test.sh bramblewick              # one
#   SEED=7 PICTURES=20000 bash tools/play_test.sh    # another way, and longer: .github/workflows/hunt.yml does it each night
#
# The page's own program is what is played, on a card that does nothing (tools/speed.js), so it goes the same way on
# every system, and GitHub asks it on Linux alone.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
[ -z "${GITHUB_ACTIONS:-}" ] || [ "$(uname -s)" = Linux ] || { echo "  SKIP Linux asks it"; exit 0; }
command -v node > /dev/null || { echo "  SKIP no node here"; exit 0; }
command -v wasm-ld > /dev/null || { echo "  SKIP no wasm-ld here"; exit 0; }
work="$ROOT/dist/.play_test"
export ROOT work SEED="${SEED:-1}" PICTURES="${PICTURES:-3000}"
names="${*:-bramblewick showcase greenhouse ten_coins lyktorna errand start}"
rm -rf "$work"; mkdir -p "$work"

# What is handed to others is played on a telephone, and what one works in, with the editor in it, on a computer. That one
# keeps the last minutes of the game to go back to, so what it takes when it is left alone says nothing.
build() {
    local from="$(ls -d "tests/speed/$1" "tests/gameplay/$1" "games/$1" "examples/$1" 2>/dev/null | head -1)"
    [ "$1" != lyktorna ] || from=examples/first
    # What `orbit new` gives, and there it is the editor that is used without a thought.
    [ "$1" != start ] || from=templates/3d
    [ "$1" != brittle ] || from="$work/brittle"
    mkdir -p "$work/$2" && cp -R "$from" "$work/$2/$1"
    (cd "$work/$2/$1" && "$ROOT/dist/orbit.exe" web "$1.or" --quick ${3:-}) > "$work/$2/$1.log" 2>&1 || { echo "  FAIL $1 does not build"; cat "$work/$2/$1.log"; return 1; }
}
play() {
    local how="--rest 900"
    [ "$2" = telephone ] || how="--rest 0 --computer"
    [ "$1" != start ] || [ "$2" = telephone ] || how="--rest 0 --edits"
    node tools/speed.js "$work/$2/$1/$1.wasm" --play --pictures "$PICTURES" --seed "$SEED" $how
}
export -f build play
cores="$(getconf _NPROCESSORS_ONLN)"
# One that stops after a while, to see that it is told of.
mkdir "$work/brittle" && cat > "$work/brittle/brittle.or" << 'END'
use gpu
define begin(_s: Screen) -> number: 0
define frame(turn: number, _s: Screen) -> number:
    background(vec4(0, 0, 0, 1))
    require turn < 200
    turn + 1
define main(): show("Brittle", 64, 48, begin, frame)
END
for name in $names; do echo "$name computer --live"; echo "$name telephone"; done | (cat; echo "brittle telephone") | xargs -P "$cores" -L 1 bash -c 'build "$@"' _ || exit 1
for name in $names; do echo "$name computer"; echo "$name telephone"; done | xargs -P "$cores" -L 1 bash -c 'play "$@"' _ || exit 1
PICTURES=300 play brittle telephone > "$work/brittle.txt" 2>&1
grep -q "FAIL brittle stopped at picture 20[0-9] " "$work/brittle.txt" || { echo "  FAIL a game that stops is not told of"; cat "$work/brittle.txt"; exit 1; }
echo "play: ok"
