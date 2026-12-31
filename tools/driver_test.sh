#!/usr/bin/env bash
# driver_test.sh - the compiler by itself, `orion file.or [what] [orb folders]`: what it tells
# the tools (touched, covers, the language server, compile_bench), and what it says
# when it is asked wrongly.
#
#   bash tools/driver_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
ORION="$ROOT/dist/orion.exe"
[ -x "$ORION" ] || { echo "build first: bash tools/bootstrap.sh"; exit 1; }
work="$ROOT/dist/.drivertest"
rm -rf "$work"; mkdir -p "$work/orbs/shown" "$work/orbs/far" "$work/sweep/swept"; cd "$work" || exit 1
bad=0
# An orb that hands on another, and one that lies in a folder that is only swept.
printf 'public define base_of() -> number: 15\n' > orbs/far/lib.or
printf 'public use far\npublic define twice(x: number) -> number: x * 2\n' > orbs/shown/lib.or
printf 'public define from_swept() -> number: 7\n' > sweep/swept/lib.or
cat > a.or <<'ORION'
use shown
use swept

type Point: across: number, held: list of text, found: table of number, more: maybe Point
type Tile: empty, wall(number)
most = 4

define area(p: Point, f: function(number) -> number = twice) -> number: f(p.across) * most
define main() -> number:
    p = Point{across: 1, held: [], found: {}, more: none}
    area(p) + base_of() + from_swept()
ORION

says() { # label, a whole line that must be there
    case "$out" in *"$2"*) ;; *) echo "  FAIL $1: no \`$2\` in"; printf '%s\n' "$out" | head -12; bad=1 ;; esac
}
# The compiler ends with -1, which is 255 to a shell and 127 to that of Windows.
no=255; case "$(uname -s)" in (MINGW*|MSYS*|CYGWIN*) no=127 ;; esac
ends() { [ "$code" = "$2" ] || { echo "  FAIL $1: ended with $code, not $2"; bad=1; }; }
asked() { out="$("$ORION" "$@" 2>&1 | tr -d '\r'; exit "${PIPESTATUS[0]}")"; code=$?; }

asked a.or symbols "$ROOT/orbs" --scan sweep; ends symbols 0
says symbols 'TYPE Point|across:number,held:[text],found:table<number>,more:'
says symbols 'SUM Tile|empty,wall|'
says symbols 'CONST most||'
says symbols 'FN area|p:Point,f:fn|number|'
says symbols 'FN base_of||number|far'
asked a.or orbs "$ROOT/orbs" --scan sweep; ends orbs 0
for orb in shown far swept; do says orbs "ORB $orb"; done
# A name the program has from C is its own, and brings no orb that has one like it.
printf 'external define twice(x: int) -> int\ndefine main() -> number: twice(2)\n' > c.or
asked c.or orbs "$ROOT/orbs"; ends "a name from C" 0
case "$out" in *"ORB shown"*) echo "  FAIL a name from C: brought an orb of that name"; bad=1 ;; esac
# A name that two orbs have: the program says which.
mkdir -p orbs/again; printf 'public define twice(x: number) -> number: x + x\n' > orbs/again/lib.or
printf 'use shown\nuse again\ndefine main() -> number: twice(2)\n' > d.or
asked d.or d.ll "$ROOT/orbs" --scan sweep; ends "a name of two orbs" $no; says "a name of two orbs" 'say which in the call'
rm -r orbs/again
asked a.or refs "$ROOT/orbs" --scan sweep; ends refs 0
says refs 'a.or:11:1:area:prog__area'
says refs 'FIELD a.or:8:75:across:Point:0'
[ ! -e refs ] || { echo "  FAIL refs: wrote a file"; bad=1; }
asked a.or places "$ROOT/orbs" --scan sweep; ends places 0
says places 'IN private area a.or:8:'
says places 'AT a.or:11:'
asked a.or a.ll "$ROOT/orbs" --scan sweep --perf --reals; ends "a program" 0
says perf 'PERF total_ms='
says perf ' ms_per_kloc='
[ -s a.ll ] || { echo "  FAIL a program: nothing written"; bad=1; }

asked; ends "nothing asked" $no; says "nothing asked" 'usage: orion <input.or>'
asked a.or a.wasm; ends "a page" 1; says "a page" 'is built with `orbit web a.or`'
asked gone.or a.ll; ends "no such file" $no; says "no such file" 'cannot read `gone.or`'
asked a.or gone/a.ll "$ROOT/orbs" --scan sweep; ends "nowhere to write" $no; says "nowhere to write" 'write failed'
asked a.or b.ll "$ROOT/orbs"; ends "an orb that is not there" $no; says "an orb that is not there" 'swept'
[ ! -e b.ll ] || { echo "  FAIL after an error a program was written"; bad=1; }

[ "$bad" = 0 ] && { echo "driver_test: ok"; cd "$ROOT" && rm -rf "$work"; }
exit $bad
