#!/usr/bin/env bash
# combo_test.sh - compile every PAIR of language features in one program.
#
# Why pairs: the suite tests features one at a time, and that is exactly how a
# real bug survived it. Generic call-site instantiation had a passing test, and
# it was broken by the presence of ANY closure elsewhere in the file - because
# the lambda pass rebuilt every declaration and dropped the field the generics
# depended on. Each feature worked. The pair did not, and nothing looked at
# pairs.
#
# Each feature below contributes a known integer. A generated program is
# feature A's declarations + feature B's, and a main that sums their
# contributions; the expected total is the sum of the two values, so a wrong
# ANSWER fails as loudly as a compile error.
#
#   bash tools/combo_test.sh          # all pairs
#   bash tools/combo_test.sh guard    # only pairs involving a feature
#
# Exit code is the number of failing combinations.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# The compiler recurses deep; Windows reserves stack in the exe (/STACK),
# POSIX raises it here - without this, arm64 macOS segfaulted SILENTLY on
# the deepest compiles (closure combos) while linux squeaked by on 8 MB.
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) LIBM="" ;;
    *) LIBM="-lm"; ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
ORION="$ROOT/dist/orion.exe"
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"
RT="$ROOT/runtime/orion_rt.c"
FILTER="${1:-}"
[ -x "$ORION" ] || { echo "no dist/orion.exe - bash tools/bootstrap.sh"; exit 1; }

WORK="$ROOT/dist/.combo"
rm -rf "$WORK"; mkdir -p "$WORK"

# ---- the features -----------------------------------------------------
# feat <name> <uses> <value> <<'ORION' … declarations … ORION
# then the contribution expression on the CONTRIB line.
FEATURES=""
feat() {
    local name="$1" uses="$2" value="$3" contrib="$4"
    printf '%s\n' "$uses" > "$WORK/$name.uses"
    printf '%s\n' "$value" > "$WORK/$name.value"
    printf '%s\n' "$contrib" > "$WORK/$name.contrib"
    cat > "$WORK/$name.decls"
    FEATURES="$FEATURES $name"
}

feat closure "" 15 "cmb_apply(cmb_adder(), 5)" <<'ORION'
define cmb_apply(f: function(number) -> number, x: number) -> number:
    f(x)

define cmb_adder() -> function(number) -> number:
    k = 10
    (n): n + k
ORION

feat generic "" 4 "length(keep(cmb_words(), cmb_is_long)[0])" <<'ORION'
define cmb_words() -> [text]:
    ["aa", "bbbb", "cc"]

define cmb_is_long(s: text) -> truth:
    length(s) > 3
ORION

feat iflet "" 10 "cmb_iflet(CmbOpt.Some(4))" <<'ORION'
type CmbOpt: Some(number), None

define cmb_iflet(o: CmbOpt) -> number:
    edit score = 0
    if let Some(v) = o:
        if v is 4:
            score = score + 10
    score
ORION

feat defer_ "" 3 "cmb_defer()" <<'ORION'
define cmb_note(n: number) -> number:
    prev = if slot_has("cmb:trace") then slot_get_number("cmb:trace") else 0
    slot_set("cmb:trace", prev * 10 + n)
    n

define cmb_defer() -> number:
    defer cmb_note(1)
    cmb_note(3)
ORION

feat effect_ "" 7 "perform CmbAsk.n(7)" <<'ORION'
effect CmbAsk:
    n: (x: number) -> number

handle CmbAsk.n(x: number) -> number:
    resume(x)
ORION

feat task "tasks" 12 "await(spawn(cmb_worker, 4))" <<'ORION'
define cmb_worker(n: number) -> number:
    edit total = 0
    loop i in 0 until n:
        total = total + i
        yield_now()
    total + 6
ORION

feat mapt "" 5 "length(get(cmb_map(), \"greeting\"))" <<'ORION'
define cmb_map() -> table of text:
    {"greeting": "hello"}
ORION

feat bitwise "" 8 "12 & 10" <<'ORION'
ORION

feat tuple "" 7 "cmb_tuple()" <<'ORION'
define cmb_tuple() -> number:
    pair = (7, "seven")
    a, b = pair
    if length(b) is 5 then a else 0
ORION

feat spread "" 9 "cmb_spread()" <<'ORION'
type CmbPoint: x: number, y: number

define cmb_spread() -> number:
    p = CmbPoint{x: 1, y: 2}
    q = CmbPoint{..p, x: 9}
    if q.y is 2 then q.x else 0
ORION

feat guard "" 3 "cmb_guard(500)" <<'ORION'
define cmb_guard(x: number) -> number:
    choose x:
        n if n > 100 then 3
        n if n > 10 then 2
        _ then 1
ORION

feat interp "" 5 "length(cmb_interp())" <<'ORION'
define cmb_interp() -> text:
    a = 1
    b = 2
    "sum={a + b}"
ORION

# ---- generate + run every pair ----------------------------------------

check_pair() {
    local a="$1" b="$2" name src want TO code got
    name="${a}__${b}"
    src="$WORK/$name.or"
    want=$(( $(cat "$WORK/$a.value") + $(cat "$WORK/$b.value") ))
    {
        for u in $(cat "$WORK/$a.uses") $(cat "$WORK/$b.uses"); do echo "use $u"; done | sort -u
        echo ""
        cat "$WORK/$a.decls"
        echo ""
        cat "$WORK/$b.decls"
        echo ""
        echo "define main() -> number:"
        echo "    x = $(cat "$WORK/$a.contrib")"
        echo "    y = $(cat "$WORK/$b.contrib")"
        echo "    x + y"
    } > "$src"

    # macOS has no `timeout` (coreutils calls it gtimeout) - a bare call
    # made EVERY pair "fail" there with command-not-found.
    TO="$(command -v timeout || command -v gtimeout || true)"
    code=0
    ${TO:+"$TO" 60} "$ORION" "$src" "$WORK/$name.ll" "--lib=$ROOT/orbs" "$ROOT/orbs" > "$WORK/$name.log" 2>&1 || code=$?
    if [ "$code" -ne 0 ]; then
        # Print what the log actually holds: signal names on macOS
        # ("Abort trap: 6") match no error-grep, and an empty tail with
        # a bare exit code is still more to debug by than nothing.
        printf "  %-24s COMPILE FAILED (exit %s)\n" "$name" "$code"
        sed 's/^/      | /' "$WORK/$name.log" | tail -4
        [ -s "$WORK/$name.log" ] || echo "      | (empty log: killed by a signal before printing)"
        echo FAIL >> "$WORK/results"; return 0
    fi
    if ! "$CLANG" "$WORK/$name.ll" "$RT" $LIBM -o "$WORK/$name.exe" >> "$WORK/$name.log" 2>&1; then
        printf "  %-24s LINK FAILED\n" "$name"
        echo FAIL >> "$WORK/results"; return 0
    fi
    "$WORK/$name.exe" > /dev/null 2>&1
    got=$?
    if [ "$got" = "$want" ]; then
        echo ok >> "$WORK/results"
    else
        printf "  %-24s WRONG ANSWER: expected %s, got %s\n" "$name" "$want" "$got"
        echo FAIL >> "$WORK/results"
    fi
}
export -f check_pair
export ROOT ORION CLANG WORK RT LIBM

: > "$WORK/results"
for a in $FEATURES; do
    for b in $FEATURES; do
        [ "$a" \< "$b" ] || continue
        case "$FILTER" in
            "") ;;
            *) case "$a$b" in *"$FILTER"*) ;; *) continue ;; esac ;;
        esac
        echo "$a $b"
    done
done > "$WORK/pairs"
[ -s "$WORK/pairs" ] || { echo "  no feature matches: $FILTER"; exit 1; }
JOBS=$(( $(getconf _NPROCESSORS_ONLN) / 2 )); [ "$JOBS" -gt 16 ] && JOBS=16; [ "$JOBS" -lt 1 ] && JOBS=1
xargs -P "$JOBS" -n 2 bash -c 'check_pair "$1" "$2"' _ < "$WORK/pairs" \
    || { echo "  a worker died before it could answer"; exit 1; }
pass=$(grep -c ok "$WORK/results"); fail=$(grep -c FAIL "$WORK/results")

rm -rf "$WORK"
echo
if [ "$fail" = "0" ]; then
    echo "  combos: all $pass pairs ok"
else
    echo "  combos: $fail of $((pass + fail)) FAILED"
fi
exit "$fail"
