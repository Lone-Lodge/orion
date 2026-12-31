#!/usr/bin/env bash
# `orbit run --record`: what a program measures, counts and says, as text at its end and as a
# file for ui.perfetto.dev.
set -eu
cd "$(dirname "$0")/.."
work=dist/.record_test
rm -rf "$work"
mkdir -p "$work"
cat > "$work/wolves.or" <<'OR'
define main() -> number:
    loop turn in 0 until 10:
        measure "step":
            loop parallel i in 0 until 4:
                measure "one wolf": _ = i * 2
        log_number("wolves awake", turn)
        loop i in 0 until 20: log_warn("wolf {i} is stuck", at: vec3(1, 2, 3))
        log_turn()
    log_debug("nobody sees this")
    log_error("the well is dry")
    0
OR
(cd "$work" && ../../dist/orbit.exe run --record wolves.or > out.txt 2> err.txt) || { cat "$work"/*.txt; exit 1; }
fail=0
# says what is wanted, in which file
says() { grep -qE "$1" "$work/$2" || { echo "  record: FAIL nothing says \"$1\" in $2"; cat "$work/$2"; fail=1; }; }
says 'warn wolves  wolf 0 is stuck at 1, 2, 3  wolves.or:7:' out.txt
says '195 more from wolves.or:7:' out.txt
says 'seconds, 10 pictures' err.txt
says '^  step .* 1\.0$' err.txt
says 'one wolf' err.txt
says 'wolves awake .* 9\.00$' err.txt
says 'memory, MB ' err.txt
says 'error wolves  the well is dry' err.txt
says 'wolves.trace' err.txt
if grep -q "nobody sees" "$work"/*.txt; then echo "  record: FAIL debug is shown without being asked for"; fail=1; fi
for name in "one wolf" "wolves awake" "the well is dry" "program"; do
    grep -aq "$name" "$work/wolves.trace" || { echo "  record: FAIL no \"$name\" in the file"; fail=1; }
done
(cd "$work" && ORION_LOG=wolves=debug ../../dist/orbit.exe run wolves.or > debug.txt 2>&1)
says 'debug wolves  nobody sees this' debug.txt
# One picture in fifty has far more to do, more than a busy machine takes from any of the others. Which, what took the time, and in what function is said, and what a change made of it.
cat > "$work/hitch.or" <<'OR'
define work_for(n: number) -> number:
    edit sum = 0
    loop i in 0 until n: sum = wrapped(sum * 31 + i)
    sum

define find_way(turn: number) -> number:
    measure "find paths": a = work_for(if turn % 50 is 40 then HARD else 500000)
    a

define main() -> number:
    edit sum = 0
    loop turn in 0 until 600:
        measure "step": sum = wrapped(sum + find_way(turn))
        measure "draw": sum = wrapped(sum + work_for(DRAWN))
        log_turn()
    abs(sum % 2)
OR
sed 's/DRAWN/1000000/; s/HARD/1000000000/' "$work/hitch.or" > "$work/game.or"
(cd "$work" && ../../dist/orbit.exe run --record game.or > hitch.txt 2>&1) || true
says '^pictures, ms: half within .* 99 of 100 .* longest ' hitch.txt
says ' ms  picture [0-9]*41, at |picture [0-9]*91, at ' hitch.txt
says ' more in find paths +game.or:7:' hitch.txt
if grep -q "where the program was" "$work/hitch.txt"; then
    says ' %  work_for +game.or:' hitch.txt
    says 'from .*main game.or:1[34]' hitch.txt
elif [ "$(uname -s)" = Linux ]; then echo "  record: FAIL it was not looked at"; cat "$work/hitch.txt"; fail=1
fi
for drawn in 1000000 3000000; do
    sed "s/DRAWN/$drawn/; s/HARD/20000000/" "$work/hitch.or" > "$work/game.or"
    (cd "$work" && ../../dist/orbit.exe run --record game.or > hitch.txt 2>&1) || true
done
(cd "$work" && ../../dist/orbit.exe compare game.or > compared.txt 2>&1) || true
says '^  draw .*\+[0-9]+ %  game.or:14:' compared.txt
# A machine that others use too makes it a tenth faster or slower.
if sed -n '/^what is measured/,/^$/p' "$work/compared.txt" | grep -qE "find paths .*[+-]([3-9][0-9]|[0-9]{3,}) %"; then echo "  record: FAIL what did not change is told"; cat "$work/compared.txt"; fail=1; fi
# What holds the memory, what only grows, and what each picture takes and leaves.
cat > "$work/holds.or" <<'OR'
define make_trail(n: number) -> list of number: loop i in 0 until n: collect i * 2

define howl(n: number) -> number: length(loop i in 0 until n: collect "wolf {i} howls at the moon")

define main() -> number:
    kept = make_trail(4000000)
    edit pack: list of list of number = []
    edit said = 0
    loop turn in 0 until 1000:
        pack = append(pack, make_trail(3000))
        said += howl(2000)
        log_turn()
    said + length(kept) + length(pack) - 6001000
OR
(cd "$work" && ../../dist/orbit.exe run --record holds.or > holds.txt 2>&1) || { echo "  record: FAIL what is noted breaks the program"; fail=1; }
if grep -q "where the program was" "$work/holds.txt"; then
    says '^ +(3[0-9]|4[0-9])\.[0-9]+ MB +make_trail +holds.or:1$' holds.txt
    says '^ +(5|6)[0-9]\.[0-9]+ MB +\+[34][0-9]\.[0-9]+  make_trail +holds.or:1$' holds.txt
    says '^ +0\.[1-9][0-9]? MB +howl +holds.or:3$' holds.txt
fi
# A copy in every picture is told apart from what is made, and what is made before the pictures is not in it.
cat > "$work/copies.or" <<'OR'
define marked(rows: list of number, at: number) -> number:
    edit mine = rows
    mine[at] = 7
    length(mine)

define made(n: number) -> number: length(loop i in 0 until n: collect i)

define main() -> number:
    rows = loop i in 0 until 20000: collect i * 300
    edit said = made(9000000)
    loop turn in 0 until 1000:
        said += marked(rows, turn) + made(9000 + turn)
        log_turn()
    said + length(rows) - 38519500
OR
(cd "$work" && ../../dist/orbit.exe run --record copies.or > copies.txt 2>&1) || { echo "  record: FAIL a program that copies"; fail=1; }
if grep -q "where the program was" "$work/copies.txt"; then
    sed -n '/^copied in every/,/^$/p' "$work/copies.txt" > "$work/copied.txt"
    says '^ +0\.[0-9]+ MB +marked +copies.or:2$' copied.txt
    grep -q "made" "$work/copied.txt" && { echo "  record: FAIL what is made is called a copy"; fail=1; }
    sed -n '/^taken and given/,/^$/p' "$work/copies.txt" > "$work/made.txt"
    says '^ +0\.[0-9]+ MB +made +copies.or:6$' made.txt
fi
# What the helpers of a parallel loop do is seen too.
if [ "$(getconf _NPROCESSORS_ONLN)" -gt 1 ]; then
    cat > "$work/cores.or" <<'OR'
define heavy(n: number) -> number:
    edit sum = 0
    loop i in 0 until n: sum = wrapped(sum * 31 + i)
    sum

define main() -> number:
    edit out = loop i in 0 until 64: collect 0
    loop turn in 0 until 300:
        loop parallel i in 0 until 64: out[i] = heavy(100000)
        log_turn()
    abs(out[3] % 1)
OR
    (cd "$work" && ../../dist/orbit.exe run --record cores.or > cores.txt 2>&1) || true
    if grep -q "where the program was" "$work/cores.txt"; then
        says 'what the other cores did' cores.txt
        sed -n '/what the other cores did/,$p' "$work/cores.txt" > "$work/others.txt"
        says ' %  heavy +cores.or:1$' others.txt
    fi
fi
# A program that is looked at while it loads dlls goes on: on Windows whoever asks for the way holds a lock that loading takes too.
mkdir -p "$work/loads"
cat > "$work/loads/loads.c" <<'C'
#if defined(_WIN32)
#include <windows.h>
#include <stdint.h>
int load_and_leave(int ms) {
    static RUNTIME_FUNCTION none[1];
    DWORD began = GetTickCount();
    int n = 0;
    while (GetTickCount() - began < (DWORD)ms) {
        HMODULE it = LoadLibraryA("winmm.dll");
        if (it) FreeLibrary(it);
        for (int i = 0; i < 200; i++) { RtlAddFunctionTable(none, 1, (DWORD64)(uintptr_t)none); RtlDeleteFunctionTable(none); }
        n++;
    }
    return n > 0;
}
#else
int load_and_leave(int ms) { return ms > 0; }
#endif
C
printf '[package]\nname = "loads"\nmain = "loads.or"\n[native]\nlink = "loads.c"\n' > "$work/loads/Orbit.toml"
printf 'external define load_and_leave(ms: int) -> int\ndefine main() -> number: 6 + load_and_leave(4000)\n' > "$work/loads/loads.or"
code=0
(cd "$work/loads" && timeout 100 ../../../dist/orbit.exe run --record loads.or > ../loads.txt 2>&1) || code=$?
[ "$code" = 7 ] || { echo "  record: FAIL a program that loads dlls while it is looked at answers $code"; cat "$work/loads.txt"; fail=1; }
[ "$fail" = 0 ] && echo "  record: ok"
exit "$fail"
