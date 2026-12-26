#!/usr/bin/env bash
# `--times` tells what each picture's time goes to: a game where one function does nearly all
# the work, in a page and natively, has that one named with nearly all of the time. A game
# that is built without it has nothing of it.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
x=""
trap '[ -z "$x" ] || kill "$x" 2>/dev/null; rm -rf "$work"' EXIT
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }

cat > "$work/mill.or" << 'END'
use gpu

type Mill: turns: number, sum: f32

# Much to do, and called once for each picture.
define grind(m: Mill) -> Mill:
    edit sum = m.sum
    loop i in 0 until 400000:
        sum = sum * 0.5 + sin(i as f32)
        if sum > 1000: sum -= 1000
        if sum < -1000: sum += 1000
    Mill{turns: m.turns + 1, sum: sum}

# Little to do.
define sweep(m: Mill) -> Mill:
    edit sum = m.sum
    loop i in 0 until 400:
        sum = sum * 0.5 + cos(i as f32)
        if sum > 1000: sum -= 1000
        if sum < -1000: sum += 1000
    Mill{turns: m.turns, sum: sum}

define begin(_s: Screen) -> Mill: Mill{turns: 0, sum: 0}

define frame(before: Mill, _s: Screen) -> Mill:
    after = sweep(grind(before))
    background(vec4(clamp(after.sum, 0, 1), 0.5, 0, 1))
    if after.turns > 400: window_close()
    after

define main(): show("Mill", 64, 48, begin, frame)
END

# The function is named, and has most of what the first line says that a picture takes.
judge() {
    awk -v where="$1" '
        /pictures: the program works/ { all = $6 }
        /^ +grind / { grind = $(NF - 2); seen = 1 }
        /^ +sweep / { sweep = $(NF - 2) }
        END { if (!seen || all <= 0 || grind < all * 0.6 || sweep > grind * 0.2) { print "  FAIL  " where ": of " all " ms `grind` has " grind " and `sweep` " sweep; exit 1 } }' "$2" || { fail=1; cat "$2"; }
}

cd "$work" || exit 1
if ! command -v node > /dev/null || ! command -v wasm-ld > /dev/null; then echo "  page: SKIP no node or wasm-ld here"
else
    "$ORBIT" web mill.or --times > web.txt 2>&1 || { cat web.txt; exit 1; }
    node "$ROOT/tools/speed.js" mill.wasm > page.txt || wrong "the page does not run: $(cat page.txt)"
    judge "page" page.txt
    "$ORBIT" web mill.or > web.txt 2>&1
    if node "$ROOT/tools/speed.js" mill.wasm --pictures 5 | grep -q "the program works"; then wrong "a page built without --times is timed"; fi
    # The second pass says that it begins while it still waits for the first, which is done at 10 ms.
    node -e '
        const { passClock } = require(process.argv[1]), clock = passClock({ features: new Set() }), pass = (name) => ({ name, where: "", all: new Set() });
        clock.add([pass("draw"), pass("count")], [0n, 10000000n, 1000000n, 12000000n]);
        const says = [...clock.parts, ["whole", clock.whole]].join(" ");
        if (says !== "draw,10 count,2 whole,12") { console.log(says); process.exit(1); }' "$ROOT/runtime/orion_screen.js" || wrong "waiting on the card is counted twice"
fi

"$ORBIT" build mill.or --times > build.txt 2>&1 || { cat build.txt; exit 1; }
if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ] && command -v Xvfb > /dev/null; then
    Xvfb :86 -screen 0 800x600x24 > /dev/null 2>&1 &
    x=$!
    export DISPLAY=:86
    sleep 1
fi
limit() { if command -v timeout > /dev/null; then timeout "$@"; else perl -e 'alarm shift; exec @ARGV' "$@"; fi; }
limit 60 ./mill > native.txt 2>&1
if [ -f times.txt ]; then judge "native" times.txt; else echo "  native: SKIP $(tail -1 native.txt)"; fi
[ "$fail" = 0 ] && echo "times: ok"
exit "$fail"
