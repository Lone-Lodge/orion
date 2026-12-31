#!/usr/bin/env bash
# covers_test.sh - does a program built with ORION_COVERS tell which lines of it have run, each
# once, and does the page that shows it read that right?
#
#   bash tools/covers_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/dist/.covers_test"
rm -rf "$ROOT/dist/.covers_test"; mkdir -p "$WORK"
cd "$WORK"
# `never`, the way out at 9, what is done if it is 0 or 1, the -1, and "two".
MISSED="12:25 17:19 19:39 4:29= 9:17="
export LC_ALL=C
fail() { echo "covers_test: FAIL - $1"; exit 1; }

cat > prog.or <<'ORION'
type kind: one, two, many(number)

define small(n: number) -> number:
    if n > 3 then n * 2 else -1

define said(k: kind) -> text:
    choose k:
        one then "one"
        two then "two"
        many(n) then "n {n}"

define never(x: number): print_line("{x}")

define main() -> number:
    if small(arguments_given()) is 10: print_line(said(kind.one))
    loop i in 0 until 3:
        if i is 9: return 4
        print_line(said(many(i)))
    if small(5) is 0 or small(5) is 1: never(1)
    0

define arguments_given() -> number: length(arguments()) + length(loop _i in 0 until 4: collect nowhere)

nowhere = kind.one
ORION

"$ROOT/dist/orbit.exe" run prog.or > plain.txt 2>&1 || { cat plain.txt; fail "it does not run"; }
for turn in 1 2; do ORION_COVERS="$WORK/ran" "$ROOT/dist/orbit.exe" run prog.or > told.txt 2>&1; done
cmp -s plain.txt told.txt || fail "it says something else when it is asked what ran"

# Line and column, and `=` after a way out that is only a value.
tr -d '\r' < ran | sort > ran.txt
[ "$(uniq -d ran.txt | wc -l | tr -d ' ')" = 0 ] || fail "a place is told of twice"
"$ROOT/dist/orion.exe" prog.or places "$ROOT/orbs" "--lib=$ROOT/orbs" | tr -d '\r' | sed -n 's/^AT \(prog\.or:.*\)/\1/p' | sort > all.txt
missing="$(comm -23 all.txt ran.txt | sed 's/prog.or://' | tr '\n' ' ')"
[ "$missing" = "$(printf '%s\n' $MISSED | sort | tr '\n' ' ')" ] || fail "never run should be: $MISSED, and it says: $missing"
echo "  a program: $(comm -12 all.txt ran.txt | wc -l | tr -d ' ') of $(wc -l < all.txt | tr -d ' ') places ran, and the others are the right ones"

# A page tells the same to who plays it in node.
if command -v node > /dev/null && command -v wasm-ld > /dev/null; then
    ORION_COVERS="$WORK/page.build" ORION_COVERS_PAGES=1 "$ROOT/dist/orbit.exe" web prog.or --quick > page.txt 2>&1 || { cat page.txt; fail "it does not build for a page"; }
    page="$WORK/page"
    [ "$(uname -s)" = Linux ] || [ "$(uname -s)" = Darwin ] || page="$(cygpath -m "$page")"
    ORION_COVERS="$page" node --require "$ROOT/tools/covers_page.js" "$ROOT/tools/wasm_run.js" prog.wasm > page.txt 2>&1 || { cat page.txt; fail "the page does not run"; }
    grep '^prog.or:' page | sort > page.txt
    grep '^prog.or:' ran.txt | cmp -s - page.txt || fail "a page tells something else than the program"
fi

# What only a shader comes to is told of by who writes the shader.
cat > drawn.or <<'ORION'
use shader

define tint(p: Vec4) -> Vec4:
    if p.x > 1: return p
    vec4(0, 0, 0, 1)

define main() -> number: if length(shader_of(tint)) > 0 then 0 else 1
ORION
ORION_COVERS="$WORK/card" "$ROOT/dist/orbit.exe" run drawn.or > drawn.txt 2>&1 || { cat drawn.txt; fail "a shader does not build when it is asked what ran"; }
said="$(tr -d '\r' < card | sed -n 's/^drawn.or://p' | sort | tr '\n' ' ')"
[ "$said" = "4:16~ 4:4~ 5:4~ 7:25 " ] || fail "in a shader: $said"

# What asks the tests of an orb is not the orb.
said="$(printf '%s\n' "/a/../orbs/water/sea.or:3:4=" "/a/../orbs/water/__tests_sea.or:3:4" | bash "$ROOT/tools/covers.sh" --names)"
[ "$said" = "orbs/water/sea.or:3:4=" ] || fail "a test beside the orb is not counted for it: $said"

# The page, with the tests that stand in it, and what makes its file.
for name in covers_view covers; do
    mkdir -p "$name/src" "$name/dist"
    echo "made 1a2b3c 2026-12-28" > "$name/dist/covers.txt"
    printf '[package]\nname = "%s"\nversion = "0.0.1"\n' "$name" > "$name/Orbit.toml"
    cp "$ROOT/tools/$name.or" "$name/src/main.or"
done
(cd covers_view && "$ROOT/dist/orbit.exe" test) > view.log 2>&1 || { tail -20 view.log; fail "the page reads it wrong"; }
grep -q "test_what_is_missing_is_found" view.log || { tail -20 view.log; fail "the tests of the page did not run"; }
"$ROOT/dist/orion.exe" covers/src/main.or covers.ll "$ROOT/orbs" "--lib=$ROOT/orbs" > covers.log 2>&1 || { cat covers.log; fail "tools/covers.or does not build"; }
echo "  the page: ok"
echo "covers_test: ok"
