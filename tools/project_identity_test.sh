#!/usr/bin/env bash
# Exercise the same generated game on disk and on the web.
set -euo pipefail
orbit="$(cd "$(dirname "$0")/.." && pwd)/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
"$orbit" new ferry
cd ferry
sed -i '/^title =/d' Orbit.toml
printf '\n[native]\ntitle = "NOT_FOR_DISTRIBUTION"\n' >> Orbit.toml
cat > probe.or <<'ORION'
define main():
    print_line(embed  "build/orbit.title")
ORION
"$orbit" run probe.or | grep -Fx ferry
sed -i '/^name =/a title = "Harbour Lights"' Orbit.toml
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
"$orbit" package ferry.or linux web
mkdir ../away
cd ../away
tar xzf ../ferry/dist/*linux.tar.gz
unzip -q ../ferry/dist/*web.zip -d page
grep -q '<title>Harbour Lights</title>' page/ferry/index.html
grep -q 'Harbour Lights' page/ferry/page.webmanifest
if grep -aFq NOT_FOR_DISTRIBUTION ferry/ferry page/ferry/index.html; then exit 1; fi
export ORION_SAVES="$PWD/saves"
ferry/ferry &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; rm -rf "$work"' EXIT
for i in {1..30}; do
    if xwininfo -root -tree | grep -q '"Harbour Lights"'; then
        kill -0 "$pid"
        echo 'project identity passed'
        exit 0
    fi
    sleep 1
done
exit 1
