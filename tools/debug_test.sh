#!/usr/bin/env bash
# debug_test.sh - debugger v1, end to end. Proves: `orbit debug` builds with
# the call trail and a trapped run (index out of range here) prints the last
# calls newest-first; breakpoint() reports its enclosing function and, with
# stdin at EOF, continues instead of hanging; a plain `orbit run` of the same
# program prints NO trail (the instrumentation is opt-in).
#
# stdin comes from /dev/null on purpose: on a terminal breakpoint() waits for
# Enter, which is right for a human and wrong for a gate.
#
#   bash tools/debug_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$ROOT/dist/.dbgtest"
rm -rf "$WORK"; mkdir -p "$WORK"
fail() { echo "debug_test: FAIL - $1"; exit 1; }

cat > "$WORK/prog.or" <<'EOF'
define inner(n: number) -> number:
    breakpoint()
    xs = [1, 2, 3]
    at(xs, n)

define middle(n: number) -> number:
    inner(n + 2)

define main() -> number:
    a = middle(0)
    b = middle(5)
    a + b
EOF

cd "$WORK"
"$ORBIT" debug prog.or < /dev/null > debug.txt 2>&1
code=$?
[ "$code" = "70" ] || fail "traced run should trap with 70, got $code"
grep -q 'breakpoint in `inner`' debug.txt || fail "breakpoint did not name its function"
grep -q 'last 5 call(s), newest first' debug.txt || fail "no call trail printed"
grep -q 'list index 7 out of range' debug.txt || fail "the trap itself is missing"
# newest-first: the line right after the trap's trail header is `inner`
after=$(grep -A1 'last 5 call(s)' debug.txt | sed -n 2p)
echo "$after" | grep -q 'inner' || fail "trail is not newest-first (got: $after)"

"$ORBIT" run prog.or < /dev/null > plain.txt 2>&1
code=$?
[ "$code" = "70" ] || fail "plain run should still trap with 70, got $code"
grep -q 'last 5 call(s)' plain.txt && fail "untraced run printed a trail"
grep -q 'breakpoint in' plain.txt || fail "breakpoint() should still report in an untraced run"

# Every stop says where in the source it happened, without a debug build.
stops() {
    printf 'define at_place(n: number) -> number:\n    t: table of number = {"a": n}\n    edit xs = [1, 2]\n    require length(xs) is 2 and has(t, "a")\n    %b\n\ndefine main() -> number:\n    at_place(0)\n' "$1" > stop.or
    "$ORBIT" run stop.or < /dev/null > stop.txt 2>&1
    grep -q "$2.*stop\.or:5:" stop.txt || fail "\`$1\` does not say line 5: $(tail -1 stop.txt)"
}
stops 'xs[n + 9]' 'list index 9'
stops 'xs[n + 9] = 1\n    xs[0]' 'list index 9'
stops 't["b{n}"]' 'no key'
stops '7 // n' 'zero'
stops '7 % n' 'zero'
stops '9223372036854775807 + (n + 1)' '9223372036854775807 + 1 does not fit'
stops '-9223372036854775807 - (n + 2)' 'does not fit'
stops '4611686018427387904 * (n + 2)' 'does not fit'
stops '1 << (n + 64)' 'cannot shift by 64'
stops 'to_whole(1000000000000000000000000000000.0 + n)' 'whole'

# Too deep recursion names the function and where it stands.
printf 'define helper(n: number) -> number:\n    n + 1\n\ndefine down(n: number, step: number) -> number:\n    if n is 0 then 0 else helper(down(n - step, step)) %% 7\n\ndefine main() -> number:\n    down(1000000000, 1)\n' > deep.or
"$ORBIT" run deep.or < /dev/null > deep.txt 2>&1
code=$?
[ "$code" = "70" ] || fail "too deep recursion should stop with 70, got $code"
grep -q 'too deep recursion in `down` at .*deep\.or:4:' deep.txt || fail "too deep recursion does not say where: $(tail -1 deep.txt)"

echo "  debugger: trail on trap + breakpoint + opt-in instrumentation all hold"
