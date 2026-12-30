#!/usr/bin/env bash
# What each picture of some example games asks of the graphics card, in telephone mode, held
# against tools/speed.txt: a change that gives the card clearly more to do is told here, and
# not by a page that lags. So is what the program does itself, in instructions: the editor, when it is
# open, once made four times the work of the game. See tools/speed.js.
#
#   bash tools/speed_test.sh            # all of them
#   bash tools/speed_test.sh stress     # one
#   bash tools/speed_test.sh --write    # the numbers are to be these from now on
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
work="$ROOT/dist/.speed_test"
command -v node > /dev/null || { echo "  SKIP no node here"; exit 0; }
command -v wasm-ld > /dev/null || { echo "  SKIP no wasm-ld here"; exit 0; }
writes=""
names=""
for word in "$@"; do if [ "$word" = --write ]; then writes=--write; else names="$names $word"; fi; done
names="${names:-apples stress showcase things bramblewick greenhouse template2d template3d}"

# What a template is copied from. Both are named here, so that a change in one runs this.
begins() { case "$1" in template2d) echo templates/2d ;; template3d) echo templates/3d ;; esac; }
export ROOT work
export -f begins
for name in $names; do
    [ -d "tests/speed/$name" ] || [ -d "examples/$name" ] || [ -d "games/$name" ] || [ -n "$(begins "$name")" ] || { echo "  FAIL no example is called $name"; exit 1; }
done
# With the editor in them, as while one works. Quick builds: what is counted is the same, and clang takes most of the time otherwise.
build() {
    rm -rf "${work:?}/$1"
    mkdir -p "$work/$1"
    cp -R "$(ls -d "tests/speed/$1" "examples/$1" "games/$1" $(begins "$1") 2>/dev/null | head -1)"/. "$work/$1"
    if [ -n "$(begins "$1")" ]; then mv "$work/$1/start.or" "$work/$1/$1.or"; fi
    # The game is what is counted, and not the menu that comes before it.
    if [ -f "$work/$1/game.config" ]; then
        grep -v '^ *first = "menu"' "$work/$1/game.config" > "$work/$1/plain" || true
        mv "$work/$1/plain" "$work/$1/game.config"
    fi
    (cd "$work/$1" && "$ROOT/dist/orbit.exe" web "$1.or" --quick --live) > "$work/$1.log" 2>&1 || { echo "  FAIL $1 does not build"; cat "$work/$1.log"; return 1; }
}
check() { build "$1" && node tools/speed.js "$work" "$1"; }
export -f build check
if [ -n "$writes" ]; then
    printf '%s\n' $names | xargs -P 4 -I{} bash -c 'build {}' && node tools/speed.js "$work" $names --write
else
    printf '%s\n' $names | xargs -P 4 -I{} bash -c 'check {}'
fi || exit 1
echo "speed: ok"
