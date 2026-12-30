#!/usr/bin/env bash
# A host, somebody over UDP and a web page over a WebSocket play in one world, each a
# program of its own, and come to the same; and the page is had from the host too.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
cp "$ROOT/tests/wire/meet.or" "$work"
cd "$work" || exit 1
port=$((20000 + ($$ + 7000) % 20000))
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
"$ORBIT" build meet.or > /dev/null 2>&1 || { echo "  FAIL  it does not build"; exit 1; }
exe=./meet; [ -f "$exe" ] || exe=./meet.exe
page=yes
if ! node -e 'process.exit(typeof WebSocket === "function" ? 0 : 1)' 2>/dev/null; then
    page=no; echo "  page: SKIP this node has no WebSocket"
elif ! "$ORBIT" web meet.or > web.txt 2>&1; then
    page=no; echo "  page: SKIP nothing here builds for the web"
fi
mkdir web
echo "a page" > web/index.html
"$exe" host "$port" web > host.txt 2>&1 & host=$!
trap 'kill "$host" 2>/dev/null; rm -rf "$work"' EXIT
for _i in $(seq 50); do grep -q open host.txt && break; sleep 0.1; done
"$exe" join "127.0.0.1:$port" 7 > guest.txt 2>&1 & guest=$!

if [ $page = yes ]; then
    node "$ROOT/tests/wire/page.js" meet.wasm orion_host.js "ws://127.0.0.1:$port" 4 > page.txt 2>&1 || wrong "the page: $(cat page.txt)"
    node -e '
      const at = "http://127.0.0.1:" + process.argv[1];
      Promise.all([fetch(at + "/").then((a) => a.text()), fetch(at + "/meet.or").then((a) => a.status)])
        .then(([text, code]) => process.exit(text === "a page\n" && code === 404 ? 0 : 1), () => process.exit(1));' "$port" || wrong "the page is not had from the host, or more than it is"
fi
wait "$guest"
kill "$host" 2> /dev/null; wait "$host" 2> /dev/null

# Of the steps that two have made a number of, all have to be the same, and there must be some.
alike() {
    local both=0 k
    for k in $(grep -o '[0-9]*:[0-9]*' "$1"); do
        case " $(grep -o "\b${k%%:*}:[0-9]*" host.txt) " in
            "  ") ;;
            *" $k "*) both=$((both + 1)) ;;
            *) wrong "$1 is in another world than the host at step ${k%%:*}" ;;
        esac
    done
    [ $both -ge 1 ] || wrong "$1 and the host have nothing in common: $(cat "$1") / $(cat host.txt)"
    grep -q "strayed 0" "$1" || wrong "$1 strayed"
}
alike guest.txt
[ $page = no ] || alike page.txt
# Of two hundred ports all but one are taken for pages and free for datagrams, as in the rows that Windows keeps.
if command -v python3 > /dev/null && unshare -rn sh -c 'echo "40000 40199" > /proc/sys/net/ipv4/ip_local_port_range' 2> /dev/null; then
    cat > any.or <<'OR'
use wire
define main() -> number:
    edit opened = 0
    loop _i in 0 until 20:
        edit w = open_wire(0)
        if w.why is "": opened += 1
        close_wire(edit w)
    20 - opened
OR
    cat > taken.py <<'PY'
import socket, subprocess, sys
held = []
for port in range(40000, 40200):
    if port != 40150:
        held.append(socket.socket())
        held[-1].bind(("0.0.0.0", port))
        held[-1].listen()
sys.exit(subprocess.run(["./any"]).returncode)
PY
    "$ORBIT" build any.or > any.txt 2>&1 || wrong "it does not build: $(cat any.txt)"
    unshare -rn sh -c 'echo "40000 40199" > /proc/sys/net/ipv4/ip_local_port_range; python3 -I taken.py' > any.txt 2>&1; missed=$?
    [ $missed = 0 ] || wrong "no port was found $missed times of 20 though one was free: $(cat any.txt)"
fi
[ $fail = 0 ] && echo "wire: a host, a guest$([ $page = no ] || echo " and a page") came to the same world"
exit $fail
