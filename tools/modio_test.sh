#!/usr/bin/env bash
# Somebody signs in to mod.io, gets the mods they subscribe to and shares one. mod.io is
# tests/modio/stand_in.js: nothing leaves this computer.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
command -v node > /dev/null || { echo "modio: SKIP there is no node"; exit 0; }
work=$(mktemp -d)
served=""
trap 'kill $served 2>/dev/null; [ -n "${KEEP:-}" ] && cp -r "$work" "$KEEP"; rm -rf "$work"' EXIT
cp "$ROOT/tests/modio/play.or" "$work"
cd "$work" || exit 1
export ORION_SAVES="$work/saves" TMPDIR="$work"
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
has() { [ "$(tr -d '\r' < "$1" | grep -cxF -- "$2")" = "${3:-1}" ] || { wrong "$1 lacks, or has another number of: $2"; cut -c1-300 "$1"; }; }
"$ORBIT" build play.or > build.txt 2>&1 || { cat build.txt; echo "  FAIL  it does not build"; exit 1; }
exe=./play; [ -f "$exe" ] || exe=./play.exe
# No browser is to be opened here.
mkdir bin; printf '#!/bin/sh\necho "$1" >> "%s/opened.txt"\n' "$work" > bin/xdg-open; cp bin/xdg-open bin/open; chmod +x bin/*
export PATH="$work/bin:$PATH"
node "$ROOT/tests/modio/stand_in.js" > asked.txt 2>&1 & served=$!
for _i in $(seq 100); do grep -q ^port asked.txt && break; sleep 0.1; done
at="http://127.0.0.1:$(sed -n 's/^port //p' asked.txt | tr -d '\r')/v1"

"$exe" "$at" first > first.txt 2>&1 || wrong "it stopped"
has first.txt "why you are not signed in to mod.io"
has first.txt "ask You agree to the terms.|Your e-mail address|I Agree|2|"
has first.txt "ask You agree to the terms.|Your e-mail address|I Agree|2|that is no e-mail address"
has first.txt "ask You agree to the terms.|Your e-mail address|I Agree|2|Validation Failed. It is no address."
has first.txt "ask mod.io has sent you a letter with a code. It holds for 15 minutes.|The code|Sign in|0|"
has first.txt "ask mod.io has sent you a letter with a code. It holds for 15 minutes.|The code|Sign in|0|The code is wrong."
has first.txt "why "
has first.txt "castles castles/snow.castle white"
has first.txt 'found ModsFound{all: [ModFound{item: 5, title: "A & B", about: "All of A & B", by: "Bo", wanted: false}], waits: false, why: ""}'
has first.txt "wanted true"
has first.txt "castles castles/snow.castle whiter, castles/both b"
has first.txt "castles castles/snow.castle whiter"
grep -q "/m/4 was not taken in: .*leads out of the folder" first.txt || wrong "it was not told what was wrong with a mod"
has first.txt "sharing mod.io needs a picture of at least 512 x 288|false"
has first.txt "sharing |true" 2
has first.txt "twice something is being shared already" 2
item=$(sed -n 's/^told \[shared(\([0-9]*\), "Nobody else sees it until mod.io has let it in")\]\r*$/\1/p' first.txt)
[ -n "$item" ] || wrong "it was not shared"
has first.txt "told [shared($item, \"\")]"
has first.txt "castles castles/snow.castle whiter, castles/keep two"
has asked.txt 'POST /v1/games/7/mods signed {"name":"The keep","summary":"A keep & a gate","logo":"logo.png true","tags[]":"Castle+Small"}'
has asked.txt "POST /v1/games/7/mods/$item/files signed {\"filedata\":\"mod.zip true\",\"active\":\"true\",\"version\":\"1\",\"changelog\":\"first\"}"
has asked.txt "PUT /v1/games/7/mods/$item signed {\"name\":\"The keep\"}"
# Those with harm in them, or not looked through yet, are never fetched, and the key goes to nobody but the service.
[ "$(grep -c '^GET /file/' asked.txt)" -ge 6 ] && ! grep -q '^GET /file/10[23] ' asked.txt && ! grep -q '^GET /file/.* signed' asked.txt || wrong "the wrong files were fetched"
[ ! -e saves/out.txt ] && [ -z "$(find "$work" -name out.txt)" ] || wrong "a mod wrote outside its folder"

kill $served; wait $served 2>/dev/null
"$exe" "$at" again > again.txt 2>&1 || wrong "it stopped without the net"
has again.txt "castles castles/snow.castle whiter, castles/keep two||nothing"
has again.txt "still castles/snow.castle whiter, castles/keep two|"
has again.txt "left |you are not signed in to mod.io"
[ -z "$(find saves -name '*.castle')" ] || wrong "what came from there is left on the disk"
[ $fail = 0 ] && echo "modio: signed in, got what they subscribe to and shared a castle, against a stand-in"
exit $fail
