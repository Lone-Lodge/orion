#!/usr/bin/env bash
# gates.sh - every gate, the same ones here and in CI.
#
#   bash tools/gates.sh                 # all of them
#   bash tools/gates.sh negative lsp    # only gates whose name contains a word
#   JOBS=2 bash tools/gates.sh          # fewer at a time
#   PART=2/4 bash tools/gates.sh        # the second of four shares, as CI does it
#
# A tools/*_test.sh or *_check.sh is a gate by being there: a list kept by hand
# forgets. The few that are named otherwise are added below.
# Needs dist/orion.exe and dist/orbit.exe: bash tools/bootstrap.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
[ -x dist/orion.exe ] && [ -x dist/orbit.exe ] || { echo "build first: bash tools/bootstrap.sh"; exit 1; }
export LOGS="$ROOT/dist/.gates"
mkdir -p "$LOGS"

GATES="demos_smoke test_workspace wasm_conformance orb_shapes"
for f in tools/*_test.sh tools/*_check.sh; do GATES="$GATES $(basename "$f" .sh)"; done
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) ;;
    *) GATES="${GATES/ setup_test/}" ;;   # the setup exe is Windows only
esac

# A gate, or a slice of one: wasm_conformance:2of3.
run_gate() {
    local gate="$1" arg="" t=$SECONDS rc
    [ "$gate" = orb_shapes ] && arg=--check
    case "$gate" in *:*) export SLICE="${gate#*:}"; SLICE="${SLICE/of//}" ;; esac
    gate="${gate/:/_}"
    bash "tools/${1%%:*}.sh" $arg > "$LOGS/$gate.log" 2>&1; rc=$?
    if [ "$rc" = 0 ]; then
        printf '  ok    %-22s %4ds%s\n' "$gate" $((SECONDS - t)) "$(sed -n -e 's/^.*\(SKIP.*\)/  \1/p' -e 's/^skip  /  skip /p' "$LOGS/$gate.log" | head -1)"
    else
        printf '  FAIL  %-22s %4ds\n%s\n' "$gate" $((SECONDS - t)) "$(tail -15 "$LOGS/$gate.log" | sed 's/^/        /')"
        return 1
    fi
}
export -f run_gate

wanted() {
    [ "$#" = 1 ] && return 0
    local gate="$1" word; shift
    for word in "$@"; do case "$gate" in *"$word"*) return 0 ;; esac; done
    return 1
}

# Shares of about the same weight: each gate, the heaviest first, goes to the share that has
# least so far. The weights are seconds on GitHub's Windows, more or less; a gate that is not
# named here weighs 15. A wrong weight makes a share slow, and nothing is ever left out.
weight() {
    case "$1" in
        wasm_conformance:*) echo 250 ;; orb_test) echo 300 ;; value_check) echo 180 ;;
        example_check) echo 200 ;; speed_test) echo 120 ;; test) echo 100 ;;
        # Linux on GitHub draws all of it, with a graphics card made of software.
        screen_test) [ "$(uname -s)" = Linux ] && echo 450 || echo 120 ;;
        count_test) [ "$(uname -s)" = Linux ] && echo 300 || echo 100 ;;
        flaws_test) [ "$(uname -s)" = Linux ] && echo 200 || echo 60 ;;
        bridge_test|memory_test) echo 45 ;; first_game_test|orb_shapes|negative_test|combo_test|lsp_test|wire_test) echo 30 ;;
        *) echo 15 ;;
    esac
}
share() {
    local gate i best at="${PART%/*}" of="${PART#*/}" loads=()
    for ((i = 0; i < of; i++)); do loads[i]=0; done
    for gate in test ${GATES/wasm_conformance/wasm_conformance:1of3 wasm_conformance:2of3 wasm_conformance:3of3}; do echo "$(weight "$gate") $gate"; done | sort -k1,1rn -k2 | {
        while read -r w gate; do
            best=0
            for ((i = 1; i < of; i++)); do [ "${loads[i]}" -lt "${loads[best]}" ] && best=$i; done
            loads[best]=$((loads[best] + w))
            [ "$best" != $((at - 1)) ] || echo "$gate"
        done
    }
}
first=test
if [ -n "${PART:-}" ]; then
    case "$PART" in [1-9]/[1-9]) [ "${PART%/*}" -le "${PART#*/}" ] ;; *) false ;; esac || { echo "PART is a number of shares, as 2/4, not $PART"; exit 1; }
    GATES="$(share)"
    case "$(echo $GATES) " in "test "*|*" test "*) ;; *) first="" ;; esac
    GATES="$(echo "$GATES" | grep -vx test)"
fi

picked=""
for gate in $GATES; do wanted "$gate" "$@" && picked="$picked $gate"; done
[ -n "$picked" ] || wanted "$first" "$@" || { echo "no gate matches: $*"; exit 1; }

# What every program is linked with is built once, before several gates ask for it at a time.
warm="$ROOT/dist/.warm"
mkdir -p "$warm"
cat > "$warm/warm.or" << 'END'
define begin(_s: Screen) -> Speakers: new_speakers()
define frame(s: Speakers, _screen: Screen) -> Speakers:
    edit now = s
    speak(edit now)
    now
define main(): show("warm", 320, 200, begin, frame)
END
for how in build web; do (cd "$warm" && "$ROOT/dist/orbit.exe" "$how" warm.or > "$LOGS/warm_$how.log" 2>&1); done

fail=0
# These take every core, so they go first and alone: what is timed would fail beside them.
[ -n "$first" ] && wanted test "$@" && picked="test $picked"
rest=""
for gate in $picked; do
    case "$gate" in
        test|wasm_conformance*|orb_test|screen_test|value_check|count_test|example_check|speed_test) run_gate "$gate" || fail=1 ;;
        *) rest="$rest $gate" ;;
    esac
done
picked="$rest"
case "$picked" in *lsp_test*) bash tools/build_lsp.sh > "$LOGS/build_lsp.log" 2>&1 || { echo "  FAIL  build_lsp, see $LOGS/build_lsp.log"; fail=1; } ;; esac

# Some of these are parallel inside; a few at a time is what keeps timings honest.
JOBS="${JOBS:-$(( $(getconf _NPROCESSORS_ONLN) / 2 ))}"
[ "$JOBS" -gt 5 ] && JOBS=5; [ "$JOBS" -lt 1 ] && JOBS=1
[ -z "$picked" ] || printf '%s\n' $picked | xargs -P "$JOBS" -I{} bash -c 'run_gate {}' || fail=1

echo
if [ "$fail" = 0 ]; then echo "  gates: green"; else echo "  gates: RED, full logs in dist/.gates/"; fi
exit "$fail"
