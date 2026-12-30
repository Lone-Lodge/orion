#!/usr/bin/env bash
# Rules, minds, ways, bags, quests and talks in a game with nothing but lines of `use` and the files beside it, in space and in the plane,
# and that a rule with a wrong word is told with its file and line.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -r "$ROOT/tests/gameplay/errand" "$ROOT/tests/gameplay/plane" "$work"
cp -r "$work/plane" "$work/wrong"
printf 'ability howl:\n    doo = [tell("howl")]\n' >> "$work/wrong/wolf.rules"
line=$(wc -l < "$work/wrong/wolf.rules" | tr -d ' ')
tried() { (cd "$work/$1" && "$ROOT/dist/orbit.exe" test "$2.or" > "$work/$1.txt" 2>&1; echo $? > "$work/$1.code"); }
tried errand errand & tried plane plane & tried wrong plane & wait
fail=0
for game in errand plane; do
    if [ "$(cat "$work/$game.code")" = 0 ]; then echo "  ok    $game ($(grep -c "^test_.* ok$" "$work/$game.txt") tests)"
    else echo "  FAIL  $game"; cat "$work/$game.txt"; fail=1; fi
done
if [ "$(cat "$work/wrong.code")" != 0 ] && grep -q "wolf.rules:$line:.*doo" "$work/wrong.txt"; then echo "  ok    a wrong word is told where it is"
else echo "  FAIL  a wrong word in wolf.rules line $line"; cat "$work/wrong.txt"; fail=1; fi
exit "$fail"
