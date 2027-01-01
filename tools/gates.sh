#!/usr/bin/env bash
# gates.sh - every gate, the same ones here and in CI.
#
#   bash tools/gates.sh                 # all of them
#   bash tools/gates.sh negative lsp    # only gates whose name contains a word
#   JOBS=2 bash tools/gates.sh          # fewer at a time
#   PART=2/4 bash tools/gates.sh        # the second of four shares, as CI does it
#   GATE_LIMIT=60 bash tools/gates.sh stay   # a minute for each, and then it is cut off and named (0: no limit)
#   bash tools/gates.sh --touched       # what the changes since origin/dev touch and reach
#
# --touched is for the work itself and for a pull request: every small gate, the claims and
# tests of the orbs that were changed, and the compiler's yes to all that is built with them
# (tools/touched.sh says what that is). Is it only games that the change can reach, the small
# gates that build no game are left out too. The rest is asked on `dev`, after the merge.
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

GATES="demos_smoke test_workspace wasm_conformance"
for f in tools/*_test.sh tools/*_check.sh; do GATES="$GATES $(basename "$f" .sh)"; done
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) ;;
    *) GATES="${GATES/ setup_test/}" ;;   # the setup exe is Windows only
esac

# What changed, and with it which of the slow gates have something to say about it.
touched="" slices="wasm_conformance screen_test orb_test whole_test" slow="$GATES"
if [ "${1:-}" = --touched ]; then
    touched="$ROOT/dist/.gates/touched.txt"
    bash tools/touched.sh ${2:-} > "$touched" || exit 1
    set --
    export ONLY REACHED
    ONLY="$(sed -n 's/^orb //p' "$touched" | tr '\n' ' ')"
    REACHED="$(sed -n 's/^reached //p' "$touched" | tr '\n' ' ')"
    files="$(sed -n 's/^file //p' "$touched")"
    # Those that take minutes. One that names a changed file, or is one, is asked all the same.
    about() {
        local named="tools/$1.sh $(grep -v '^#' "tools/$1.sh" | grep -oE '(tests|examples|templates|tools)/[a-z0-9_/]+(\.[a-z]+)?' | grep -vE '^(tests|tests/suite|tests/suite/.*|tests/screen/|examples|templates|tools)/?$|^tools/(bootstrap|build_orbit|test|gates)\.sh$' | sort -u)" name
        for name in $named; do case "
$files" in *"
$name"*) return 0 ;; esac; done
        case " $ONLY" in *" ${1%_test} "*) return 0 ;; esac
        return 1
    }
    # Whether an orb was changed that says how things look. Most of what flickered came with one of these.
    draws() {
        local name
        for name in render gpu shader terrain weather sky foliage water flat flaws engine; do
            case " $ONLY" in *" $name "*) return 0 ;; esac
        done
        case "$files" in *games/bramblewick/*) return 0 ;; esac
        return 1
    }
    # What a gate builds is in tests/, or is a program in the gate itself that says `use`.
    builds_reached() {
        local word
        for word in $(grep -oE 'use [a-z_]+|tests/[a-z_/]+' "tools/$1.sh" | sed 's/^use //' | sort -u); do
            case "$word" in
                tests/) ;;
                tests/*) grep -qE "^(reached|within|file) $word" "$touched" && return 0 ;;
                *) grep -qxE "(reached|within) (orbs|kits|packs)/$word/[^/]+\.or" "$touched" && return 0 ;;
            esac
        done
        return 1
    }
    games=yes; ! grep -qxE 'base|compiler' "$touched" || games=""
    ! printf '%s\n' $files | grep -qE '^(tools|runtime|\.github)/' || games=""
    compiler=""; grep -qx compiler "$touched" && compiler=yes
    export COMPILER="$compiler"
    slow=""
    for gate in test $GATES; do
        case "$gate" in
            test) [ -n "$compiler" ] || case "$files" in *tests/suite/*) ;; *) continue ;; esac ;;
            wasm_conformance) [ -n "$compiler" ] || about "$gate" || continue ;;
            orb_test) [ -n "${ONLY// /}" ] || about "$gate" || continue ;;
            screen_test)
                export SCREENS=""
                about "$gate" || { SCREENS="$(echo $(bash tools/screen_test.sh --about $ONLY $files))"; [ -n "$SCREENS" ] || continue
                    # A few are one gate. Many take a quarter of an hour on Linux, and are cut as all are.
                    [ "$(echo $SCREENS | wc -w)" -gt 6 ] || slices="${slices/ screen_test/}"; } ;;
            # They look at whole games, so what they see comes from all that draws.
            flaws_test|blinks_test) about "$gate" || draws || continue ;;
            value_check|count_test|speed_test|places_test|play_test|project_test|new_game_test|first_game_test|bridge_test) about "$gate" || continue ;;
            docs_check|orb_form_test|shared_names_test) ;;
            *) [ -z "$games" ] || about "$gate" || builds_reached "$gate" || continue ;;
        esac
        slow="$slow $gate"
    done
    # The tests of a few orbs are one gate. Those of all of them take a quarter of an hour, and are cut.
    [ -z "${ONLY// /}" ] || [ "$(echo $ONLY | wc -w)" -gt 40 ] || slices="${slices/ orb_test/}"
    [ -z "${REACHED// /}" ] || { slow="$slow reached"; slices="$slices reached"; }
    echo "  changed: $(echo $files | wc -w) files, orbs: ${ONLY:-none}${compiler:+ and the compiler}; reached: $(echo $REACHED | wc -w)"
fi
case " $slow " in *" test "*) first=test ;; *) [ -n "$touched" ] && first="" || first=test ;; esac
GATES="${slow/ test / }"
case "$GATES" in "test "*) GATES="${GATES#test }" ;; esac

# One that hangs is cut off and named, before the machine it is on is taken away and its log with
# it. The slowest takes 11 minutes on GitHub. A Mac has no `timeout`, and no limit then.
[ -n "$touched" ] && export GATE_LIMIT="${GATE_LIMIT:-600}" || export GATE_LIMIT="${GATE_LIMIT:-1200}"
cut_off=""; command -v timeout > /dev/null && timeout --version 2>/dev/null | grep -q GNU && cut_off="timeout -k 10 $GATE_LIMIT"
export cut_off

# A gate, or a slice of one: wasm_conformance:2of3.
run_gate() {
    local gate="$1" arg="" t=$SECONDS rc
    local -x SLICE="${SLICE:-}"  # its own, or the gate that runs after a slice would take the same slice
    case "$gate" in *:*) SLICE="${gate#*:}"; SLICE="${SLICE/of//}" ;; esac
    gate="${gate/:/_}"
    $cut_off bash "tools/${1%%:*}.sh" $arg > "$LOGS/$gate.log" 2>&1; rc=$?
    if [ "$rc" = 0 ]; then
        printf '  ok    %-22s %4ds%s\n' "$gate" $((SECONDS - t)) "$(sed -n -e 's/^.*\(SKIP.*\)/  \1/p' -e 's/^skip  /  skip /p' "$LOGS/$gate.log" | head -1)"
    else
        # 124, or 137 when it had to be killed.
        [ -z "$cut_off" ] || [ "$GATE_LIMIT" = 0 ] || [ $((SECONDS - t)) -lt "$GATE_LIMIT" ] || echo "HANGS: cut off after $GATE_LIMIT s. The lines above are the last it said." >> "$LOGS/$gate.log"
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
    # On GitHub's Linux, as they stood on 1 January 2027. What is not here weighs there what it does on Windows.
    [ "$(uname -s)" != Linux ] || [ -z "$touched" ] || case "$1" in
        play_test) echo 660; return ;; screen_test:2of5) echo 620; return ;; screen_test:3of5) echo 510; return ;; screen_test:*) echo 210; return ;;
        blinks_test) echo 820; return ;; flaws_test) echo 320; return ;; old_saves_test|speed_test) echo 190; return ;; learn_test) echo 175; return ;;
        fault_test|fmt_test|bridge_test|project_identity_test|negative_test) echo 145; return ;; gameplay_test|combo_test) echo 110; return ;;
        test) echo 200; return ;; orb_test:*|memory_test|phone_test|ui_files_test) echo 60; return ;;
    esac
    case "$1" in
        reached:*) echo $((10 + $(echo $REACHED | wc -w) / 3)) ;;
        orb_test:*) echo 330 ;;
        orb_test) [ -n "$touched" ] && echo 150 || echo 400 ;;
        wasm_conformance:*) [ -n "$touched" ] && echo 100 || echo 250 ;; value_check) echo 180 ;;
        speed_test) [ "$(uname -s)" = Linux ] && echo 250 || echo 230 ;; test) echo 100 ;; fuzz_test) echo 40 ;;
        places_test) [ "$(uname -s)" = Linux ] && echo 700 || echo 1 ;;
        play_test) [ "$(uname -s)" = Linux ] && echo 420 || echo 1 ;;
        # Linux on GitHub draws all of it, with a graphics card made of software.
        screen_test) [ "$(uname -s)" = Linux ] && echo 300 || echo 60 ;;
        screen_test:*) [ "$(uname -s)" = Linux ] && echo 320 || echo 50 ;;
        count_test) [ "$(uname -s)" = Linux ] && echo 300 || echo 100 ;;
        blinks_test) [ "$(uname -s)" != Linux ] && echo 1 || { [ -n "$touched" ] && echo 950 || echo 1400; } ;;
        flaws_test) [ "$(uname -s)" = Linux ] && echo 260 || echo 60 ;;
        project_test) echo 150 ;; new_game_test) echo 300 ;; negative_test) echo 270 ;; project_identity_test) echo 330 ;; learn_test) echo 110 ;;
        whole_test:*) echo 210 ;; whole_test) echo 550 ;; games_test) echo 370 ;; ui_files_test) echo 75 ;; steam_test) echo 50 ;; old_saves_test) echo 110 ;;
        bridge_test) echo 45 ;; memory_test) echo 130 ;; first_game_test|combo_test|lsp_test|wire_test) echo 30 ;;
        *) echo 15 ;;
    esac
}
share() {
    local gate i best at="${PART%/*}" of="${PART#*/}" loads=()
    for ((i = 0; i < of; i++)); do loads[i]=0; done
    local cut="$GATES"
    for gate in $slices; do
        # A share of the screens in three stood at ten minutes, where a pull request cuts off.
        case "$gate" in screen_test) best=5 ;; *) best=3 ;; esac
        case " $cut " in *" $gate "*) cut="$(echo " $cut " | sed "s/ $gate / $(for ((i = 1; i <= best; i++)); do printf '%s:%sof%s ' "$gate" $i $best; done)/")" ;; esac
    done
    for gate in $first $cut; do echo "$(weight "$gate") $gate"; done | sort -k1,1rn -k2 | {
        while read -r w gate; do
            best=0
            for ((i = 1; i < of; i++)); do [ "${loads[i]}" -lt "${loads[best]}" ] && best=$i; done
            loads[best]=$((loads[best] + w))
            [ "$best" != $((at - 1)) ] || echo "$gate"
        done
    }
}
if [ -n "${PART:-}" ]; then
    case "$PART" in [1-9]/[1-9]) [ "${PART%/*}" -le "${PART#*/}" ] ;; *) false ;; esac || { echo "PART is a number of shares, as 2/4, not $PART"; exit 1; }
    GATES="$(share)"
    case "$(echo $GATES) " in "test "*|*" test "*) ;; *) first="" ;; esac
    GATES="$(echo "$GATES" | grep -vx test)"
fi

picked=""
for gate in $GATES; do wanted "$gate" "$@" && picked="$picked $gate"; done
[ -n "$picked" ] || [ -n "$touched" ] || wanted "$first" "$@" || { echo "no gate matches: $*"; exit 1; }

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
        test|wasm_conformance*|reached*|orb_test*|screen_test*|value_check|count_test|speed_test|play_test|fuzz_test) run_gate "$gate" || fail=1 ;;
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
