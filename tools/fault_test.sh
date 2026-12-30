#!/usr/bin/env bash
# A game stops by a mistake, as a program and in a page. The next time it is started it knows
# why, and whoever makes the game plays the last seconds again and stops in the same place.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$ROOT/tests/fault/fall.or" "$work"
cd "$work" || exit 1
export ORION_SAVES="$work/saves"
fail=0
wrong() { echo "  FAIL  $1"; tail -20 "$2" | cut -c1-300; fail=1; }
"$ORBIT" build fall.or > build.txt 2>&1 || { cat build.txt; echo "  FAIL  it does not build"; exit 1; }
exe=./fall; [ -f "$exe" ] || exe=./fall.exe
page=yes
if ! command -v node > /dev/null; then page=no; echo "  page: SKIP there is no node"
elif ! "$ORBIT" web fall.or > web.txt 2>&1; then page=no; echo "  page: SKIP nothing here builds for the web"; cat web.txt
fi

# told file why system: what the next start has to say.
told() {
    grep -qF "Fall test 1.0 on $3" "$1" || wrong "$1 does not say what stopped" "$1"
    [ "$(grep -cE "^orion: .*$2" "$1")" -ge 1 ] || wrong "$1 does not say why: $2" "$1"
    grep -q '^near the edge' "$1" || wrong "$1 does not say what had happened" "$1"
    # Two whole games were written down after the first, so between ten and twenty seconds are left.
    grep -q '^steps 900, secret false, dated true' "$1" || wrong "$1 has other steps left" "$1"
    grep -q '^before it stopped it was at 101' "$1" || wrong "$1 began somewhere else" "$1"
    grep -q '^left still false' "$1" || wrong "$1 cannot forget it" "$1"
}
kind=0
for how in item deep promise; do
    case $how in
        item) why='list index 3 out of range \(len 3\) at .*fall.or:20' ;;
        deep) why='too deep recursion in `down`' ;;
        promise) why='require failed at .*fall.or:22' ;;
    esac
    "$exe" $how > $how.txt 2>&1; code=$?
    [ $code = 70 ] || wrong "$how ended with $code" $how.txt
    cp saves/Fall_test-faults/last.save $how.save 2> /dev/null || wrong "$how left nothing" $how.txt
    "$exe" left > $how.left 2>&1
    told $how.left "$why" ""
    ORION_FAULT=$how.save "$exe" > $how.again 2>&1; code=$?
    [ $code = 70 ] && [ "$(grep -cE "^orion: .*$why" $how.again)" -ge 1 ] || wrong "$how does not stop when it is played again ($code)" $how.again
    if [ $page = yes ]; then
        node "$ROOT/tests/fault/page.js" fall.wasm orion_host.js $kind > $how.page 2>&1
        grep -q '^ended 70' $how.page || wrong "$how did not stop in a page" $how.page
        told $how.page "$why" "a web page"
    fi
    kind=$((kind + 1))
done
"$exe" left | grep -q '^nothing is left' || wrong "something is left" build.txt
echo "orion fault 1" > cut.save
ORION_FAULT=cut.save "$exe" > cut.txt 2>&1 || wrong "a spoiled file stops the program" cut.txt
grep -q 'cannot be played again' cut.txt || wrong "a spoiled file is not told of" cut.txt
# A game that has no `main` keeps it by itself, and tells of it once when it is started again.
started="and so does a game that says nothing of it"
if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ] && ! command -v Xvfb > /dev/null; then
    started="a game without main: SKIP no screen"
else
    if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ]; then
        Xvfb :84 -screen 0 640x480x24 > /dev/null 2>&1 &
        screen=$!
        trap 'kill $screen; rm -rf "$work"' EXIT
        export DISPLAY=:84
        sleep 1
    fi
    printf 'use engine\n\nsingleton Well: deep: number = 0\n\nsystem fall(edit well: Well): well.deep = [1, 2, 3][well.deep + 1]\n' > well.or
    "$ORBIT" build well.or > well.txt 2>&1 || wrong "a game without main does not build" well.txt
    well=./well; [ -f "$well" ] || well=./well.exe
    "$well" > well.1 2>&1; code=$?
    # Without a card of any kind it never comes to its first step.
    if ! grep -q 'list index' well.1; then started="a game without main: SKIP $(tail -1 well.1)"
    else
        [ $code = 70 ] && grep -q '^why: .*list index 3 out of range (len 3) at .*well.or:5' saves/Game-faults/last.save || wrong "a game without main left nothing ($code)" well.1
        [ ! -f saves/Game-faults/told.save ] || wrong "it is told of before it has happened" well.1
        "$well" > well.2 2>&1
        [ -f saves/Game-faults/told.save ] || wrong "it is not told of the next time" well.2
    fi
fi
[ $fail = 0 ] && echo "fault: it is known why, as a program$([ $page = no ] || echo " and in a page"), and it can be played again; $started"
exit $fail
