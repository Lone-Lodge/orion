#!/usr/bin/env bash
# count_test.sh - is every value given back, and none while it is still used?
#
# The compiler decides where each value is let go (orbs/orion_count). Two ways to
# get it wrong: too seldom, and memory leaks; too often, and a value is read
# after it is gone. So the smoke suite runs against a runtime built with
# ORION_HEAP_CHECK, where what is given back is never used again and reads as
# nonsense, and with ORION_LEAKS, where a value left at the end is a failure.
# Compiled as `orbit run` does it, without what is not used in the orbs (`--lib`).
# A program with a planted fault of each kind shows that both are seen.
#
#   bash tools/count_test.sh            # every smoke test
#   bash tools/count_test.sh json       # only matching names
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
case "$(uname -s 2>/dev/null || echo Linux)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) TRIPLE=""; MANGLE=""; LINK_ARGS="-Xlinker /STACK:67108864" ;;
    Darwin) MANGLE="o"; LINK_ARGS="-lm"; ulimit -s 65500 2>/dev/null
            if [ "$(uname -m)" = "arm64" ]; then TRIPLE="arm64-apple-macosx"; else TRIPLE="x86_64-apple-macosx"; fi ;;
    *) MANGLE="e"; TRIPLE="x86_64-unknown-linux-gnu"; LINK_ARGS="-lm"; ulimit -s unlimited 2>/dev/null ;;
esac
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"
[ -x "$ROOT/dist/orion.exe" ] || { echo "no dist/orion.exe - bash tools/bootstrap.sh"; exit 1; }
WORK="$ROOT/dist/.counttest"
rm -rf "$ROOT/dist/.counttest"; mkdir -p "$WORK" "$ROOT/tests/suite/dist"   # some tests write there
for part in orion_rt orion_cli net_min; do
    "$CLANG" -c -O1 -DORION_HEAP_CHECK "$ROOT/runtime/$part.c" -o "$WORK/$part.o" 2> "$WORK/$part.log" \
        || { cat "$WORK/$part.log"; exit 1; }
done
# Not `LINK`: the Microsoft linker reads a variable of that name as arguments.
export ROOT WORK CLANG TRIPLE MANGLE LINK_ARGS ORION_LEAKS=1

link_one() { # ll exe
    [ -z "$TRIPLE" ] || { sed -e "1,3s#e-m:w#e-m:${MANGLE}#" -e "1,3s#x86_64-pc-windows-msvc[0-9.]*#${TRIPLE}#" "$1" > "$1.host.ll"; set -- "$1.host.ll" "$2"; }
    "$CLANG" -O1 -Wno-override-module "$1" "$WORK"/*.o $LINK_ARGS -o "$2" > "$2.log" 2>&1
}
check() { # test file: says something only when it is wrong
    local name want got; name="$(basename "$1" .or)"
    want="$(echo "$name" | sed -E 's/^test_([0-9]+).*/\1/')"
    "$ROOT/dist/orion.exe" "$1" "$WORK/$name.ll" "$ROOT/orbs" "--lib=$ROOT/orbs" --quiet > "$WORK/$name.log" 2>&1 || { echo "$name  does not compile"; return; }
    link_one "$WORK/$name.ll" "$WORK/$name.exe" || { grep -q 'undefined\|unresolved' "$WORK/$name.exe.log" && echo "$name  needs more than this links" || echo "$name  does not link"; return; }
    (cd "$ROOT/tests/suite" && "$WORK/$name.exe" > "$WORK/$name.out" 2>&1 < /dev/null); got=$?
    grep -q '^orion: left behind:' "$WORK/$name.out" && { echo "$name  $(grep '^orion: left behind:' "$WORK/$name.out" | tr '\n' ' ')"; return; }
    [ "$got" = "$((want % 256))" ] || echo "$name  answered $got, and said: $(tail -n 5 "$WORK/$name.out" | tr '\r\n' '  ' | cut -c1-300)"
    rm -f "$WORK/$name".*
}
export -f link_one check

TESTS="$(find "$ROOT/tests/suite/tests" -name "test_*.or" -name "*${1:-}*")"
[ -n "$TESTS" ] || { echo "no test matches: $1"; exit 1; }
printf '%s\n' "$TESTS" | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'check {}' > "$WORK/wrong"

# The planted faults: one drop too few, one too many.
printf 'define main() -> number:\n    length("text {length(arguments)}")\n' > "$WORK/fault.or"
"$ROOT/dist/orion.exe" "$WORK/fault.or" "$WORK/fault.ll" --quiet > /dev/null
main_drop='/define i64 @orion_main/,/^}/{/call void @orion_drop/'
sed "${main_drop}d;}" "$WORK/fault.ll" > "$WORK/few.ll"
sed "${main_drop}p;}" "$WORK/fault.ll" > "$WORK/many.ll"
link_one "$WORK/few.ll" "$WORK/few.exe"; "$WORK/few.exe" 2>&1 | grep -q 'left behind' || echo "a value left behind is not seen" >> "$WORK/wrong"
link_one "$WORK/many.ll" "$WORK/many.exe"; "$WORK/many.exe" 2>&1 | grep -q 'after it was given back' || echo "a value given back too soon is not seen" >> "$WORK/wrong"

if [ -s "$WORK/wrong" ]; then sort "$WORK/wrong" | sed 's/^/  /'; echo "  count: $(wc -l < "$WORK/wrong") wrong"; exit 1; fi
echo "  count: every value given back, none too soon"
