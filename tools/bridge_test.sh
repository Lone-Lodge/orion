#!/usr/bin/env bash
# A running program is asked and changed from outside, through its file and with `orbit
# ask`; and a program that is built to be handed over has no door to come in through.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
cp "$ROOT"/tests/bridge/harbour.* "$work"
cd "$work" || exit 1
port=$((20000 + $$ % 20000))
sed -i.old "s/usual_port()/$port/" harbour.or
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
ask() { "$ORBIT" ask "$port" "$@" 2>&1; }
# Asks until the answer has the word in it, for at most ten seconds.
until_said() {
    local word="$1" _i; shift
    for _i in $(seq 100); do case "$(ask "$@")" in *"$word"*) return 0 ;; esac; sleep 0.1; done
    return 1
}

"$ORBIT" build harbour.or --live > /dev/null 2>&1 || { echo "  FAIL  it does not build"; exit 1; }
exe=./harbour; [ -f "$exe" ] || exe=./harbour.exe
grep -qa "orion bridge " "$exe" || wrong "the door cannot be told by its words any more; look for something else below"
"$exe" > out.txt 2>&1 & game=$!
trap 'kill "$game" 2>/dev/null; rm -rf "$work"' EXIT
until_said "going" state || wrong "nobody answers"
[ "$(ask pause)" != "" ] || wrong "pause"
case "$(ask step 60)" in *"standing still") ;; *) wrong "step" ;; esac
moved=$(ask see gull)
ask step 30 > /dev/null
[ "$(ask see gull)" != "$moved" ] || wrong "the boat lies still"
ask back 30 > /dev/null
[ "$(ask see gull)" = "$moved" ] || wrong "back is not where it was"
# What it shows, as a picture; and only a name can be given to it.
ask picture before > /dev/null || wrong "picture"
[ "$(head -c 4 build/pictures/before.png | tail -c 3)" = PNG ] || wrong "the picture is no PNG"
ask step 60 > /dev/null
ask picture after > /dev/null
cmp -s build/pictures/before.png build/pictures/after.png && wrong "the boats do not move in the picture"
ask back 60 > /dev/null
if ask picture ../out > /dev/null; then wrong "a picture was written outside its folder"; fi
# From the file to the game, and from the one who asks to the file.
sed -i.old 's/light = 9/light = 21/' harbour.scene
until_said "light = 21" see harbour.beacon || wrong "the file is not followed"
ask change harbour.mole wall.height 5 > /dev/null || wrong "change"
grep -q "wall = (length: 14, height: 5)" harbour.scene || wrong "the change is not in the file"
grep -q "# turns back this far" harbour.scene || wrong "a comment is gone"
ask save gull > /dev/null || wrong "save"
sed -n '/^boat gull/,/^$/p' harbour.scene | grep -q "at = (3, 0, 4)" && wrong "where the boat is was not saved"
cp harbour.scene before.scene
if ask change gull at 5 > /dev/null; then wrong "a wrong value was taken"; fi
cmp -s harbour.scene before.scene || wrong "a wrong value was written"
# A web page cannot ask: what it sends begins with another word.
if [ "$(uname -s)" = Linux ]; then
    said=$(timeout 5 bash -c "exec 3<>/dev/tcp/127.0.0.1/$port; printf 'POST / HTTP/1.1\r\n\r\norion bridge 5\nstate' >&3; cat <&3" 2>/dev/null)
    [ "$said" = "" ] || wrong "a web page was answered"
fi
# The version after one that was too busy to leave waits half a minute for its state (`state_comes_ms`), finds the
# port taken, and is let in when it is free.
mkdir follow
ORION_FOLLOW="follow|2" "$exe" > next.txt 2>&1 & next=$!
for _i in $(seq 450); do [ -f follow/took.2 ] && break; sleep 0.1; done
[ -f follow/took.2 ] || wrong "the next version waits for ever for the one before it"
[ "$(ask stop)" = "the boats are in" ] || wrong "the game's own question"
wait "$game" || wrong "it did not end well"
until_said "going" state || { kill "$next"; wrong "the next version does not answer though the port is free"; }
ask stop > /dev/null
wait "$next" || wrong "the next version did not end well"

"$ORBIT" build harbour.or > /dev/null 2>&1 || wrong "it does not build without the bridge"
if grep -qa "orion bridge " "$exe"; then wrong "the door is in a program to be handed over"; fi
"$exe" > out.txt 2>&1 & game=$!
sleep 1
if ask state > /dev/null; then wrong "a program to be handed over answers"; fi
# A window and a world in one program, and what the window shows through the bridge. It is
# only built here: there may be no graphics card.
cat > shown.or << 'END'
use live_link
use gpu
use world

type Parts: at: maybe f32
type Game: who: World
type Shown: live: Bridge<Game, Parts>, g: Game

define begin(_s: Screen) -> Shown: Shown{live: open_bridge("", usual_port()), g: Game{who: new_world()}}

define frame(before: Shown, s: Screen) -> Shown:
    edit live = before.live
    edit g = before.g
    if meet(edit live, edit g, (was: Game, _scene: Scene<Parts>) -> Game: was, (_g: Game, _path: text) -> maybe Parts: none): _ = create(edit g.who)
    background(vec4(1, 0.5, 0, 1))
    if picture_asked(live): give_picture(edit live, s.width, s.height, screen_pixels())
    Shown{live: live, g: g}

define main():
    show("Shown", 64, 48, begin, frame)
END
"$ORBIT" build shown.or --live > shown.txt 2>&1 || { grep ERROR shown.txt; wrong "a window, a world and the bridge do not build together"; }

# The code is followed too: a new version takes over where the one before it was.
mkdir code; cp "$ROOT"/tests/bridge/harbour.* code; cd code || exit 1
sed -i.old "s/usual_port()/$port/" harbour.or
kill "$game" 2>/dev/null
"$ORBIT" run harbour.or > out.txt 2>&1 & game=$!
# A busy Windows machine has needed more than 40 seconds for one version.
version_is() { local _i; for _i in $(seq 1200); do [ -f "build/live/harbour/took.$1" ] && return 0; sleep 0.1; done; return 1; }
until_said "going" state || wrong "nobody answers under orbit run"
ask pause > /dev/null; ask step 90 > /dev/null; until_said "standing still" state
ask state > was.txt; ask see gull > gull.txt
# It began as the one that is built at once; the fast one takes over, and is kept.
version_is 2 || wrong "the fast version never took over from the quick one"
until_said "standing still" state || wrong "the fast version does not answer"
[ "$(ask state)" = "$(cat was.txt)" ] || wrong "another step after the fast version took over: $(ask state)"
sed -i.old 's/"the boats are in"/"all boats are in"/' harbour.or
version_is 4 || wrong "a change in the code never came into the game"
until_said "standing still" state || wrong "the new version does not answer"
[ "$(ask state)" = "$(cat was.txt)" ] || wrong "another step after the code was changed: $(ask state)"
[ "$(ask see gull)" = "$(cat gull.txt)" ] || wrong "the boat moved when the code was changed"
ask back 30 > /dev/null || wrong "no way back to before the code was changed"
# A new field in the game leaves the rest of it as it was.
ask step 40 > /dev/null; until_said "standing still" state
ask state > was.txt; ask see gull > gull.txt
sed -i.old 's/placed: Placed<Parts>$/placed: Placed<Parts>, tide: f32/; s/placed: new_placed()}/placed: new_placed(), tide: 0}/; s/"all boats are in"/"all boats are home"/' harbour.or
version_is 6 || wrong "a changed type never came into the game"
until_said "standing still" state || wrong "the version with a new field does not answer"
[ "$(ask state)" = "$(cat was.txt)" ] || wrong "another step after a type was changed: $(ask state)"
[ "$(ask see gull)" = "$(cat gull.txt)" ] || wrong "the boat moved when a type was changed"
echo "oops oops" >> harbour.or
until_said "wrong in the code" state || wrong "a fault in the code is not told"
sed -i.old '/^oops/d' harbour.or
until_said "harbour.scene" state
echo "# only a remark" >> harbour.or
sleep 4
[ ! -f build/live/harbour/took.7 ] || wrong "a remark started the game again"
# As one that has shown its window: when it goes away, the log is to say why.
: > build/live/harbour/up.6
[ "$(ask stop)" = "all boats are home" ] || wrong "the new code does not run"
wait "$game" || wrong "orbit run did not end well"
grep -q "version 6 ended with 0: the program ended by itself" out.txt || wrong "nothing says why the program ended"
# What is changed while it is built for the first time comes into the game too.
rm -rf build/live
sed -i.old 's/"all boats are home"/"the boats sleep"/' harbour.or
"$ORBIT" run harbour.or >> out.txt 2>&1 & game=$!
for _i in $(seq 300); do [ -s harbour.ll ] && break; sleep 0.1; done
sed -i.old 's/"the boats sleep"/"the boats wake"/' harbour.or
version_is 3 || wrong "a change during the first build never came into the game"
until_said "going" state || wrong "the version made after the first build does not answer"
[ "$(ask stop)" = "the boats wake" ] || wrong "the change during the first build does not run"
wait "$game" || wrong "orbit run did not end well after a change during its build"
mv harbour.or changed.or; cp "$ROOT"/tests/bridge/harbour.or .; sed -i.old "s/usual_port()/$port/" harbour.or
"$ORBIT" run harbour.or >> out.txt 2>&1 & game=$!
until_said "going" state || wrong "nobody answers the second time"
[ ! -f build/live/harbour/v0.args ] || wrong "the fast version was not kept for the next time"
ask stop > /dev/null; wait "$game" || wrong "the second time did not end well"

# A game whose scene is stood from the beginning each time: what has happened to it since is kept when the code
# changes, until it is `stand` itself, or the scene, that has become another. What was done can be undone after it too.
cat > tide.scene <<'END'
thing water:
    high = 5
END
cat > tide.or <<END
type Parts: high: maybe f32
type Tide: high: f32, steps: number

define stand(_was: Tide, scene: Scene<Parts>) -> Tide:
    choose scene.things[0].has.high:
        some(high) then Tide{high: high, steps: 0}
        none then Tide{high: 0, steps: 0}
define parts_now(t: Tide, _path: text) -> maybe Parts: some(Parts{high: some(t.high)})

define main():
    edit t = Tide{high: 0, steps: 0}
    edit live: Bridge<Tide, Parts> = open_bridge("tide.scene", $port)
    loop:
        if meet(edit live, edit t, stand, parts_now): t = Tide{high: t.high + 1, steps: t.steps + 1}
        loop question in asked(live):
            if question.text is "stop":
                answer(edit live, question, ok("version 1"))
                return
        sleep_ms(4)
END
"$ORBIT" run tide.or >> out.txt 2>&1 & game=$!
tide_is() { local _i; for _i in $(seq 1200); do [ -f "build/live/tide/took.$1" ] && return 0; sleep 0.1; done; return 1; }
until_said "going" state || wrong "the tide does not answer"
tide_is 2
ask change water high 7 > /dev/null
until_said "high = 7" see water
ask pause > /dev/null; ask step 90 > /dev/null; until_said "standing still" state
ask see water > water.txt
sed -i.old 's/"version 1"/"version 2"/' tide.or
tide_is 4 || wrong "a change in the code never came into the tide"
until_said "standing still" state
[ "$(ask see water)" = "$(cat water.txt)" ] || wrong "the scene was stood again when only other code had changed: $(ask see water)"
sed -i.old 's/some(high) then Tide{high: high,/some(high) then Tide{high: high + 1000,/' tide.or
tide_is 6 || wrong "a change in stand never came into the tide"
until_said "standing still" state
until_said "high = 1007" see water || wrong "what stand makes of the scene now is not seen: $(ask see water)"
ask undo > /dev/null || wrong "what was changed before the code did cannot be undone"
until_said "high = 1005" see water || wrong "the undone change is not in the game"
[ "$(ask stop)" = "version 2" ] || wrong "the new tide does not run"
wait "$game" || wrong "the tide did not end well"

# Only the orbs that the game is built from are watched: another project in the same workspace is nothing to it.
cd ..; mkdir -p space/game space/ours/orbs/tune_words space/theirs/orbs; touch space/.orbit
printf 'public define last_words() -> text: "one"\n' > space/ours/orbs/tune_words/lib.or
printf 'name = "game"\n[orbs]\ntune_words = "*"\n' > space/game/Orbit.toml
{ echo 'use tune_words'; sed 's/answer(edit live, question, ok("version 2"))/answer(edit live, question, ok(last_words()))/' code/tide.or; } > space/game/tide.or
cp code/tide.scene space/game; cd space/game || exit 1
"$ORBIT" run tide.or > ../../space.txt 2>&1 & game=$!
until_said "going" state || wrong "the game in a workspace does not answer"
tide_is 2 || wrong "the fast version of the game in a workspace never came"
for _i in $(seq 100); do ls build/live/tide_stay/*/made_of > /dev/null 2>&1 && break; sleep 0.1; done
sleep 1
mkdir ../theirs/orbs/other; echo 'public define other() -> number: 1' > ../theirs/orbs/other/lib.or
mkdir ../ours/orbs/unused; echo 'public define unused() -> number: 1' > ../ours/orbs/unused/lib.or
sleep 3
[ ! -f build/live/tide/v1.said ] || wrong "an orb that the game does not use built it anew"
sed -i.old 's/"one"/"two"/' ../ours/orbs/tune_words/lib.or
tide_is 4 || wrong "a change in an orb of the game never came into it"
until_said "going" state
[ "$(ask stop)" = "two" ] || wrong "the changed orb does not run"
wait "$game" || wrong "the game in a workspace did not end well"
cd ../..
[ "$fail" = 0 ] && echo "  bridge: green" || cat code/out.txt space.txt
exit "$fail"
