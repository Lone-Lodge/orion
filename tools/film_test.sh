#!/usr/bin/env bash
# A film of pictures and sound is packed by runtime/film.c in a program that is worked on, and not in one that is handed over.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$ROOT/tests/film/film.or" "$work"
cd "$work" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; tail -20 "$2" | cut -c1-300; fail=1; }
"$ORBIT" run film.or > ran.txt 2>&1 || wrong "it ended with $?" ran.txt
# 24 stretches of sound hold half a second, and one more lets the last ring out.
printf '%s\n' ftyp "stts 30 512" "stsz 30" "stco mdat" "stts 25 1024" "stsz 25" mdat > want.txt
tr -d '\r' < ran.txt | grep -v '^stco' > got.txt
grep -v '^stco' want.txt | diff - got.txt > other.txt || wrong "the file has other boxes" other.txt
[ "$(grep -c '^stco' ran.txt)" = 2 ] && grep -q '^stco mdat' ran.txt || wrong "the pictures are not where it says" ran.txt
# Where there is something that plays films it has to agree.
if command -v ffmpeg > /dev/null; then
    ffmpeg -v warning -xerror -i film.mp4 -f null - > played.txt 2>&1 || wrong "it cannot be played" played.txt
    [ ! -s played.txt ] || wrong "whoever plays it complains" played.txt
fi
"$ORBIT" build film.or > build.txt 2>&1 || wrong "it does not build" build.txt
exe=./film; [ -f "$exe" ] || exe=./film.exe
"$exe" > handed.txt 2>&1
grep -q '^no films here' handed.txt || wrong "one that is handed over makes films" handed.txt
[ $fail = 0 ] && echo "film: thirty pictures and their sound are an .mp4, and only where a program is worked on"
exit $fail
