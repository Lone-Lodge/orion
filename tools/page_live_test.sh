#!/usr/bin/env bash
# `orbit run --page`: a page follows the code and the scene of its program, keeps what the
# game has when the code changes, and answers `orbit ask`; and no other page gets anything.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"; exit 0; fi
work=$(mktemp -d)
cd "$work" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
ask() { "$ORBIT" ask "$@" 2>&1; }
until_said() {
    local word="$1" _i; shift
    for _i in $(seq 150); do case "$(ask "$@")" in *"$word"*) return 0 ;; esac; sleep 0.1; done
    return 1
}
number() { ask see gull | sed -n 's/^at = \([0-9]*\).*/\1/p'; }

cat > drift.scene <<'END'
thing gull:
    at = 0
    speed = 30
END
cat > drift.or <<'END'
use engine

type Parts: at: maybe f32, speed: maybe f32
type Game: at: f32, speed: f32, seen: list of number
type Art: made: list of number

define or_no(said: maybe f32) -> f32:
    choose said:
        some(value) then value
        none then 0

define stand(was: Game, scene: Scene<Parts>) -> Game: Game{..was, speed: or_no(scene.things[0].has.speed)}
define has_now(g: Game, _path: text) -> maybe Parts: some(Parts{at: some(g.at), speed: some(g.speed)})
define step(g: Game, s: Screen) -> Game:
    way = if held(s, "right") then 1 else 0
    Game{..g, at: g.at + g.speed * way / 60, seen: [length(g.seen)]}
define prepare(_s: Screen) -> Art: Art{made: [1]}
define paint(_g: Game, art: Art, _s: Screen) -> Art:
    background(vec4(1, 0.5, 0, 1))
    art

define main():
    play_game(title: "Drift", scene: embed "drift.scene" as Scene<Parts>, file: "drift.scene", fresh: () -> Game: Game{at: 0, speed: 1, seen: []}, stand: stand, has_now: has_now, step: step, prepare: prepare, draw: paint)
END

# What `orbit ask` is told may be left out.
sed 's/ has_now: has_now,//; /^define has_now/d' drift.or > short.or
"$ORBIT" build short.or > short.txt 2>&1 || { cat short.txt; wrong "a game without has_now does not build"; }

APP_HEADLESS=1 "$ORBIT" run --page drift.or > run.txt 2>&1 & orbit=$!
trap 'touch "$work/done"; kill "$orbit" 2>/dev/null; wait 2>/dev/null; rm -rf "$work"' EXIT
for _i in $(seq 300); do grep -q "http://" run.txt && break; sleep 0.1; done
address=$(grep -o 'http://127.0.0.1:[0-9]*' run.txt | head -1)
[ -n "$address" ] || { cat run.txt; echo "  FAIL  no page is served"; exit 1; }

# Only its own page, and only the files that lie under the program.
says() { curl -s --noproxy '*' -m 5 -o /dev/null -w '%{http_code}' "$@"; }
echo secret > ../orion_page_live_secret.txt
[ "$(says "$address/")" = 200 ] || wrong "the page is not there"
[ "$(says -H 'Host: elsewhere.example' "$address/")" = 403 ] || wrong "answers to another name"
[ "$(says "$address/orion/file?path=drift.scene")" = 403 ] || wrong "another page can read a file"
[ "$(says -H 'X-Orion: 1' "$address/orion/file?path=../orion_page_live_secret.txt")" = 404 ] || wrong "a file outside is read"
[ "$(says --path-as-is "$address/../orion_page_live_secret.txt")" = 404 ] || wrong "a file outside is served"
[ "$(says -H 'X-Orion: 1' --data-binary x "$address/orion/wrote?path=new.txt")" = 403 ] || wrong "a new file was written"
[ ! -e new.txt ] || wrong "a new file was written"
rm -f ../orion_page_live_secret.txt

node "$ROOT/tests/screen/live.js" "$address" "$work/done" > page.txt 2>&1 & page=$!
if ! until_said "going" state; then
    if grep -q "WebGPU\|graphics card" run.txt page.txt; then echo "  page: SKIP no graphics card in the browser here"; exit 0; fi
    cat run.txt page.txt; echo "  FAIL  the page does not answer"; exit 1
fi
until_said "speed = 30" see gull || wrong "the scene is not in the game"
for _i in $(seq 100); do at=$(number); [ "${at:-0}" -ge 10 ] && break; sleep 0.1; done
[ "${at:-0}" -ge 10 ] || wrong "the key is not felt"

# The scene, both ways.
sed -i.old 's/speed = 30/speed = 12/' drift.scene
until_said "speed = 12" see gull || wrong "the scene's file is not followed"
ask change gull speed 24 > /dev/null || wrong "change"
[ "$(ask folder)" != "" ] || wrong "where the files of the page are"
grep -q "speed = 24" drift.scene || wrong "the change is not in the file"

# New code goes on from where the game is, with the key still down.
at=$(number)
ask picture before > /dev/null || wrong "picture"
sed -i.old 's/vec4(1, 0.5, 0, 1)/vec4(0, 0.5, 1, 1)/' drift.or
for _i in $(seq 200); do
    ask picture after > /dev/null
    cmp -s build/pictures/before.png build/pictures/after.png || break
    sleep 0.1
done
cmp -s build/pictures/before.png build/pictures/after.png && wrong "the new code is not in the page"
now=$(number)
[ "${now:-0}" -ge "$at" ] || wrong "the game began again when the code changed: $at, then ${now:-nothing}"
sleep 0.7
[ "$(number)" -gt "$now" ] || wrong "the key was let go when the code changed"

# One that stops at once, and one that does not build, leave the game as it was.
ask pause > /dev/null
was=$(ask state | head -1)
sed -i.old 's/Art{made: \[1\]}/Art{made: [[1][length("abc")]]}/' drift.or
for _i in $(seq 200); do grep -q "out of range" run.txt && break; sleep 0.1; done
until_said "standing still" state || wrong "the old version does not go on when the new one stops"
[ "$(ask state | head -1)" = "$was" ] || wrong "another step after a version that stopped: $(ask state | head -1), was $was"
echo "oops oops" >> drift.or
until_said "wrong in the code" state || wrong "a fault in the code is not told"

touch done
wait "$page"
if grep '^FAIL ' page.txt; then fail=1; fi
sleep 3.2
case "$(ask state)" in *"not open"*) ;; *) wrong "nobody says that the page is closed" ;; esac
[ "$fail" = 0 ] && echo "  page live: green"
[ "$fail" = 0 ] || cat run.txt
exit "$fail"
