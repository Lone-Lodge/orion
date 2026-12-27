#!/usr/bin/env bash
# Exercise the same generated game on disk and on the web.
set -euo pipefail
orbit="$(cd "$(dirname "$0")/.." && pwd)/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
"$orbit" new ferry
cd ferry
# Not `sed -i`: the Mac's wants more words, and has another `a`.
grep -v '^title =' Orbit.toml > changed.toml
mv changed.toml Orbit.toml
printf '\n[native]\ntitle = "NOT_FOR_DISTRIBUTION"\n' >> Orbit.toml
cat > probe.or <<'ORION'
define main():
    print_line(embed  "build/orbit.title")
ORION
"$orbit" run probe.or | grep -Fx ferry
awk '{ print } /^name =/ { print "title = \"Harbour Lights\"" }' Orbit.toml > changed.toml
mv changed.toml Orbit.toml
"$orbit" run probe.or | grep -Fx 'Harbour Lights'
cat > defaults_probe.or <<'ORION'
define main():
    print_line(embed    "build/orbit.game.config")
ORION
printf '# one\n' > game.config
"$orbit" run defaults_probe.or | grep -Fx '# one'
printf '# two\n' > game.config
"$orbit" run defaults_probe.or | grep -Fx '# two'
mkdir ../standalone
(
    cd ../standalone
    printf 'define main(): print_line("standalone")\n' > plain.or
    "$orbit" run plain.or | grep -Fx standalone
    test ! -e build/orbit.title
)
if grep -q 'title: "ferry"' ferry.or; then
    echo 'the generated game hard-codes its caption' >&2
    exit 1
fi
printf 'screen:\n    width = "oops"\n' > game.config
if "$orbit" build ferry.or > bad.log 2>&1; then exit 1; fi
grep -F 'game.config:2:' bad.log | grep -F width
mv game.config defaults
# A program is made for the system it is made on, and its window is looked for where there is an X screen.
on_linux=no; [ "$(uname -s)" = Linux ] && on_linux=yes
if [ $on_linux = yes ]; then "$orbit" package ferry.or linux web; else "$orbit" package ferry.or web; fi
mkdir ../away
cd ../away
# Git Bash on Windows has no unzip.
python -m zipfile -e "$(ls ../ferry/dist/*web.zip)" page
grep -q '<title>Harbour Lights</title>' page/ferry/index.html
grep -q 'Harbour Lights' page/ferry/page.webmanifest
if grep -aFq NOT_FOR_DISTRIBUTION page/ferry/index.html; then exit 1; fi
if [ $on_linux = no ]; then echo 'project identity passed, without its window'; exit 0; fi
tar xzf ../ferry/dist/*linux.tar.gz
if grep -aFq NOT_FOR_DISTRIBUTION ferry/ferry; then exit 1; fi
if ! command -v xwininfo > /dev/null || { [ -z "${DISPLAY:-}" ] && ! command -v Xvfb > /dev/null; }; then
    echo 'project identity passed; window: SKIP no screen or no xwininfo here (apt install xvfb x11-utils)'
    exit 0
fi
screen=
if [ -z "${DISPLAY:-}" ]; then
    Xvfb :88 -noreset -screen 0 800x600x24 > /dev/null 2>&1 &
    screen=$!
    export DISPLAY=:88
    for i in {1..50}; do xwininfo -root > /dev/null 2>&1 && break; sleep 0.1; done
fi
export ORION_SAVES="$PWD/saves"
ferry/ferry &
pid=$!
trap 'kill "$pid" $screen 2>/dev/null || true; wait "$pid" 2>/dev/null || true; rm -rf "$work"' EXIT
for i in {1..30}; do
    kill -0 "$pid" 2> /dev/null || { echo 'the game ended before it was seen' >&2; exit 1; }
    if xwininfo -root -tree 2> /dev/null | grep -q '"Harbour Lights"'; then
        echo 'project identity passed'
        exit 0
    fi
    sleep 1
done
exit 1
