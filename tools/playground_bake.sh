#!/bin/bash
# Bake every Field Guide sample to wasm, so Run works where there is no server.
#
# The playground compiles through `node tools/playground.js`, which shells out
# to the compiler. GitHub Pages has no such thing: the POST landed on a 404
# page and the Run button died on `<html>` is not valid JSON. The samples are
# fixed, so they are compiled here and committed as docs/samples.json; the page
# uses that when the code has not been edited, and asks for the local server
# when it has.
#
# A sample that needs what a page does not have is baked as its error, so the page
# still shows the calm "native only" note rather than nothing at all.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build the compiler first: bash tools/bootstrap.sh"; exit 1; }

OUT="${1:-$ROOT/docs/samples.json}"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

# Same extraction docs_check.sh does: `<code data-or>` blocks, entities decoded.
awk -v dir="$WORK" '
    /<code data-or>/ {
        n++; f = sprintf("%s/%02d.or", dir, n); inblk = 1
        sub(/^.*<code data-or>/, "")
        if (length($0) > 0) print > f
        next
    }
    inblk && /<\/code>/ { sub(/<\/code>.*$/, ""); if (length($0) > 0) print > f; inblk = 0; next }
    inblk { print > f }
' "$ROOT/docs/index.html"

as_json() { python -c 'import json,sys; print(json.dumps(sys.stdin.buffer.read().decode("utf-8").strip()))' | tr -d '\r'; }

n=0; ok=0
{
    echo "["
    first=1
    for f in "$WORK"/*.or; do
        [ -e "$f" ] || continue
        n=$((n + 1))
        sed -e 's/<span class="c">//g' -e 's/<\/span>//g' \
            -e 's/&lt;/</g' -e 's/&gt;/>/g' -e 's/&quot;/"/g' -e 's/&amp;/\&/g' \
            "$f" > "$f.web.or"
        [ $first -eq 1 ] || echo ","
        first=0
        if log=$("$ORBIT" web "$f.web.or" 2>&1); then
            ok=$((ok + 1))
            printf '{"source":%s,"wasm":"%s"}' "$(as_json < "$f.web.or")" "$(base64 < "$f.web.wasm" | tr -d '\n')"
        else
            printf '{"source":%s,"error":%s}' "$(as_json < "$f.web.or")" "$(printf '%s' "$log" | as_json)"
        fi
    done
    echo
    echo "]"
} > "$OUT"
[ -n "$1" ] || cp "$ROOT/runtime/orion_host.js" "$ROOT/docs/orion_host.js"

echo "  playground: $ok of $n samples baked to wasm ($(wc -c < "$OUT") bytes)"
