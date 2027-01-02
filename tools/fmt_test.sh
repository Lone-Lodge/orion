#!/usr/bin/env bash
# fmt_test.sh - does `orbit fmt` give one layout, and the same program?
#
#   1. a messy file comes out as it should, and a second run changes nothing;
#   2. a file that cannot be read keeps its layout;
#   3. every orb and orbit itself are formatted, and orbit then compiles to the
#      same code as before, line numbers aside.
#
#   bash tools/fmt_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) : ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
WORK="$ROOT/dist/.fmttest"
rm -rf "$ROOT/dist/.fmttest"; mkdir -p "$WORK/deep/er"
fail=0
check() { # label, then a command that must succeed
    local label="$1"; shift
    if "$@" > "$WORK/log" 2>&1; then printf '  %-44s ok\n' "$label"
    else printf '  %-44s FAILED\n' "$label"; sed 's/^/      /' "$WORK/log" | head -40; fail=$((fail + 1)); fi
}
orbit() { (cd "$WORK" && "$ROOT/dist/orbit.exe" fmt "$1"); }

cat > "$WORK/deep/er/messy.or" <<'ORION'

use   data(hex_encode)
LIMIT=1
SIZES = [
1,2,
    3]
type tile:
  empty
  wall(number,text)
define f(x:number,  y = 2)->number:

   # first
   if x is 1:
      a = -x+1*2     # one
      bc = a   # two
        # further in
      return a - -bc

   # about b
   else if x is(2) :
        return - 1
   b=xs[ 1 ]


   c = if x>1 then 2
   else if x<3 then 4
     else 5
   d = {"a":1,
      "b" : [1,2],
      }
   e = each(xs,(a,b): a+b)
   if a and
     b:
       print("{ a }  #")
   choose x:
     some(v) if v>2 then
         print(v)
     none then 2
     else 3
       # tail
# next
define h(edit xs:list of number,
   by:number):
	k = f(choose xs:
	    1 then 2
	    _ then
	        3
	, 4)
	xs[i] = point{..p , x:~1}
	    k is not (3) and not(4)
# end
ORION
cat > "$WORK/want" <<'ORION'
use data (hex_encode)
LIMIT = 1

SIZES = [
    1, 2,
    3]

type tile:
    empty
    wall(number, text)

define f(x: number, y = 2) -> number:
    # first
    if x is 1:
        a = -x + 1 * 2  # one
        bc = a          # two
        # further in
        return a - -bc

    # about b
    else if x is (2):
        return -1
    b = xs[1]

    c = if x > 1 then 2
        else if x < 3 then 4
        else 5
    d = {"a": 1,
        "b": [1, 2],
    }
    e = each(xs, (a, b): a + b)
    if a and
            b:
        print("{ a }  #")
    choose x:
        some(v) if v > 2 then
            print(v)
        none then 2
        else 3
        # tail

# next
define h(edit xs: list of number,
        by: number):
    k = f(choose xs:
        1 then 2
        _ then
            3
    , 4)
    xs[i] = point{..p, x: ~1}
    k is not (3) and not (4)
# end
ORION
orbit . > /dev/null
check "a messy file in a folder further down" diff "$WORK/want" "$WORK/deep/er/messy.or"
orbit deep/er/messy.or > "$WORK/again"
check "a second run changes nothing" grep -q unchanged "$WORK/again"

printf 'define f():\n   x = [1,2  \n\n\n   y=2\n' > "$WORK/broken.or"
printf 'define f():\n   x = [1,2\n\n   y=2\n' > "$WORK/broken.want"
orbit broken.or > /dev/null
check "a file that cannot be read keeps its layout" diff "$WORK/broken.want" "$WORK/broken.or"

printf 'define f():\r\n  x=1\r\n' > "$WORK/crlf.or"
printf 'define f():\r\n    x = 1\r\n' > "$WORK/crlf.want"
orbit crlf.or > /dev/null
check "line ends stay as they were" cmp "$WORK/crlf.want" "$WORK/crlf.or"

# The code of a program, without what names a line in the source: the place a stop
# prints, and the length and hash that the text of it begins with.
code_of() { # orbs, program
    "$ROOT/dist/orion.exe" "$2" "$WORK/out.ll" "$1" --quiet > "$WORK/compile" 2>&1 || { cat "$WORK/compile"; return 1; }
    sed -E -e 's/\[[0-9]+ x i8\]/[]/g' -e '/:[0-9]+:[0-9]+\\00"/s/c".*[^0-9](:[0-9]+:[0-9]+)\\00"/PLACE/' "$WORK/out.ll" | sed -E -e 's/:[0-9]+:[0-9]+/:L/g' -e '/:L\\0A  asks:/s/c"(\\[0-9A-F]{2}){16}/c"/'
}
mkdir -p "$WORK/tree/tools"
cp -r "$ROOT/orbs" "$WORK/tree/orbs"
cp -r "$ROOT/templates" "$WORK/tree/templates"   # orbit has them in it
cp "$ROOT/tools/orbit.or" "$WORK/tree/tools/"
cd "$WORK/tree"
# What tells of its lines (tools/covers.sh) says other lines when the layout is another.
unset ORION_COVERS
code_of orbs tools/orbit.or > "$WORK/before" || fail=$((fail + 1))
cd "$WORK"; orbit tree > "$WORK/tree.log"; cd "$WORK/tree"
check "the orbs were reached" grep -q "orbs/orion_parse/lib.or" "$WORK/tree.log"
code_of orbs tools/orbit.or > "$WORK/after" || fail=$((fail + 1))
check "orbit compiles to the same code" cmp "$WORK/before" "$WORK/after"
cd "$WORK"; orbit tree > "$WORK/tree.log"
check "and is all in one layout" sh -c "! grep formatted '$WORK/tree.log'"

echo
if [ "$fail" = 0 ]; then echo "  fmt: ok"; else echo "  fmt: $fail FAILED"; fi
exit "$fail"
