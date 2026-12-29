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
unset ANDROID_NDK_HOME ANDROID_NDK_ROOT ANDROID_NDK

# refused folder "what it says" command... : a wrong ask
refused() {
    local folder="$1" says="$2" before said code
    shift 2; tried=$((tried + 1))
    before="$(find "$work/$folder" -type f | sort)"
    said="$(cd "$work/$folder" && "$ORBIT" "$@" 2>&1 < /dev/null)"; code=$?
    [ "$code" -ne 0 ] || { echo "  FAIL orbit $*: ended well"; bad=1; }
    case "$said" in *"$says"*) ;; *) echo "  FAIL orbit $*: wanted \`$says\`, got: $said"; bad=1 ;; esac
    [ "$before" = "$(find "$work/$folder" -type f | sort)" ] || { echo "  FAIL orbit $*: left files behind"; bad=1; }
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

# ----- Libraries -----
refused bare "usage: orbit add <orb>" add
refused bare "no Orbit.toml in this directory" add json
refused bare "no Orbit.toml in this directory" get
refused bare "no Orbit.toml in this directory" update
refused game "unknown orb \`nobody_made_it\`" add nobody_made_it
does game "added \`json\`" add json
does game "added \`png\`" add png
holds "$work/game/Orbit.toml" 'json = "stdlib"'
holds "$work/game/Orbit.toml" 'png = "stdlib"'
[ "$(sed -n '/^\[orbs\]/,/^\[other\]/p' "$work/game/Orbit.toml" | grep -c stdlib)" = 2 ] || { echo "  FAIL orbit add: not under [orbs]"; bad=1; }
does game "already an orb" add png
[ "$(grep -c '^png' "$work/game/Orbit.toml")" = 1 ] || { echo "  FAIL orbit add: the same orb twice"; bad=1; }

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
# Once before, for what is built is left there.
(cd "$work/game" && "$ORBIT" run src/early.or) > /dev/null 2>&1
refused game "no graphics card to put this on yet" run src/early.or

# ----- The tests of a game that has no `main`, and those in a file beside it -----
mkdir -p "$work/whole/scenes"; cp "$ROOT/templates/empty/scenes/start.scene" "$work/whole/scenes/"; cp "$ROOT/templates/empty/game.config" "$work/whole/"
printf '[package]\nname = "whole"\n' > "$work/whole/Orbit.toml"
printf 'use engine\nuse poison\n\nsystem ends(life, edit world, me): if life <= 0: destroy(edit world, me)\n\ndefine test_of_the_game(): require weaker(3) is 2\n' > "$work/whole/whole.or"
printf 'component life: number\n\nsystem poisoned(edit life): life = weaker(life)\n\npublic define weaker(life: number) -> number: life - 1\n\ndefine test_beside_it(): require weaker(1) is 0\n' > "$work/whole/poison.or"
does whole "2 test(s) passed" test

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

[ "$bad" = 0 ] && { echo "orbit_test: ok ($tried asked)"; rm -rf "$work"; }
exit $bad
