#!/usr/bin/env bash
# whole_test.sh - games that have no `main` run their own tests, without a window: the examples, and one that has a little of
# all that the orbs bring by a line of `use`.
#
#   bash tools/whole_test.sh            # all of them
#   bash tools/whole_test.sh yard       # this one
#   SLICE=2/3 bash tools/whole_test.sh  # the second third of them, as GitHub does it
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export ROOT WORK="$ROOT/dist/.whole_test${SLICE:+_${SLICE%/*}}"
rm -rf "$WORK"; mkdir -p "$WORK"
# A test that leads somebody through a whole game takes 12 s by itself, and over a minute where much else is tested beside it.
export ORION_TEST_QUIET="${ORION_TEST_QUIET:-240}"
games="tests/whole/yard tests/whole/hill tests/whole/course tests/whole/wood tests/whole/room examples/ten_coins examples/greenhouse examples/showcase templates/3d templates/adventure tests/whole/given"

try() {
    local name="$(basename "$1")"
    cp -R "$1" "$WORK/$name" && cd "$WORK/$name" && rm -rf build
    # The template's own files, but for the one that it begins with.
    if [ "$name" = course ]; then cp -R "$ROOT/templates/2d/." . && mv start.or began.or.txt && rm -f Orbit.toml && cp "$ROOT/$1/Orbit.toml" .; fi
    # All that the ring of the editor can bring into a game, in one game, so that no two of them are in each other's way.
    if [ "$name" = given ]; then
        cp -R "$ROOT/templates/3d/." .
        # Asked anew each time: one may bring what another has, as a quest brings somebody to talk to.
        local last="" starter; while starter="$("$ROOT/dist/orbit.exe" __give start.or | tr -d '\r' | head -1)"; [ -n "$starter" ]; do
            [ "$starter" != "$last" ] || { echo "  given: $starter is offered though it was given"; return 1; }
            last="$starter"; "$ROOT/dist/orbit.exe" __give start.or "$starter" || return 1
        done
        cat more.scene >> scenes/start.scene
    fi
    # A template is called `start`, and what is asked of it is not in the game that people get.
    local main="$name"; if [ -f start.or ]; then main=start; if [ -f "$ROOT/tests/whole/$name.txt" ]; then cat "$ROOT/tests/whole/$name.txt" >> start.or; fi; fi
    if "$ROOT/dist/orbit.exe" test "$main.or" > "$WORK/$name.log" 2>&1; then echo "  $name: $(tail -1 "$WORK/$name.log")"
    else echo "  $name: FAIL"; tail -12 "$WORK/$name.log"; return 1; fi
}
export -f try
at="${SLICE:-1/1}"
# Two at a time: each takes some gigabytes while it is built.
for game in $games; do case " ${*:-$game} " in *" $(basename "$game") "*|*" $game "*) echo "$game" ;; esac; done | awk -v at="${at%/*}" -v of="${at#*/}" 'NR % of == at % of' | xargs -P 2 -I {} bash -c 'try "$1"' _ {}
