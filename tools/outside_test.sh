#!/usr/bin/env bash
# A game talks with Twitch, TikTok LIVE, Discord and its maker's address, as a program and
# in a page. All of them are tests/outside/services.js: nothing leaves this computer.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
command -v node > /dev/null || { echo "outside: SKIP there is no node"; exit 0; }
work=$(mktemp -d)
cp "$ROOT/tests/outside/reach.or" "$work"
cd "$work" || exit 1
export ORION_PICTURES="$work/pictures" ORION_SAVES="$work/saves" TMPDIR="$work" XDG_RUNTIME_DIR="$work"
served=""
trap 'kill $served 2>/dev/null; rm -rf "$work"' EXIT
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
"$ORBIT" build reach.or > build.txt 2>&1 || { cat build.txt; echo "  FAIL  it does not build"; exit 1; }
exe=./reach; [ -f "$exe" ] || exe=./reach.exe

# serve name: a stand-in of its own, that writes what it is asked in <name>.asked.
serve() {
    node "$ROOT/tests/outside/services.js" "$work" > "$1.asked" 2>&1 & served="$served $!"
    for _i in $(seq 100); do grep -q ^ports "$1.asked" && break; sleep 0.1; done
    read -r _ chat all site name < "$1.asked"
}
# has file row: that row is in the file, once.
has() { [ "$(tr -d '\r' < "$1" | grep -cxF -- "$2")" = 1 ] || { wrong "$1 lacks, or has twice: $2"; tail -40 "$1" | cut -c1-300; }; }

page=yes
if ! node -e 'process.exit(typeof WebSocket === "function" ? 0 : 1)'; then
    page=no; echo "  page: SKIP this node has no WebSocket"
elif ! "$ORBIT" web reach.or > web.txt 2>&1; then
    page=no; echo "  page: SKIP nothing here builds for the web"; cat web.txt
fi
# It says that no turn of its is long, so nothing is built beside it.
serve program
"$exe" "$chat" "$all" "$site" "$name" > program.txt 2>&1 & played=$!
if [ $page = yes ]; then
    serve page
    node "$ROOT/tests/outside/page.js" reach.wasm orion_host.js "$chat" "$all" "$site" > page.txt 2>&1 || wrong "the page stopped"
fi
wait "$played" || wrong "the program stopped"

picture=$(node -e 'console.log(require("crypto").createHash("md5").update(Buffer.from(Array.from({ length: 100000 }, (_, i) => i * 7 % 256))).digest("hex"))')
for who in program page; do
    [ $who = page ] && [ $page = no ] && continue
    has $who.txt 'viewer Viewer{who: "Ronni", did: said, words: "!storm now", many: 1, worth: 0, helps: true, service: "twitch"} storm'
    has $who.txt 'viewer Viewer{who: "ronni", did: gave, words: "Bits", many: 100, worth: 100, helps: false, service: "twitch"} '
    has $who.txt 'viewer Viewer{who: "TestChannel", did: came, words: "", many: 15, worth: 0, helps: false, service: "twitch"} '
    has $who.txt 'viewer Viewer{who: "Åsa", did: said, words: "räksmörgås", many: 1, worth: 0, helps: false, service: "twitch"} '
    has $who.txt 'viewer Viewer{who: "Bo", did: said, words: "rain", many: 1, worth: 0, helps: false, service: "tiktok"}'
    has $who.txt 'viewer Viewer{who: "cilla", did: gave, words: "Rose", many: 3, worth: 3, helps: false, service: "tiktok"}'
    [ "$(grep -c '^viewer' $who.txt)" = 6 ] || wrong "$who.txt has other viewers too"
    has $who.txt 'answer 0 200 true taken|in'
    has $who.txt 'answer 1 404 false not here'
    has $who.txt 'answer 2 0 false true'
    has $who.txt 'answer 3 200 true taken|in'
    has $who.txt 'finished true'
    # The line was lost once and opened again, and the ping was answered each time.
    [ "$(grep -c '^twitch JOIN #lodge' $who.asked)" = 2 ] || wrong "$who did not come back to the channel"
    grep -q '^twitch PONG :tmi.twitch.tv' $who.asked || wrong "$who did not answer the ping"
    has $who.asked 'http POST /letter application/json a "b" \c {"a": "b"}'
    has $who.asked 'http GET /no none - '
    has $who.asked 'http POST /tally text/plain - {"tally":1,"game":"Orion reach test","version":"1","counts":{"fell":1},"measured":{}}'
    has $who.asked "http POST /hook multipart/form-data 4 {\"content\":\"look @everyone\",\"allowed_mentions\":{\"parse\":[]},\"username\":\"Isle\"} $picture"
done
has program.txt 'now listening to lodge on Twitch; listening to TikTok LIVE through TikFinity; '
has program.txt 'quick true'
has program.asked 'tiktok pong there?'
has program.asked 'discord 0 {"v":1,"client_id":"123456789012345678"}'
has program.asked 'discord 1 {"cmd":"SET_ACTIVITY","args":{"pid":"pid","activity":{"type":0,"instance":true,"details":"On the \"island\"","state":"Dag 3 på ön","timestamps":{"start":1000},"party":{"id":"party","size":[1,4]}}}}'
grep -q '^shared saved .*/Orion_reach/a view.png' program.txt && [ "$(wc -c < "pictures/Orion_reach/a view.png")" -eq 100000 ] || wrong "the picture was not saved"
[ -z "$(ls "$work" | grep -E '^(orion-|ori.*tmp)')" ] || wrong "something sent was left on the disk: $(ls "$work")"
[ $page = no ] || { has page.txt 'the phone got a view.png 100000 look'; has page.txt 'shared shared '; }
node "$ROOT/tests/outside/claude.js" "$ROOT/runtime/orion_host.js" > claude.txt 2>&1 || { wrong "the line to Claude"; tail -20 claude.txt; }
[ $fail = 0 ] && echo "outside: a program$([ $page = no ] || echo ", and a page,") heard the viewers, and the services heard it"
exit $fail
