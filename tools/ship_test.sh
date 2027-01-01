#!/usr/bin/env bash
# ship_test.sh - `orbit package`, end to end: a game with a window, a file it reads and an
# icon becomes a program for this system, one for Windows and an app for Android where those can
# be made, and a page. The program finds its file from any folder, the page has it inside, and neither has
# the door that `orbit ask` uses.
#
#   bash tools/ship_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
fail() { echo "ship_test: FAIL - $1"; exit 1; }

# Git Bash has no unzip, and Windows' own tar reads a zip.
opened() {
    mkdir -p "$2"
    if command -v unzip > /dev/null; then unzip -q "$1" -d "$2"; else "C:/Windows/System32/tar.exe" -x -f "$1" -C "$2"; fi
}

mkdir -p "$WORK/src" "$WORK/levels/deep"
cd "$WORK"
echo "the first level" > levels/deep/one.txt
# What a game reads goes along without being said, and not what it was made from.
mkdir models sounds; for f in models/hut.glb models/hut.blend sounds/step.wav; do echo x > $f; done
cat > Orbit.toml <<'END'
name = "boat"
title = "Bo & the boat"
version = "2.0"
assets = "levels"
END
cat > src/main.or <<'END'
define begin(_s: Screen) -> number: 0
define frame(it: number, _s: Screen) -> number: it + 1
define main():
    if has(arguments, "say"): print_line(read_file("levels/deep/one.txt") or "")
    else: show("Boat", 320, 200, begin, frame)
END
# The web needs wasm-ld and a clang that knows wasm32, as wasm_conformance does.
"$ORBIT" package > said.txt 2>&1 || { cat said.txt; fail "orbit package stopped"; }

case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) tag=win; exe="dist/boat/boat.exe" ;;
    Darwin) tag=macos; exe="dist/boat/Bo & the boat.app/Contents/MacOS/boat" ;;
    *) tag=linux; exe="dist/boat/boat" ;;
esac
case $tag in win) tag_said=windows ;; macos) tag_said=mac ;; *) tag_said=linux ;; esac
[ -x "$exe" ] || { cat said.txt; fail "no program at $exe"; }
[ "$(cd / && "$WORK/$exe" say | tr -d '\r')" = "the first level" ] || fail "the program does not find its file from another folder"
grep -qa "orion bridge " "$exe" && fail "the program can be reached by \`orbit ask\`"
licences="$(dirname "$exe")/licences.txt"; [ $tag != macos ] || licences="$(dirname "$exe")/../Resources/licences.txt"
grep -q "==== Orion: LICENSE ====" "$licences" && ! grep -q "==== face" "$licences" || fail "the licences of what it is made with, and only those, do not go along"
if [ $tag = win ]; then
    [ -f dist/boat-2.0-setup.exe ] || fail "no setup exe"
else
    tar -tzf "dist/boat-2.0-$tag.tar.gz" | grep -q "one.txt" || fail "the archive lacks the level"
fi
if [ $tag = macos ]; then
    plutil -lint "dist/boat/Bo & the boat.app/Contents/Info.plist" > /dev/null || fail "Info.plist is not right"
    codesign --verify "dist/boat/Bo & the boat.app" || fail "the app is not signed"
fi

# What is large lies beside the program, so that a new version of the code is a small one to fetch, and `orbit package` says how small.
mkdir "$WORK/large" && cd "$WORK/large"
head -c 3000000 /dev/urandom > large.bin
for word in one two; do
    printf 'define main():\n    print_line("%s {bytes_count(embed "large.bin")}")\n' $word > heavy.or
    "$ORBIT" package heavy.or > said.txt 2>&1 || { cat said.txt; fail "a program with a large file is not packaged"; }
done
heavy="$(ls dist/heavy/heavy dist/heavy/heavy.exe dist/heavy/*.app/Contents/MacOS/heavy 2> /dev/null | head -1)"
[ "$("$heavy" | tr -d '\r')" = "two 3000000" ] || fail "a program does not read its large file"
grep -q "fetches at most [01]\.[0-9] of [2-9]\.[0-9] MB" said.txt || { cat said.txt; fail "a new line of code is not a small update"; }
if [ $tag != macos ]; then
    rm -r dist/heavy/beside
    ! "$heavy" > gone.txt 2>&1 && grep -q "belongs beside this program and is not there" gone.txt || fail "it does not say that its large file is gone"
fi
cd "$WORK"

# Windows, from here or from elsewhere.
if grep -q "not for Windows" said.txt; then
    echo "  SKIP the Windows program: no mingw-w64 and lld"
else
    zip=dist/boat-2.0-win.zip
    opened $zip opened || fail "the zip is broken"
    [ "$(cat opened/boat/levels/deep/one.txt)" = "the first level" ] || fail "the zip lacks the level"
    [ -f opened/boat/models/hut.glb ] && [ -f opened/boat/sounds/step.wav ] || fail "the zip lacks the model or the sound"
    [ -f opened/boat/models/hut.blend ] && fail "the zip has what the model was made from"
    cp opened/boat/boat.exe boat.exe
    LC_ALL=C grep -qaP 'F\0i\0l\0e\0V\0e\0r\0s\0i\0o\0n\0\0\0\0?\0?2\0\.\0000\0' boat.exe || fail "Windows is not told which version it is"
    [ "$(head -c 2 boat.exe)" = MZ ] || fail "the zip has no Windows program"
    # 2 at this place is a program with a window, 3 one with a console.
    pe=$(od -An -tu4 -j60 -N4 boat.exe | tr -d ' ')
    [ "$(od -An -tu2 -j$((pe + 92)) -N2 boat.exe | tr -d ' ')" = 2 ] || fail "it opens a console"
    grep -qa "orion bridge " boat.exe && fail "the Windows program can be reached by \`orbit ask\`"
fi

if grep -q "no page" said.txt; then
    command -v wasm-ld > /dev/null && { cat said.txt; fail "no page was made"; }
    echo "  SKIP the page: no wasm-ld"
elif command -v node > /dev/null; then
    opened dist/boat-2.0-web.zip opened_web && cmp opened_web/boat/index.html dist/boat-web/index.html || fail "the zip of the page is broken"
    node - dist/boat-web <<'END' || fail "the page is not whole"
const fs = require('fs'), folder = process.argv[2], page = fs.readFileSync(`${folder}/index.html`, 'utf8');
const is = (right, what) => { if (!right) { console.log(`  ${what}`); process.exit(1); } };
is(!/<script[^>]* src=/.test(page), 'a script is still outside');
is(page.includes('<title>Bo & the boat<'), 'the title is not there');
is(JSON.parse(fs.readFileSync(`${folder}/page.webmanifest`)).name === 'Bo & the boat', 'the manifest is not right');
new Function(fs.readFileSync(`${folder}/keeper.js`, 'utf8'));
// What the page does first, and then what the game asks for.
const self = { fetch: async () => 'outside' }, location = { href: 'file:///games/index.html', protocol: 'file:' };
new Function('self', 'location', page.match(/<script>([^]*?)<\/script>/)[1])(self, location);
(async () => {
  is(await (await self.fetch('levels/deep/one.txt')).text() === 'the first level\n', 'the level is not in the page');
  is((await (await self.fetch('licences.txt')).text()).includes('==== Orion: LICENSE ===='), 'the licences are not in the page');
  is(WebAssembly.validate(await (await self.fetch('main.wasm')).arrayBuffer()), 'the program is not in the page');
  is(await self.fetch('other.txt') === 'outside', 'what is not in the page is not asked for outside');
})();
END
fi

# Android, where its tools are. The runners of GitHub have them.
if ! ORION_ANDROID_KEY="$WORK/key" "$ORBIT" package android > said.txt 2>&1; then
    grep -q "takes Android's own tools\|signing an app takes openssl" said.txt || { cat said.txt; fail "no app was made"; }
    echo "  SKIP the Android app: no NDK or no openssl"
else
    app=dist/boat-2.0.apk
    opened $app opened_app || fail "the app is no zip"
    [ "$(cat opened_app/assets/levels/deep/one.txt)" = "the first level" ] || fail "the app lacks the level"
    grep -q "levels/deep/one.txt" opened_app/assets/files.txt || fail "the app does not say what files it has"
    [ "$(head -c 4 opened_app/lib/arm64-v8a/libboat.so | tail -c 3)" = ELF ] || fail "the app has no program"
    grep -qa "orion bridge " opened_app/lib/arm64-v8a/libboat.so && fail "the app can be reached by \`orbit ask\`"
    # Google's own word on it, where that can be had.
    newest="$(ls -d "${ANDROID_HOME:-/none}"/build-tools/*/ 2>/dev/null | tail -1)"
    if [ -n "$newest" ] && [ "$tag" != win ]; then
        "$newest/apksigner" verify $app > /dev/null || fail "Android does not take the signature"
        "$newest/aapt2" dump badging $app > badging.txt || fail "Android cannot read the app"
        grep -q "application-label:'Bo & the boat'" badging.txt && grep -q "launchable-activity" badging.txt || fail "the app has no name, or cannot be started"
        "$newest/zipalign" -c 4 $app || fail "what is in the app does not lie even"
    fi
fi

# What an orb brings of somebody else's asks to be named, and is.
mkdir spoken; printf 'define main(): print_line("{length(people_habits().takes)}")\n' > spoken/spoken.or
"$ORBIT" package spoken/spoken.or $tag_said > said.txt 2>&1
found="$(find spoken/dist -name licences.txt | head -1)"
[ -n "$found" ] && grep -q "mocap.cs.cmu.edu" "$found" || { cat said.txt; fail "those who made the recordings in it are not thanked"; }

# Again with nothing changed it is there at once, and a level that is changed or an archive that is gone is seen.
"$ORBIT" package $tag_said > /dev/null 2>&1; again="$("$ORBIT" package $tag_said 2>&1)"; echo "$again" > said.txt
grep -q "nothing has changed" said.txt || { cat said.txt; fail "what is the same is made again"; }
echo "the second level" > levels/deep/one.txt
"$ORBIT" package $tag_said > said.txt 2>&1
[ "$(cd / && "$WORK/$exe" say | tr -d '\r')" = "the second level" ] || { cat said.txt; fail "a changed file is not in the new package"; }
rm -f dist/boat-2.0-*
"$ORBIT" package $tag_said > said.txt 2>&1
[ -n "$(ls dist/boat-2.0-* 2> /dev/null)" ] || { cat said.txt; fail "an archive that was taken away is not made again"; }

# A project as `orbit new` makes it, where the program lies beside Orbit.toml, and which has a scene with a misspelled model.
(cd "$WORK" && "$ORBIT" new hut windowless > /dev/null && cd hut && mkdir scenes && printf 'thing a:\n    model = "hutt"\n' > scenes/start.scene && "$ORBIT" package $tag_said > ../said.txt 2>&1) || { cat said.txt; fail "a new project cannot be packaged"; }
grep -q "start.scene:2 has the model .hutt." said.txt || { cat said.txt; fail "a misspelled model is not told"; }
[ $tag != win ] || [ -n "$(ls hut/dist/*-setup.exe 2>/dev/null)" ] || { cat said.txt; fail "no setup exe for a new project"; }

# A game that is handed out carries no comments from its embedded config-family text (orbs/orion_parse,
# psr_shipped_clean): the formats read `#` as a comment anyway, so the game reads the same, but the prose a
# maker wrote in a `.scene` or `.tune` is not left in the program for anyone to read.
mkdir -p hid/data
printf '# SHIPSECRET this line is design prose, must not ship\ntitle = "DATALINE"\n' > hid/data/level.scene
cat > hid/hid.or <<'END'
define main():
    if has(arguments, "peek"): print_line(embed "data/level.scene")
END
"$ORBIT" package hid/hid.or $tag_said > said.txt 2>&1 || { cat said.txt; fail "a game with an embedded scene cannot be packaged"; }
# What is kept to be quick the next time is no program to start.
hidexe="$(find hid/dist -path "*/kept" -prune -o -type f \( -name hid -o -name hid.exe \) -print 2>/dev/null | head -1)"
[ -n "$hidexe" ] || { cat said.txt; fail "no program for the embedded-scene game"; }
[ "$("$WORK/$hidexe" peek | grep -c DATALINE)" = 1 ] || fail "the embedded scene's real line is gone from the packaged game"
grep -qa DATALINE "$hidexe" || fail "the embedded scene's data is not in the packaged game"
grep -qa SHIPSECRET "$hidexe" && fail "a comment from the embedded scene is left in the packaged game"
echo "  package: embedded config-family text loses its comments"

# An icon that would look wrong is refused, and so is a system there is no way to.
printf 'icon = "levels/deep/one.txt"\n' >> Orbit.toml
"$ORBIT" package > said.txt 2>&1 && fail "a text was taken for an icon"
grep -q "256 x 256" said.txt || fail "it does not say what an icon is"
echo "  package: a program, a page, and what they read"
