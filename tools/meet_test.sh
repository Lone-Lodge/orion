#!/usr/bin/env bash
# Two that have a code find each other and play in one world: programs, web pages where
# there is Playwright, and through two home routers where this may make them. Nobody outside
# is asked for anything: tests/meet/helpers.js stands in for the finder and the board.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
command -v node > /dev/null || { echo "meet: SKIP there is no node"; exit 0; }
work=$(mktemp -d)
cp "$ROOT"/tests/meet/* "$work"
cd "$work" || exit 1
helpers=""
trap 'kill $helpers 2>/dev/null; rm -rf "$work"' EXIT
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
"$ORBIT" build play.or > build.txt 2>&1 || { cat build.txt; exit 1; }
exe=play; [ -f $exe ] || exe=play.exe
node helpers.js > outside.txt & helpers=$!
# A busy machine may take its time to start node, and without the ports nobody can meet.
for _i in $(seq 300); do [ -s outside.txt ] && break; sleep 0.1; done
[ -s outside.txt ] || { echo "  FAIL  the helpers did not start in 30 seconds"; exit 1; }
ports=$(head -1 outside.txt | tr -d '\r')

# Of the steps that both have made a number of, all have to be the same, and there must be some.
meets() {
    local host both=0 k
    mkdir "$1"; cd "$1" || exit 1
    "../$exe" invite "$1:$ports" 9 > host.txt 2>&1 & host=$!
    for _i in $(seq 80); do [ -s code.txt ] && break; sleep 0.1; done
    "../$exe" come "$1:$ports" 6 > guest.txt 2>&1
    wait $host
    for k in $(grep -o '[0-9]*:[0-9]*' guest.txt); do grep -q "\b$k\b" host.txt && both=$((both + 1)); done
    [ $both -ge 1 ] && [ $both -eq "$(grep -o '[0-9]*:[0-9]*' guest.txt | wc -l)" ] && grep -q "strayed 0, linked" guest.txt || { echo "  $1: $(cat guest.txt) / $(cat host.txt)"; return 1; }
}
pids=""
for help in none finder code; do meets $help & pids="$pids $!"; done
for it in $pids; do wait "$it" || fail=1; done
if node -e 'require("playwright")' 2> /dev/null && "$ORBIT" web play.or > web.txt 2>&1; then
    pids=""
    for help in none finder code; do node pages.js . "$help:$ports" > "$help.txt" 2>&1 & pids="$pids $!"; done
    for it in $pids; do wait "$it" || { cat none.txt finder.txt code.txt; fail=1; }; done
    said=", also as pages"
else
    said=""; echo "  pages: SKIP no Playwright here, or nothing that builds for the web"
fi
# Windows ends a program that is told to stop without asking it.
kill "$helpers"; wait "$helpers" 2>/dev/null; helpers=""
if grep -q notes outside.txt; then grep -q "[1-9][0-9]* notes, 0 that" outside.txt || wrong "the board could read them: $(tail -1 outside.txt)"; fi
if [ "$(id -u)" = 0 ] && command -v ip > /dev/null && command -v iptables > /dev/null && ip netns add "orion$$" 2> /dev/null; then
    ip netns del "orion$$"
    bash routers.sh "$work" || fail=1
else
    echo "  routers: SKIP only root on Linux may make some"
fi
[ $fail = 0 ] && echo "meet: two met with a code and played in one world$said"
exit $fail
