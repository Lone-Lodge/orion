#!/usr/bin/env bash
# A program that stops says the whole way there, each function with its line: under `orbit run`, and out of the report of
# a game that was handed out, which has only addresses in it and nothing of whose computer it was made on.
#
#   bash tools/way_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work="$ROOT/dist/.way_test"
rm -rf "$work"; mkdir -p "$work"; cd "$work" || exit 1
[ "$(uname -s)" = Darwin ] && { echo "  SKIP the way to a stop: nothing on a Mac reads it"; exit 0; }
fail() { echo "  way: FAIL $1"; [ -z "${2:-}" ] || cat "$2"; exit 1; }
cat > prog.or <<'OR'
define inner(n: number) -> number:
    xs = [1, 2, 3]
    xs[n]

define middle(n: number) -> number:
    print_line("middle {n}")
    inner(n + 2)

define far(f: function(number) -> number, n: number) -> number: f(n) + 1

define main() -> number:
    far((x: number) -> number: middle(x), 5)
OR
"$ORBIT" run prog.or > said.txt 2>&1; [ $? = 70 ] || fail "it should stop with 70" said.txt
cat > small.or <<'OR'
define worth(xs: list of number, at: number) -> number: xs[at]
define pick(xs: list of number, day: number) -> number: worth(xs, day * 2)
define main() -> number:
    a = pick([3, 1, 2], 1)
    a + pick([3, 1, 2], 4)
OR
"$ORBIT" run small.or > small.txt 2>&1
# An orb has no `main`, and the one it is given to be built has no place to tell.
echo 'define worth(n: number) -> number: n + length(arguments)' > alone.or
"$ORBIT" build alone.or > alone.txt 2>&1 || fail "a file without main does not build" alone.txt
grep -q "  in   " said.txt || { echo "  SKIP the way to a stop: no llvm-symbolizer and no addr2line"; exit 0; }
grep -q "from main .*small.or:5$" small.txt || fail "what is worked out beforehand has no way" small.txt
for row in "in   inner .*prog.or:3$" "from middle .*prog.or:7$" "from far .*prog.or:9$" "from main .*prog.or:12$"; do
    grep -q "$row" said.txt || fail "the way lacks \`$row\`" said.txt
done
cat > deep.or <<'OR'
define down(n: number, step: number) -> number:
    if n is 0 then 0 else 1 + down(n - step, step) % 7

define main() -> number: down(1000000000, 1)
OR
"$ORBIT" run deep.or > deep.txt 2>&1
grep -q "down .*deep.or:2, .* times and more" deep.txt || fail "a function that calls itself should be said once" deep.txt

system=linux; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) system=windows ;; esac
cp "$ROOT/tests/fault/fall.or" .
"$ORBIT" package fall.or $system > package.txt 2>&1 || fail "it was not packaged" package.txt
exe=dist/fall/fall; [ -f $exe ] || exe=dist/fall/fall.exe
grep -aq "$ROOT\|$(basename "$(dirname "$ROOT")")/$(basename "$ROOT")/orbs" $exe && fail "the game says what folder it was made in"
grep -aqE '[a-z_]+\.or:[0-9]+' $exe && fail "the game says what files it is made of"
ORION_SAVES="$work/saves" $exe item > item.txt 2>&1
grep -q 'at #[0-9a-f]\{8\}-[0-9]' item.txt || fail "the game does not say where it stopped" item.txt
"$ORBIT" way saves/Fall_test-faults/last.save > way.txt 2>&1 || fail "the report could not be read" way.txt
for row in "^orion: list index 3" "in   step .*fall.or:20$" "from main .*fall.or:"; do
    grep -q "$row" way.txt || fail "the way in the report lacks \`$row\`" way.txt
done
# Only the number, as somebody reads it aloud.
"$ORBIT" way "$(grep -o '#[0-9a-f]\{8\}-[0-9]*' item.txt | head -1)" > said.txt 2>&1
grep -q "fall.or:20" said.txt || fail "a number alone is not read" said.txt
"$ORBIT" way "is-000000000000 12 34" > none.txt 2>&1 && fail "a game nobody kept was read" none.txt
echo "  way: a stop says the way there, and so does the report of a game that was handed out"
