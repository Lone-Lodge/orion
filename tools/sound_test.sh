#!/usr/bin/env bash
# The orb `sound`: a program plays through the machine's speakers, or on without any, and in
# a page, and the samples are the same in both.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
work=dist/.sound_test
rm -rf "$work"
mkdir -p "$work"
cp tests/sound/play.or "$work"
fail=0

if [ "$(uname)" = Linux ]; then
    { clang -O1 tests/sound/ahead.c -o "$work/ahead" -lpthread -ldl -lm && "$work/ahead"; } || { echo "  FAIL what is made ahead"; fail=1; }
fi

(cd "$work" && "$ROOT/dist/orbit.exe" build play.or -o play) > "$work/build.log" 2>&1 || { cat "$work/build.log"; exit 1; }
"$work/play" > "$work/native.txt" 2>&1
(cd "$work" && "$ROOT/dist/orbit.exe" web play.or) > "$work/build.log" 2>&1 || { cat "$work/build.log"; exit 1; }
sums="$work/native.txt"
if node -e "require('playwright')" 2>/dev/null; then
    node tests/sound/page.js "$work" > "$work/page.txt" 2>&1
    sums="$sums $work/page.txt"
else echo "  page: SKIP no Playwright here"
fi
for said in $sums; do
    sed "s/^/  $(basename "$said" .txt): /" "$said"
    grep -q "played to the end" "$said" || fail=1
done
[ "$(cat $sums | grep -c '^sum ')" = "$(echo $sums | wc -w | tr -d ' ')" ] || { echo "  FAIL a sum is missing"; fail=1; }
[ "$(cat $sums | grep '^sum ' | sort -u | wc -l | tr -d ' ')" = 1 ] || { echo "  FAIL the samples differ"; fail=1; }
[ "$fail" = 0 ] && echo "sound: ok"
exit $fail
