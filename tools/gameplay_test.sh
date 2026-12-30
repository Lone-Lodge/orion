#!/usr/bin/env bash
# Rules, blows, minds, ways, bags, quests and talks in a game with nothing but lines of `use` and the files beside it, in space and in the plane,
# and that a rule with a wrong word is told with its file and line.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -r "$ROOT/tests/gameplay/errand" "$ROOT/tests/gameplay/plane" "$ROOT/tests/gameplay/blow" "$work"
cp -r "$work/plane" "$work/wrong"
printf 'ability howl:\n    doo = [tell("howl")]\n' >> "$work/wrong/wolf.rules"
line=$(wc -l < "$work/wrong/wolf.rules" | tr -d ' ')
# What earlier builds have made is kept for three days, also when several are built at once (it was once four minutes).
parts="$ROOT/dist/rtcache/parts"; mkdir -p "$parts"
touch -t "$(date +%Y%m%d)0000" "$parts/of_today.o"; touch -t 202001010000 "$parts/of_long_ago.o"
# Only a program that was not built before clears away what is old.
printf '\ndefine test_a_new_program(): require length("%s") > 0\n' "$$ $(date)" >> "$work/blow/blow.or"
tried() { (cd "$work/$1" && "$ROOT/dist/orbit.exe" test "$2.or" > "$work/$1.txt" 2>&1; echo $? > "$work/$1.code"); }
tried errand errand & tried blow blow & tried plane plane & tried wrong plane & wait
fail=0
for game in errand plane blow; do
    if [ "$(cat "$work/$game.code")" = 0 ]; then echo "  ok    $game ($(grep -c "^test_.* ok$" "$work/$game.txt") tests)"
    else echo "  FAIL  $game"; cat "$work/$game.txt"; fail=1; fi
done
if [ "$(cat "$work/wrong.code")" != 0 ] && grep -q "wolf.rules:$line:.*doo" "$work/wrong.txt"; then echo "  ok    a wrong word is told where it is"
else echo "  FAIL  a wrong word in wolf.rules line $line"; cat "$work/wrong.txt"; fail=1; fi
if [ -f "$parts/of_today.o" ] && [ ! -f "$parts/of_long_ago.o" ]; then echo "  ok    what was built today is kept, and what is old is not"
else echo "  FAIL  what was built today is gone, or what is old is kept"; fail=1; fi
rm -f "$parts/of_today.o"
exit "$fail"
