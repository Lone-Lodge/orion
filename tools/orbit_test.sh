#!/usr/bin/env bash
# orbit_test.sh - what `orbit` answers when it is asked wrongly, and the small commands.
# Each wrong ask must end with a code, say what is wrong, and leave the folder as it was.
#
#   bash tools/orbit_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
work="$ROOT/dist/.orbittest"
rm -rf "$work"; mkdir -p "$work/bare" "$work/game"
bad=0; tried=0
# And as on a machine where somebody works: under CI no compiler stays for the next build.
unset ANDROID_NDK_HOME ANDROID_NDK_ROOT ANDROID_NDK CI

# Takes a folder away. Windows does not take away what a compiler that still runs holds open, so they are told to end, and it is asked again.
ends_compilers() {
    for room in "$1"/build/*_check/*/; do [ ! -d "$room" ] || printf over > "$room/alive"; done
    for _ in $(seq 40); do rm -rf "$1" 2> /dev/null && return; sleep 0.25; done
    echo "  FAIL check: a compiler told to end still holds its files"; bad=1
}

# refused folder "what it says" command... : a wrong ask
refused() {
    local folder="$1" says="$2" before after said code
    shift 2; tried=$((tried + 1))
    before="$(find "$work/$folder" -type f | sort)"
    said="$(cd "$work/$folder" && "$ORBIT" "$@" 2>&1 < /dev/null)"; code=$?
    [ "$code" -ne 0 ] || { echo "  FAIL orbit $*: ended well"; bad=1; }
    case "$said" in *"$says"*) ;; *) echo "  FAIL orbit $*: wanted \`$says\`, got: $said"; bad=1 ;; esac
    after="$(find "$work/$folder" -type f | sort)"
    [ "$before" = "$after" ] || { echo "  FAIL orbit $*: left files behind"; diff <(echo "$before") <(echo "$after") | grep "^[<>]"; bad=1; }
}
# does folder "what it says" command...
does() {
    local folder="$1" says="$2" said
    shift 2; tried=$((tried + 1))
    said="$(cd "$work/$folder" && "$ORBIT" "$@" 2>&1 < /dev/null)" || { echo "  FAIL orbit $*: $said"; bad=1; return; }
    case "$said" in *"$says"*) ;; *) echo "  FAIL orbit $*: wanted \`$says\`, got: $said"; bad=1 ;; esac
}
holds() { grep -qF -- "$2" "$1" || { echo "  FAIL ${1#"$work/"} lacks \`$2\`"; bad=1; }; }

printf 'define main() -> number:\n    print_line("hi")\n    0\n' > "$work/bare/hi.or"
printf 'define lonely() -> number: 1\n' > "$work/bare/no_main.or"
printf 'not a picture' > "$work/bare/icon.txt"
printf '[package]\nname = "small"\n' > "$work/game/Orbit.toml"
printf '\n[orbs]\n\n[other]\nkey = "1"\n' >> "$work/game/Orbit.toml"
mkdir -p "$work/game/src"; cp "$work/bare/hi.or" "$work/game/src/main.or"

# ----- No command, or one there is not -----
refused bare "usage: orbit <command>"
refused bare "usage: orbit <command>" fly

# ----- To begin -----
refused bare "usage: orbit new" new
refused bare "there is no \`4d\` to begin from" new thing 4d
refused bare "\`hi.or\` already exists" new hi.or
refused bare "a name cannot have" new 'a"b'

does bare "created" new fresh windowless
holds "$work/bare/fresh/.gitignore" "/build/"

# ----- What has not changed is not built again, and what has is -----
does bare/fresh "compiled" build
said="$(cd "$work/bare/fresh" && "$ORBIT" build 2>&1)"
case "$said" in *compiled*) echo "  FAIL orbit build: built again what had not changed"; bad=1 ;; esac
mkdir "$work/bare/fresh/words"; echo one > "$work/bare/fresh/words/a.txt"
printf 'define main():\n    print_line(embed "words/a.txt")\n' > "$work/bare/fresh/fresh.or"
does bare/fresh "one" run
echo two > "$work/bare/fresh/words/a.txt"
does bare/fresh "two" run
does bare/fresh "two" run
printf 'define helped() -> text: "three"\n' > "$work/bare/fresh/help.or"
printf 'use help\n\ndefine main(): print_line(helped())\n' > "$work/bare/fresh/fresh.or"
sed -i.old 's/^define/public define/' "$work/bare/fresh/help.or"
does bare/fresh "three" run
sed -i.old 's/three/fours/' "$work/bare/fresh/help.or"
does bare/fresh "fours" run
rm -rf "$work/bare/fresh"

# ----- What an editor has open and not saved is what is looked through, files that go into the program too -----
mkdir -p "$work/bare/open/at"
printf 'wide = 1\n' > "$work/bare/open/lamp.config"
printf 'type Lamp: wide: number\nlamp = embed "lamp.config" as Lamp\ndefine main(): print_line("{lamp.wide}")\n' > "$work/bare/open/a.or"
does bare/open "nothing wrong" check a.or --open=at
printf 'high = 1\n' > "$work/bare/open/at/0"
printf '0 lamp.config\n' > "$work/bare/open/at/list"
refused bare/open "has no \`high\`" check a.or --open=at
printf 'type Lamp: high: number\nlamp = embed "lamp.config" as Lamp\ndefine main(): print_line("{lamp.high}")\n' > "$work/bare/open/at/1"
printf '0 lamp.config\n1 a.or\n' > "$work/bare/open/at/list"
does bare/open "nothing wrong" check a.or --open=at
# A whole new file that is on no disk yet.
printf 'name = "open"\n' > "$work/bare/open/Orbit.toml"
printf 'use b\ndefine main(): print_line("{deep()}")\n' > "$work/bare/open/at/1"
printf 'public define deep() -> number: 1\n' > "$work/bare/open/at/2"
printf '1 a.or\n2 b.or\n' > "$work/bare/open/at/list"
does bare/open "nothing wrong" check a.or --open=at
printf 'public define deep() -> number: 1 + wide\n' > "$work/bare/open/at/2"
said="$(cd "$work/bare/open" && "$ORBIT" check a.or --open=at 2>&1)"
case "$said" in *"ERROR at b.or:1"*) ;; *) echo "  FAIL check --open: a new file with a fault: $said"; bad=1 ;; esac
ends_compilers "$work/bare/open"

# ----- A compiler that was stopped while it began is not waited for -----
mkdir -p "$work/bare/stopped/build/stopped_cli_check/1"
printf 'name = "stopped"\n' > "$work/bare/stopped/Orbit.toml"
printf 'define main() -> number: 0\n' > "$work/bare/stopped/stopped.or"
does bare/stopped "nothing wrong" check stopped.or
made_by="$(tail -n 1 "$work/bare/stopped/build/stopped_cli_check/now" 2>/dev/null)"
stays="$(head -n 1 "$work/bare/stopped/build/stopped_cli_check/now" 2>/dev/null)"
if [ -n "$stays" ]; then
    printf over > "$work/bare/stopped/$stays/alive"
    mkdir -p "$work/bare/stopped/build/stopped_cli_check/99"
    printf 'build/stopped_cli_check/99\n%s' "$made_by" > "$work/bare/stopped/build/stopped_cli_check/now"
    began=$(date +%s)
    does bare/stopped "nothing wrong" check stopped.or
    [ $(($(date +%s) - began)) -lt 60 ] || { echo "  FAIL check: waits for a compiler that is gone"; bad=1; }
fi
ends_compilers "$work/bare/stopped"

# ----- Two who changed the same scene -----
if command -v git > /dev/null; then
    does bare "created" new both windowless
    (cd "$work/bare/both" && mkdir scenes && printf 'thing a:\n    at = 1\n' > scenes/s.scene && git init -q && git config user.name x && git config user.email x && git add -A && git commit -qm a) || bad=1
    does bare/both "git joins changes" build
    (cd "$work/bare/both" && printf 'thing b:\n    at = 1\n' >> scenes/s.scene && git commit -qam b && git checkout -qb other HEAD~1 && printf 'thing c:\n    at = 1\n' >> scenes/s.scene && git commit -qam c && git merge -q --no-edit - ) > /dev/null 2>&1 ||
        { echo "  FAIL git: two new things in a scene clash"; bad=1; }
    holds "$work/bare/both/scenes/s.scene" "thing b:"; holds "$work/bare/both/scenes/s.scene" "thing c:"
    rm -rf "$work/bare/both"
fi
does bare "Orion" version

# ----- Libraries -----
refused bare "usage: orbit add <orb>" add
refused bare "no Orbit.toml in this directory" add data
refused bare "no Orbit.toml in this directory" get
refused bare "no Orbit.toml in this directory" update
refused game "unknown orb \`nobody_made_it\`" add nobody_made_it
does game "added \`data\`" add data
does game "added \`images\`" add images
holds "$work/game/src/main.or" 'use data  # '
holds "$work/game/src/main.or" 'use images  # '
does game "already an orb" add images
[ "$(grep -c '^use images' "$work/game/src/main.or")" = 1 ] || { echo "  FAIL orbit add: the same orb twice"; bad=1; }
does game "removed \`images\`" remove images
refused game "there is no \`use images\`" remove images

# ----- Files that are not there, or are no programs -----
for command in run build check web debug phone package; do refused bare "no such file" "$command" gone.or; done
refused bare "is not a .or file" build icon.txt
refused bare "is not a .or file" check icon.txt
refused bare "has no \`main\`" run no_main.or
printf 'public define memory() -> number: 1\ndefine main() -> number: memory()\n' > "$work/bare/named_memory.or"
refused bare "cannot be named \`memory\`" web named_memory.or

# ----- Sources in order -----
printf 'define   main() -> number:\n    0   \n\n\n\n' > "$work/game/src/untidy.or"
refused bare "\`gone\` not found" fmt gone
does game "formatted" fmt src/untidy.or
does game "unchanged" fmt src/untidy.or
does game "unchanged" fmt
rm "$work/game/src/untidy.or"

# ----- To ask the code, and what was measured -----
refused bare "a name, an orb, or words" map
refused bare "nothing in" measured nobody_measured_this

# ----- Finished programs -----
refused bare "usage: orbit package" package hi.or amiga
refused bare "only a page can be packaged with its tools" package hi.or --live
refused bare "usage: orbit setup" setup
refused bare "usage: orbit setup" setup name 1.0
refused bare "no such zip \`gone.zip\`" setup name 1.0 gone.zip
packs() { # "what it says" "line in [package]"
    printf '[package]\nname = "small"\n%s\n' "$2" > "$work/game/Orbit.toml"
    refused game "$1" package web
}
packs "no such icon \`gone.png\`" 'icon = "gone.png"'
cp "$work/bare/icon.txt" "$work/game/icon.txt"
packs "must be a PNG" 'icon = "icon.txt"'
packs "\`held\` is" 'held = "slanted"'
packs "no such asset \`gone\`" 'assets = ["gone"]'

# ----- What is made for the card before there is one -----
printf 'use gpu\n\ndefine main() -> number:\n    print_line("{keep_data([1, 2]).count}")\n    0\n' > "$work/game/src/early.or"
# Twice before: what is built is left there, and the second time it is not built.
(cd "$work/game" && "$ORBIT" run src/early.or; "$ORBIT" run src/early.or) > /dev/null 2>&1
refused game "no graphics card to put this on yet" run src/early.or

# ----- The tests of a game that has no `main`, and those in a file beside it -----
mkdir -p "$work/whole/scenes"; cp "$ROOT/templates/empty/scenes/start.scene" "$work/whole/scenes/"; cp "$ROOT/templates/empty/game.config" "$work/whole/"
printf '[package]\nname = "whole"\n' > "$work/whole/Orbit.toml"
printf 'use engine\nuse poison\n\nsystem ends(life, edit world, me): if life <= 0: destroy(edit world, me)\n\ndefine test_of_the_game(): require weaker(3) is 2\n' > "$work/whole/whole.or"
printf 'component life: number\n\nsystem poisoned(edit life): life = weaker(life)\n\npublic define weaker(life: number) -> number: life - 1\n\ndefine test_beside_it(): require weaker(1) is 0\n' > "$work/whole/poison.or"
does whole "2 held" test

# ----- Programs with a window of their own -----
refused bare "usage: orbit native [ship]" native boat
for command in native dev shot; do refused bare "no Orbit.toml in this directory" "$command"; done
printf '[package]\nname = "small"\n[native]\ncompiler = "gone/orion.exe"\n' > "$work/game/Orbit.toml"
refused game "not found at \`gone/orion.exe\`" native
refused game "not found at \`gone/orion.exe\`" build

# On a Mac there is no window to give it, and it says so.
printf '[package]\nname = "small"\n' > "$work/game/Orbit.toml"
printf 'define main() -> number:\n    print_line("in its window")\n    0\n' > "$work/game/src/main.or"
case "$(uname -s)" in
    (Darwin) refused game "no GUI backend for macos" native ;;
    (*) if [ "$(uname -s)" != Linux ] || [ -f /usr/include/X11/Xlib.h ]; then
            does game "small.exe" native
            [ "$("$work/game/build/small.exe")" = "in its window" ] || { echo "  FAIL orbit native: the program does not run"; bad=1; }
            does game "in its window" dev
        fi ;;
esac

# ----- A program that runs holds its file, so `run` ends it. One of the same name in another folder is left alone -----
for folder in here there; do
    mkdir -p "$work/$folder/src"
    printf '[package]\nname = "twin"\n' > "$work/$folder/Orbit.toml"
    printf 'define main() -> number:\n    print_line("up")\n    loop i in 0 until 600:\n        if (read_file("stays") or "") is not "": sleep_ms(100)\n    0\n' > "$work/$folder/src/main.or"
    does "$folder" "up" run
done
echo yes > "$work/there/stays"
(cd "$work/there" && exec ./build/twin_cli.exe > /dev/null) &
twin=$!
sleep 1
does here "up" run
kill -0 "$twin" 2>/dev/null || { echo "  FAIL orbit run: ended a program in another folder"; bad=1; }
# Its own is ended: what goes on now is the new one, and that is let out when the file goes.
(cd "$work/there" && exec "$ORBIT" run > /dev/null 2>&1 < /dev/null) &
mine=$!
wait "$twin"; [ $? -ne 0 ] || { echo "  FAIL orbit run: its own program went on to its end"; bad=1; }
rm -f "$work/there/stays"; wait "$mine"

# ----- The release readiness list, from the orb `release` (no project needed) -----
does bare "Release readiness" check --release
does bare "Crash reports are kept" check --release
does bare "Sony's TRC" check --release

[ "$bad" = 0 ] && { echo "orbit_test: ok ($tried asked)"; rm -rf "$work"; }
exit $bad
