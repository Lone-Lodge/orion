#!/usr/bin/env bash
# example_check.sh - docs that cannot lie, all the way down.
#
# Every `example EXPR` line in an orb is a CLAIM (`example double(21) is 42`).
# This extracts them, wraps those of an orb in one probe program (`use <orb>` + a
# function for each claim), compiles it with the real compiler and RUNS it. When
# anything is wrong with that, each claim gets a program of its own, which says
# which it is. A false example fails the gate exactly like a failing test.
# It also reports how many public defines still lack an example - the
# mandatory-coverage ratchet tightens as the stdlib gets documented.
#
#   bash tools/example_check.sh
#   ONLY="flat ui" bash tools/example_check.sh    # these orbs
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# The compiler recurses deep; Windows reserves stack in the exe (/STACK),
# POSIX raises it here - without this, arm64 macOS segfaulted SILENTLY on
# the deepest compiles (closure combos) while linux squeaked by on 8 MB.
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) : ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
ORION="$ROOT/dist/orion.exe"
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"
WORK="$ROOT/dist/.examples"
rm -rf "$WORK"; mkdir -p "$WORK"
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) LIBM="" ;;
    *) LIBM="-lm" ;;
esac

# Runs one probe. Parallel, so every file it touches carries the probe's name.
run_probe() {
    local name="$1" probe="$WORK/$1.or" ll="$WORK/$1.ll" exe="$WORK/$1.exe" rc
    if ! "$ORION" "$probe" "$ll" "$ROOT/orbs" > "$WORK/$name.log" 2>&1; then
        printf "  %-28s COMPILE FAILED\n" "$name"; echo FAIL >> "$WORK/fails"
        return 0
    fi
    # -lm: the num orb's transcendentals need libm on Linux. NOT on
    # Windows - lld-link then demands an m.lib that does not exist.
    if ! "$CLANG" "$ll" "$WORK/cli.o" "$WORK/rt.o" $LIBM -o "$exe" > /dev/null 2>&1; then
        printf "  %-28s LINK FAILED\n" "$name"; echo FAIL >> "$WORK/fails"
        return 0
    fi
    # Windows sometimes refuses to execute an exe for a moment after it is
    # written (126 = cannot execute). That is not the example being false,
    # so tell the two apart and give the file a breath before believing it.
    chmod +x "$exe" 2>/dev/null || true
    "$exe"; rc=$?
    if [ "$rc" -eq 126 ]; then sleep 1; "$exe"; rc=$?; fi
    if [ "$rc" -ne 0 ]; then
        printf "  %-28s FALSE: %s\n" "$name" "$(sed -n 3p "$probe")"
        echo FAIL >> "$WORK/fails"
    fi
    echo x >> "$WORK/count"
}

# probe orb number claim...: the program for these claims. It answers 0 when it came to
# the end and all of them hold.
probe() {
    local orb="$1" n="$2" i; shift 2
    echo "use $orb"
    for i in "$@"; do
        printf 'define claim_%s_holds() -> truth:\n    if %s:\n        true\n    else:\n        false\n' "$n" "$i"
        n=$((n + 1))
    done
    echo "define main() -> number:"
    n=$((n - $#))
    for i in "$@"; do echo "    if not claim_${n}_holds(): return 1"; n=$((n + 1)); done
    echo '    print_line("all claims asked")'
    echo "    0"
}

# All claims of an orb at once, and one by one if that does not go well.
run_orb() {
    local orb="$1" all="$WORK/$1_all" claims=() line n=0
    while IFS= read -r line; do claims+=("$line"); done < "$WORK/$orb.claims"
    probe "$orb" 1 "${claims[@]}" > "$all.or"
    if "$ORION" "$all.or" "$all.ll" "$ROOT/orbs" > "$all.log" 2>&1 \
        && "$CLANG" "$all.ll" "$WORK/cli.o" "$WORK/rt.o" $LIBM -o "$all.exe" > /dev/null 2>&1 \
        && "$all.exe" > "$all.out" 2>&1 && grep -q "all claims asked" "$all.out"; then
        for line in "${claims[@]}"; do echo x; done >> "$WORK/count"
        return 0
    fi
    for line in "${claims[@]}"; do
        n=$((n + 1))
        printf 'use %s\ndefine main() -> number:\n    if %s:\n        0\n    else:\n        1\n' "$orb" "$line" > "$WORK/${orb}_$n.or"
        run_probe "${orb}_$n"
    done
}
export -f run_probe probe run_orb
export ROOT ORION CLANG WORK LIBM

"$CLANG" -c "$ROOT/runtime/orion_cli.c" -o "$WORK/cli.o" 2>/dev/null \
    && "$CLANG" -c "$ROOT/runtime/orion_rt.c" -o "$WORK/rt.o" 2>/dev/null \
    || { echo "  runtime failed to compile"; exit 1; }

# Who says "proven by" something names a test or a file that is there. The bash of a Mac needs both brackets of a `case` in here.
grep -hoE '(define |^)test_[A-Za-z0-9_]+' "$ROOT"/orbs/*/*.or "$ROOT"/kits/*/*.or "$ROOT"/tests/*/*.or | sed 's/define //' > "$WORK/tests_there"
(cd "$ROOT/tests/suite/tests" && ls | sed 's/\.or$//') >> "$WORK/tests_there"
unproven=$(grep -oE 'proven by [A-Za-z0-9_./]+' "$ROOT"/orbs/*/*.or "$ROOT"/kits/*/*.or | sed "s|^$ROOT/||; s|:proven by |: |; s|\.$||" | sort -u | while read -r where what; do
    case "$what" in
        (test_*) grep -qx "${what%.or}" "$WORK/tests_there" || echo "  $where there is no $what" ;;
        (*/*) [ -e "$ROOT/$what" ] || echo "  $where there is no $what" ;;
    esac
done)
[ -z "$unproven" ] || { echo "$unproven"; echo "  examples: what is said to prove these is not there"; exit 1; }

. "$ROOT/tools/orb_files.sh"
fail=0; count=0; nodoc=0; excused=0
for orbdir in "$ROOT"/orbs/*/ "$ROOT"/kits/*/; do
    orb=$(basename "$orbdir")
    is_orb "${orbdir%/}" || continue
    lib="$WORK/$orb.whole"; cat $(orb_files "${orbdir%/}") > "$lib"
    # Coverage counts the STDLIB - the orbs a user writes against. The
    # compiler's own orbs (orion_*) are internals: they are covered by the
    # test suite and the fixpoint, not by user-facing examples, and counting
    # them made the number say nothing.
    # Per FUNCTION, not per file: a public define is covered when its own body
    # carries an `example`, and excused when it carries `# no example: reason`.
    # Some functions cannot have one honestly - they write files, run commands,
    # sleep, print, or need a live peer - and those are proven by TESTS. Making
    # the excuse explicit is what lets "uncovered" mean "could and should, but
    # doesn't", i.e. a number that can actually reach zero.
    case "$orb" in orion_*) : ;; *)
        read -r c_pub c_ex c_no <<EOF
$(awk '
    /^public define / { if (started) { if (!has) miss++ } started=1; has=0; pub++; next }
    /^define |^external define |^type |^public type / { if (started) { if (!has) miss++; started=0 } next }
    started && /^[[:space:]]*example / { has=1; ex++ }
    started && /^[[:space:]]*# no example:/ { has=1; no++ }
    END { if (started && !has) miss++; print pub+0, ex+0, no+0 }
' "$lib")
EOF
        # A `# no example:` marker counts whether it sits INSIDE the body or on
        # the line just above the signature - both read naturally, so both are
        # accepted (the short form `define f() = expr` has no body to put it in).
        missing=$(awk '
            /^public define / { if (started && !has) miss++; started=1; has=(prev_marker?1:0); prev_marker=0; next }
            /^define |^external define |^type |^public type / { if (started && !has) { miss++ }; started=0; prev_marker=0; next }
            /^[[:space:]]*# no example:/ { prev_marker=1; if (started) has=1; next }
            started && /^[[:space:]]*example / { has=1 }
            { prev_marker=0 }
            END { if (started && !has) miss++; print miss+0 }
        ' "$lib")
        nodoc=$((nodoc + missing))
        excused=$((excused + c_no))
    ;; esac
    sed -n 's/^[[:space:]]*example //p' "$lib" > "$WORK/$orb.claims"
    case " ${ONLY:-$orb} " in *" $orb "*) ;; *) rm "$WORK/$orb.claims"; continue ;; esac
    [ ! -s "$WORK/$orb.claims" ] || echo "$orb" >> "$WORK/asked"
done
[ -f "$WORK/asked" ] || { echo "  examples: none in $ONLY"; exit 0; }
JOBS=$(getconf _NPROCESSORS_ONLN); [ "$JOBS" -gt 16 ] && JOBS=16
xargs -P "$JOBS" -I{} bash -c 'run_orb {}' < "$WORK/asked" \
    || { echo "  a worker died before it could answer"; exit 1; }
count=$( [ -f "$WORK/count" ] && wc -l < "$WORK/count" || echo 0 )
fail=$( [ -f "$WORK/fails" ] && wc -l < "$WORK/fails" || echo 0 )
echo "  examples: $count ran, $fail false/broken; $nodoc stdlib define(s) uncovered, $excused excused (proven by tests)"
claims=$(cat "$WORK"/*.claims | wc -l)
[ "$fail" != 0 ] || [ "$count" -eq "$claims" ] || { echo "  only $count of $claims were asked"; exit 1; }
[ "$fail" = "0" ]
