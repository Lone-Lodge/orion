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
for step in "$WORK"/*/; do
    cp examples/first/lantern.glb examples/first/chime.wav "$step"
    # Compiled, not linked: what clang does with a program is for other gates.
    if (cd "$step" && "$ROOT/dist/orion.exe" lyktorna.or out.ll "$ROOT/orbs" > build.log 2>&1); then
        echo "  step $(basename "$step"): ok"
    else
        echo "  step $(basename "$step"): FAIL"; tail -8 "$step/build.log"; fail=1
    fi
done
exit "$fail"
