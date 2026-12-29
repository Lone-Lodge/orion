#!/usr/bin/env bash
# first_game_test.sh - the game in docs/FIRST_GAME.sv.md compiles after every step, as its
# reader does it, and what is in examples/first is what the guide ends with.
#
#   bash tools/first_game_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
WORK="$ROOT/dist/.first_game"
rm -rf "$WORK"; mkdir -p "$WORK"
python tools/first_game.py --check || exit 1
python tools/first_game.py --steps "$WORK" || exit 1

# The compiler recurses deep, see docs_check.sh.
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac

fail=0
# Compiled, not linked: what clang does with a program is for other gates. Two at a time, as each takes a gigabyte or so.
try_step() {
    cp -R examples/first/models examples/first/chime.wav "$1"
    if (cd "$1" && "$ROOT/dist/orion.exe" lyktorna.or out.ll "$ROOT/orbs" > build.log 2>&1); then
        echo "  step $(basename "$1"): ok"
    else
        echo "  step $(basename "$1"): FAIL"; tail -8 "$1/build.log"; return 1
    fi
}
export -f try_step; export ROOT
printf '%s\n' "$WORK"/*/ | xargs -P 2 -I {} bash -c 'try_step "$1"' _ {} || fail=1
# The small game beside it: one round is won and one lost, without a window.
mkdir -p "$WORK/ten_coins" && cp -R examples/ten_coins/ten_coins.or examples/ten_coins/Orbit.toml examples/ten_coins/scenes "$WORK/ten_coins"
if (cd "$WORK/ten_coins" && "$ROOT/dist/orbit.exe" test ten_coins.or) > "$WORK/ten_coins.log" 2>&1; then echo "  ten_coins: ok"
else echo "  ten_coins: FAIL"; tail -8 "$WORK/ten_coins.log"; fail=1; fi
exit "$fail"
