#!/usr/bin/env bash
# `orbit phone`: the page is there for who has the address and for nobody else, over a line a
# phone's browser trusts with its card; it follows the code, and ends when nobody wants it.
# And the launcher, which has a button for it, builds.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
cd "$work" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }

# In a copy: another gate copies tools/launcher meanwhile, and Windows lets nobody read a program that is being written.
built=$(mktemp -d)
cp -r "$ROOT/tools/launcher" "$built/"
"$ORBIT" build "$built/launcher/launcher.or" > launcher.txt 2>&1 & launcher=$!

cat > boat.or <<'END'
use engine

type Parts: at: maybe f32
type Game: at: f32
type Art: made: number

define main():
    play_game(title: "Boat", scene: embed "boat.scene" as Scene<Parts>, file: "boat.scene", fresh: () -> Game: Game{at: 0}, stand: (was: Game, _s: Scene<Parts>) -> Game: was, step: (g: Game, _s: Screen) -> Game: g, prepare: (_s: Screen) -> Art: Art{made: 1}, draw: paint)

define paint(_g: Game, art: Art, _s: Screen) -> Art:
    background(vec4(1, 0.5, 0, 1))
    art
END
printf 'thing boat:\n    at = 0\n' > boat.scene
echo secret > Orbit.toml.pem
mkdir kept; echo 1 > kept/beat
"$ORBIT" phone boat.or --while=kept/beat > said.txt 2>&1 & orbit=$!
trap 'kill "$orbit" "$launcher" 2>/dev/null; wait 2>/dev/null; cd /; rm -rf "$work" "$built"' EXIT
# The builder begins to write what it made just as somebody looks: an empty file is no answer yet.
for _i in $(seq 200); do [ -f build/live/boat_phone/v1.said ] && break; sleep 0.05; done
[ -d build/live/boat_phone ] && : > build/live/boat_phone/v1.made
beats=1
# The first page is built from nothing, beside whatever else the machine does: it gets longer than what comes after it.
until_said() {
    local _i
    for _i in $(seq "${2:-90}"); do
        grep -q "$1" said.txt && return 0
        kill -0 "$orbit" 2>/dev/null || return 1
        beats=$((beats + 1)); echo "$beats" > kept/beat; sleep 1
    done
    return 1
}
if ! until_said "ready 1" 300; then
    if grep -q "on no network" said.txt; then echo "  phone: SKIP this computer is on no network"; exit 0; fi
    cat said.txt build/live/boat_phone/v1.said; echo "  FAIL  no page for a phone"; exit 1
fi
address=$(grep -o 'https://[^ ]*' said.txt | head -1 | tr -d '\r' | sed 's#//[0-9.]*:#//127.0.0.1:#')
door=$(echo "$address" | sed 's#^\(https://[^/]*\)/.*#\1#')

if command -v node > /dev/null; then
    cat > ask.js <<'END'
const https = require('https');
const [, , method, address] = process.argv;
const asked = https.request(address, { method, rejectUnauthorized: false, minVersion: 'TLSv1.3', timeout: 5000 }, (r) => {
  let n = 0;
  r.on('data', (d) => { n += d.length; });
  r.on('end', () => console.log(r.statusCode, n > 0));
});
asked.on('timeout', () => asked.destroy(new Error('no answer')));
asked.on('error', (e) => console.log(e.message));
asked.end();
END
    # It is wanted all the while: a slow machine takes more than its 15 seconds for all of these.
    is() { local got; beats=$((beats + 1)); echo "$beats" > kept/beat; got=$(node ask.js "$1" "$2"); [ "${got:0:3}" = "$3" ] || wrong "$1 $2 gives $got, not $3$(kill -0 "$orbit" 2>/dev/null || echo ', for orbit phone has ended')"; }
    is GET "$address" 200
    is GET "${address}boat.wasm" 200
    is GET "$door/" 404
    is GET "$door/boat.wasm" 404
    is GET "$door/aaaaaaaa/boat.wasm" 404
    is GET "${address}boat.or" 404
    is GET "${address}Orbit.toml.pem" 404
    is GET "${address}..%2Fboat.or" 404
    is PUT "${address}boat.scene" 404
else
    echo "  phone: skip the answers, no node here"
fi

# What the program is made of is followed.
sed -i.old 's/0.5, 0, 1/0.2, 0, 1/' boat.or
until_said "ready 2" || wrong "new code does not reach the phone"

# On Windows it cannot be taken away in the moment that `orbit phone` reads it.
for _i in $(seq 20); do rm -f kept/beat 2>/dev/null && break; sleep 0.1; done
for _i in $(seq 50); do kill -0 "$orbit" 2>/dev/null || break; sleep 0.1; done
kill -0 "$orbit" 2>/dev/null && wrong "it goes on when nobody wants the page"
[ "$fail" = 0 ] || cat said.txt

wait "$launcher" || { cat launcher.txt; wrong "the launcher does not build"; }
[ "$fail" = 0 ] && echo "  phone: the page is served, kept to who has its address, follows the code and ends"
exit "$fail"
