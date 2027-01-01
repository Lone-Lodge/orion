#!/usr/bin/env bash
# A page tells its own database how fast it goes, and answers what is asked there: `orionSends`
# in runtime/orion_screen.js. What can be turned in the program (orbs/live_link, orbs/editor) is told there
# too, turned and compared. A page that cannot start says why there, and one that stops what was done before. What is on the card is
# read back, also where a program cannot wait for it. And what comes into a game that goes on does not hold up its pictures.
# A game made with `engine` is not in sight before all of it is there (orbs/ui), and
# one with `first = "menu"` shows its menu while its world is made.
# F12 is there while a program is worked on (orbs/profiling), though it says nothing of it itself.
#   bash tools/sends_test.sh          # all of them
#   bash tools/sends_test.sh front    # only these
set -eu
cd "$(dirname "$0")/.."
if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"; exit 0; fi
work=dist/.sends_test
rm -rf "$work"
mkdir -p "$work/apples" "$work/palette" "$work/coming" "$work/still" "$work/stops" "$work/devtools" "$work/waits" "$work/front"
cp tests/speed/apples/* "$work/apples"
cp tests/screen/palette.or "$work/palette"
cp tests/screen/coming.or "$work/coming"
cp tests/screen/still.or "$work/still"
cp tests/screen/stops.or "$work/stops"
cp tests/screen/waits.or "$work/waits"
cp tests/screen/front.or "$work/front"
cp tests/screen/devtools.or "$work/devtools"

asked() { case " ${ASKED:-$1} " in *" $1 "*) ;; *) return 1 ;; esac; }
ASKED="$*"
page() {
    (cd "$work/$1" && ../../../dist/orbit.exe web "$1.or" ${2:-} > web.txt 2>&1) || { cat "$work/$1/web.txt"; return 1; }
    # The page that `orbit web` makes has no meter until somebody writes it in.
    [ -f "$work/$1/index.html" ] || sed 's/<canvas /<canvas data-meter="10" /' "$work/$1/$1.html" > "$work/$1/index.html"
}
for name in apples palette coming still stops waits front devtools; do
    asked "$name" || continue
    case "$name" in front) how=--live ;; devtools) how="--live --state" ;; *) how="" ;; esac
    page "$name" "$how"
    case "$name" in waits|front) sed -i.old 's/, tell))$/, tell)).then((it) => { globalThis.game = it.exports; })/' "$work/$name/index.html" ;; esac
done
# see test page: what tests/screen/<test>.js says of it.
see() { asked "$2" || return 0; node "tests/screen/$1.js" "$work/$2"; }
see sends apples
see palette palette
see coming coming
CANNOT_WAIT=1 see coming coming
see without apples
see still still
CANNOT_WAIT=1 see still still
see stops stops
see waits waits
CANNOT_WAIT=1 see waits waits
see front front
CANNOT_WAIT=1 see front front
FINGERS=1 see front front
see devtools devtools
