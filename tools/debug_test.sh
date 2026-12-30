#!/usr/bin/env bash
# debug_test.sh - `orbit debug`: a program stops at a line, when a name has a value, at breakpoint()
# and at its own mistake, and says the whole way there with each name. F5 in VS Code is tried by
# talking with lldb as the editor does. An ordinary build stops with its place, and has none of the rest.
#
# Where there is no lldb the first half is left out, and said.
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
type Wolf: name: text, hp: number, at: list of f64

define inner(n: number) -> number:
    breakpoint()
    xs = [1, 2, 3]
    at(xs, n)

define middle(w: Wolf, n: number) -> number:
    inner(n + w.hp)

define main() -> number:
    grey = Wolf{name: "grey", hp: 2, at: [1.5, 2.5]}
    edit sum = 0
    loop i in 0 until 6:
        sum += middle(grey, i)
    sum
EOF

cd "$WORK"
seen() { grep -qF -- "$2" "$1" || { cat "$1"; fail "$3: \`$2\` is not there"; }; }
"$ORBIT" debug --at prog.or:9 --times 1 prog.or < /dev/null > at.txt 2>&1
if grep -q "no lldb here" at.txt; then
    echo "  SKIP orbit debug: no lldb"
else
    seen at.txt 'Wolf{name: "grey", hp: 2, at: [1.5, 2.5]}' "a record"
    seen at.txt "prog.or:15" "who called"
    "$ORBIT" debug --at middle --if 'n > 0' --show w.name prog.or < /dev/null > if.txt 2>&1
    seen if.txt '"grey"' "--show"
    grep -q 'n = 0' if.txt && fail "--if stopped where n is 0"
    "$ORBIT" debug prog.or < /dev/null > trap.txt 2>&1
    [ $? = 70 ] || fail "a program that stops by a mistake should end with 70 in the debugger too"
    seen trap.txt "list index 3 out of range" "the mistake"
    seen trap.txt "xs = [1, 2, 3]" "the names where it stopped"
    seen trap.txt "prog.or:9" "the way there"
    if command -v node > /dev/null; then
        node "$ROOT/tools/vscode/debug.test.js" "$ORBIT" prog.or 13 grey 'name: "grey"' > dap.txt 2>&1 || { cat dap.txt; fail "F5 in VS Code"; }
    fi
fi

"$ORBIT" run prog.or < /dev/null > plain.txt 2>&1
[ $? = 70 ] || fail "plain run should trap with 70"
seen plain.txt 'breakpoint in `inner`' "breakpoint() without a debugger"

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

echo "  debugger: it stops where it is asked to, and says the way there and what everything is"
