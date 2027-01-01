#!/usr/bin/env bash
# An AI tool that speaks the Model Context Protocol sees and changes a running game through
# `orbit mcp`, starts one, and gets a picture though it stands in another folder.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
cp "$ROOT"/tests/bridge/harbour.* "$work"
port=$((20000 + $$ % 20000))
sed -i.old "s/usual_port()/$port/" "$work/harbour.or"
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
trap '"$ORBIT" ask "$port" stop > /dev/null 2>&1; sleep 0.5; rm -rf "$work"' EXIT
# A folder as a program of this system writes it.
there="$(cygpath -m "$work" 2>/dev/null || echo "$work")"
call() { printf '{"jsonrpc":"2.0","id":%s,"method":"tools/call","params":{"name":"%s","arguments":%s}}\n' "$1" "$2" "$3"; }
said() { grep "\"id\":$1," "$work/said.txt"; }
holds() { case "$(said "$1")" in *"$2"*) ;; *) wrong "$3: $(said "$1" | cut -c1-400)" ;; esac; }

cd / || exit 1
{
    echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"1"}}}'
    echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
    echo '{"jsonrpc":"2.0","id":2,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
    echo '{"jsonrpc":"2.0","id":3,"method":"tools/list"}'
    call 4 state '{}'
    call 5 start "{\"folder\":\"$there\",\"file\":\"harbour.or\"}"
    call 6 start "{\"folder\":\"$there\",\"file\":\"harbour.or\"}"
    call 7 time '{"how":"pause"}'
    call 8 see '{"path":"harbour.mole"}'
    call 9 change '{"path":"harbour.mole","field":"wall.height","value":5}'
    call 10 add '{"lines":"boat åsa:\n    at = (9, 0, 9)"}'
    call 11 change '{"path":"gull","field":"at","value":"5"}'
    call 12 picture '{}'
    call 13 time '{"how":"step","steps":3}'
    call 14 things '{}'
    call 15 undo '{}'
    call 16 state '{}'
} | "$ORBIT" mcp "$port" 2> "$work/err.txt" | cat > "$work/said.txt"
# `cat` ends when nobody holds on to what it reads, and the game goes on: it may not have been handed it.
[ "$(wc -l < "$work/said.txt" | tr -d ' ')" = 16 ] || wrong "not one line for each that asks: $(wc -l < "$work/said.txt")"
holds 1 '"protocolVersion":"2025-06-18"' "the older beginning"
holds 2 '"supportedVersions":["2026-07-28"' "the newest beginning"
holds 3 '"name":"picture"' "the list of tools"
holds 3 '"name":"watch"' "the tool that films"
holds 4 'no game is running' "without a game"
holds 5 'the game is running' "start"
holds 6 'running already' "start again"
holds 7 'standing still' "pause"
holds 8 'wall = (14, 2)' "see"
holds 9 '"isError":false' "change"
holds 11 '"isError":true' "a wrong value was taken"
holds 12 '"data":"iVBORw0KGgo' "picture"
holds 13 'standing still' "step"
holds 14 'åsa' "a thing that was added"
holds 15 '"isError":false' "undo"
holds 16 "folder: " "the folder"
grep -q "wall = (length: 14, height: 5)" "$work/harbour.scene" || wrong "the change is not in the file"
grep -q "boat åsa" "$work/harbour.scene" && wrong "what was undone is in the file"
# The game goes on when the one who asked is gone.
"$ORBIT" ask "$port" state > /dev/null || wrong "the game ended with the one who started it"
[ "$fail" = 0 ] && echo "  mcp: green" || { cat "$work/err.txt"; tail -20 "$work/build/mcp.log" 2>/dev/null; }
exit "$fail"
