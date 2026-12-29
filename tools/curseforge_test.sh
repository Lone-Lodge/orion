#!/usr/bin/env bash
# Somebody looks for mods at CurseForge and chooses some. CurseForge is
# tests/curseforge/stand_in.js: nothing leaves this computer.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
command -v node > /dev/null || { echo "curseforge: SKIP there is no node"; exit 0; }
work=$(mktemp -d)
served=""
trap 'kill $served 2>/dev/null; [ -n "${KEEP:-}" ] && cp -r "$work" "$KEEP"; rm -rf "$work"' EXIT
cp "$ROOT/tests/curseforge/play.or" "$work"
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
node "$ROOT/tests/curseforge/stand_in.js" > asked.txt 2>&1 & served=$!
for _i in $(seq 100); do grep -q ^port asked.txt && break; sleep 0.1; done
at="http://127.0.0.1:$(sed -n 's/^port //p' asked.txt | tr -d '\r')"

"$exe" "$at" first > first.txt 2>&1 || wrong "it stopped"
has first.txt "why |false|true"
has first.txt 'found ["Snow"] ModFound{item: 1, title: "Snow", about: "All of Snow", by: "Bo", wanted: false}'
has first.txt 'found ["Snow", "Shy", "Raw"] ModFound{item: 1, title: "Snow", about: "All of Snow", by: "Bo", wanted: false}'
has first.txt "castles castles/snow white"
has first.txt "wanted true page true"
has first.txt "castles castles/snow whiter"
grep -qxF 'https://www.curseforge.com/glade/1' opened.txt 2>/dev/null || [ "${OS:-}" = Windows_NT ] || wrong "its page was not opened"
# One that its maker lets nobody fetch, and one that is not looked through, are never asked for.
! grep -qE '^GET /file/(21|31)' asked.txt || wrong "the wrong files were fetched"
kill $served; wait $served 2>/dev/null
"$exe" "$at" again > again.txt 2>&1 || wrong "it stopped without the net"
has again.txt "castles castles/snow whiter"
has again.txt "castles "
[ -z "$(find saves -path '*castles*')" ] || wrong "what the player said no to is left on the disk"
[ $fail = 0 ] && echo "curseforge: found, chose and got mods, against a stand-in"
exit $fail
