#!/usr/bin/env bash
# A page tells its own database how fast it goes, and answers what is asked there: `orionSends`
# in runtime/orion_screen.js. What can be turned in the program (orbs/dial, orbs/palette) is told there
# too, turned and compared. A page that cannot start says why there, and one that stops what was done before. What is on the card is
# read back, also where a program cannot wait for it. And what comes into a game that goes on does not hold up its pictures.
# A game made with `engine` is not in sight before all of it is there (orbs/loading), and
# one with `first = "menu"` shows its menu while its world is made.
# F12 is there while a program is worked on (orbs/devtools), though it says nothing of it itself.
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

page() {
    (cd "$work/$1" && ../../../dist/orbit.exe web "$1.or" ${2:-} > web.txt 2>&1) || { cat "$work/$1/web.txt"; return 1; }
    # The page that `orbit web` makes has no meter until somebody writes it in.
    [ -f "$work/$1/index.html" ] || sed 's/<canvas /<canvas data-meter="10" /' "$work/$1/$1.html" > "$work/$1/index.html"
}
page apples
page palette
page coming
page still
page stops
page waits
page front --live
sed -i.old 's/, tell))$/, tell)).then((it) => { globalThis.game = it.exports; })/' "$work/waits/index.html" "$work/front/index.html"
page devtools "--live --state"
node tests/screen/sends.js "$work/apples"
node tests/screen/palette.js "$work/palette"
node tests/screen/coming.js "$work/coming"
CANNOT_WAIT=1 node tests/screen/coming.js "$work/coming"
node tests/screen/without.js "$work/apples"
node tests/screen/still.js "$work/still"
CANNOT_WAIT=1 node tests/screen/still.js "$work/still"
node tests/screen/stops.js "$work/stops"
node tests/screen/waits.js "$work/waits"
CANNOT_WAIT=1 node tests/screen/waits.js "$work/waits"
node tests/screen/front.js "$work/front"
CANNOT_WAIT=1 node tests/screen/front.js "$work/front"
node tests/screen/devtools.js "$work/devtools"
