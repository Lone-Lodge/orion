#!/usr/bin/env bash
# Rules, blows, minds, ways, bags, quests and talks in a game with nothing but lines of `use` and the files beside it, in space and in the plane,
# and that a rule with a wrong word is told with its file and line.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -r "$ROOT/tests/gameplay/errand" "$ROOT/tests/gameplay/plane" "$ROOT/tests/gameplay/blow" "$ROOT/tests/gameplay/pack" "$work"
cp -r "$work/plane" "$work/wrong"
printf 'ability howl:\n    doo = [tell("howl")]\n' >> "$work/wrong/wolf.rules"
# One whose quest asks for a line that nobody says, and that leaves it to `orbit test` to find out.
cp -r "$work/errand" "$work/stuck"
sed -i.old '/^define test_/,$d' "$work/stuck/errand.or"
printf 'define test_it_begins(): require begun().now.game.questing.fault is ""\n' >> "$work/stuck/errand.or"
printf 'quest lost:\n    lacks = {"lost": 1}\n    goal go:\n        of = "rut.nothing"\n' >> "$work/stuck/errand.quests"
line=$(wc -l < "$work/wrong/wolf.rules" | tr -d ' ')
# What earlier builds have made is kept for three days, also when several are built at once (it was once four minutes).
parts="$ROOT/dist/rtcache/parts"; mkdir -p "$parts"
touch -t "$(date +%Y%m%d)0000" "$parts/of_today_$$.o"; touch -t 202001010000 "$parts/of_long_ago_$$.o"
tried() { (cd "$work/$1" && "$ROOT/dist/orbit.exe" test "$2.or" > "$work/$1.txt" 2>&1; echo $? > "$work/$1.code"); }
tried errand errand & tried blow blow & tried pack pack & tried plane plane & tried wrong plane & tried stuck errand & wait
fail=0
for game in errand plane blow pack; do
    if [ "$(cat "$work/$game.code")" = 0 ]; then echo "  ok    $game ($(tail -1 "$work/$game.txt"))"
    else echo "  FAIL  $game"; cat "$work/$game.txt"; fail=1; fi
done
if [ "$(cat "$work/wrong.code")" != 0 ] && grep -q "wolf.rules:$line:.*doo" "$work/wrong.txt"; then echo "  ok    a wrong word is told where it is"
else echo "  FAIL  a wrong word in wolf.rules line $line"; cat "$work/wrong.txt"; fail=1; fi
if [ "$(cat "$work/stuck.code")" != 0 ] && grep -q 'lost. can never be done' "$work/stuck.txt"; then echo "  ok    a quest that gets stuck is told"
else echo "  FAIL  a quest that gets stuck"; cat "$work/stuck.txt"; fail=1; fi
if [ -f "$parts/of_today_$$.o" ] && [ ! -f "$parts/of_long_ago_$$.o" ]; then echo "  ok    what was built today is kept, and what is old is not"
else echo "  FAIL  what was built today is gone, or what is old is kept"; fail=1; fi
rm -f "$parts/of_today_$$.o"
exit "$fail"
