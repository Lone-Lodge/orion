#!/usr/bin/env bash
# A running program is asked and changed from outside, through its file and with `orbit
# ask`; and a program that is built to be handed over has no door to come in through.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
cp "$ROOT"/examples/bridge/harbour.* "$work"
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
[ "$(ask stop)" = "the boats are in" ] || wrong "the game's own question"
wait "$game" || wrong "it did not end well"

"$ORBIT" build harbour.or > /dev/null 2>&1 || wrong "it does not build without the bridge"
if grep -qa "orion bridge " "$exe"; then wrong "the door is in a program to be handed over"; fi
"$exe" > out.txt 2>&1 & game=$!
sleep 1
if ask state > /dev/null; then wrong "a program to be handed over answers"; fi
[ "$fail" = 0 ] && echo "  bridge: green"
exit "$fail"
