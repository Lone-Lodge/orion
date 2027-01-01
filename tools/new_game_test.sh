#!/usr/bin/env bash
# new_game_test.sh - what `orbit new` makes can be built as it is, for this system and for the web.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
fail=0

# On Windows a folder is held for a moment by a program that has just ended.
away() { local _; for _ in 1 2 3 4 5; do rm -rf "$1" 2>/dev/null && return 0; sleep 1; done; echo "  left behind: $1"; }

# What `orbit new` makes can be built as it is, and without saying which file.
work=$(mktemp -d)
make() {
    local kind="$1" game="game$1"
    cd "$work" && "$ORBIT" new "$game" $kind && cd "$game" && "$ORBIT" build && "$ORBIT" web --quick && [ -f "$game.wasm" ]
}
# All at once: one after another they take ten minutes on GitHub's Windows, where there is no room for a fourth: whole_test builds that one.
kinds="3d 2d"; [ "$(uname -s)" != Linux ] || kinds="3d 2d adventure"
for kind in "" $kinds; do ( make "$kind" > "$work/said$kind.txt" 2>&1 || touch "$work/fell$kind" ) & done
wait
for kind in "" $kinds; do
    [ ! -f "$work/fell$kind" ] || { echo "  FAIL  a new game (${kind:-empty}) is not built"; cat "$work/said$kind.txt"; fail=$((fail + 1)); }
done
# The second new game is the first with another name, and begins without being built. Its own code is what counts once there is some.
# No screen here, so that it ends by itself.
if [ "$(uname -s)" = Linux ]; then
    ( cd "$work" && "$ORBIT" new first && cd first && "$ORBIT" build --live ) > "$work/said.txt" 2>&1 || { echo "  FAIL  a new game is not built to be worked on"; cat "$work/said.txt"; fail=$((fail + 1)); }
    ( cd "$work" && "$ORBIT" new second && cd second && DISPLAY= WAYLAND_DISPLAY= timeout 60 "$ORBIT" run ) > "$work/said.txt" 2>&1 || true
    if [ ! -f "$work/second/build/second_cli.exe" ] || grep -q compiled "$work/said.txt"; then echo "  FAIL  a second new game is built all over again"; cat "$work/said.txt"; fail=$((fail + 1)); fi
    echo 'define wrong() -> number: "text"' >> "$work/second/second.or"
    # The limit is only for one that hangs: a busy machine takes over a minute to read all the orbs.
    if ( cd "$work/second" && DISPLAY= WAYLAND_DISPLAY= timeout 300 "$ORBIT" run ) > "$work/said.txt" 2>&1 || ! grep -q "ERROR at second.or" "$work/said.txt"; then echo "  FAIL  a new game that is changed goes on as it began"; cat "$work/said.txt"; fail=$((fail + 1)); fi
fi
# A new game says of its sounds that they are gone with their line, so it has to stand without them.
sed -i.old '/^use sounds /d' "$work/game3d/game3d.or"
( cd "$work/game3d" && "$ROOT/dist/orion.exe" game3d.or without.ll . "$ROOT/orbs" "$ROOT/kits" "$ROOT/packs" --lib="$ROOT/orbs" ) > "$work/said.txt" 2>&1 || { echo "  FAIL  a new game cannot do without its sounds"; grep ERROR "$work/said.txt"; fail=$((fail + 1)); }
if ( cd "$work" && "$ORBIT" new game 3d > /dev/null 2>&1 ); then echo "  FAIL  a new game was laid over another"; fail=$((fail + 1)); fi
if ( cd "$work" && "$ORBIT" new other 4d > /dev/null 2>&1 ) || [ -d "$work/other" ]; then echo "  FAIL  a game began from what is not there"; fail=$((fail + 1)); fi
away "$work"

[ "$fail" = 0 ] || exit 1
echo "  a new game: ok"
