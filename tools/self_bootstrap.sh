#!/usr/bin/env bash
# self_bootstrap.sh - rebuild orion.exe using orion.exe itself.
#
#   orion.exe  bundle.or -> stage1.ll  ->  clang + orion_rt.c  ->  a draft
#   the draft  bundle.or -> stage2.ll         (the fixpoint check)
#   stage1.ll == stage2.ll  =>  install orion_new.exe as orion.exe
#
# Cross-platform: the compiler ALWAYS emits a Windows target triple (the
# setjmp/longjmp effect ABI is pinned to it). On Linux/Mac we retarget each
# emitted .ll to the host before clang links it - same trick as
# bootstrap_from_ll.sh. On a fresh non-Windows clone, run bootstrap_from_ll.sh
# first to get an initial dist/orion.exe from the seed, then run this.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORION="$ROOT/dist/orion.exe"
DIST="$ROOT/dist"
RT="$ROOT/runtime/orion_rt.c"
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"

# --- host detection: pick target triple + datalayout mangling + link flags ---
# The seed/emitted .ll carries a Windows COFF triple (mangling `e-m:w`). ELF
# (Linux) wants `e-m:e`, Mach-O (Mac) wants `e-m:o`. Windows links natively so
# no retarget. The deep-recursing compiler needs a big stack: Windows reserves
# it at link time (/STACK); POSIX raises it at run time (ulimit).
HOST_OS="$(uname -s 2>/dev/null || echo unknown)"
RETARGET=1
STACK_LINK=""
case "$HOST_OS" in
    Linux)
        HOST_TRIPLE="x86_64-unknown-linux-gnu"; MANGLE="e" ;;
    Darwin)
        if [ "$(uname -m)" = "arm64" ]; then
            HOST_TRIPLE="arm64-apple-macosx"
        else
            HOST_TRIPLE="x86_64-apple-macosx"
        fi
        MANGLE="o" ;;
    MINGW*|MSYS*|CYGWIN*|Windows*)
        # The compiler needs the same UTF-8 code page as everything orbit
        # links, or the UTF-8 paths orbit hands it read back as cp1252
        # (see runtime/orion.manifest). Dash-prefixed so MSYS leaves it alone.
        RETARGET=0; STACK_LINK="-Xlinker /STACK:268435456 -Xlinker -MANIFEST:EMBED -Xlinker -MANIFESTINPUT:$ROOT/runtime/orion.manifest" ;;
    *)
        # Unknown POSIX-ish host: assume ELF/Linux conventions.
        HOST_TRIPLE="x86_64-unknown-linux-gnu"; MANGLE="e" ;;
esac
# Raise the stack for the compiler's deep recursion on POSIX hosts (no-op on
# Windows, where /STACK handles it). Best-effort: unlimited on Linux, the hard
# max on Mac (which caps main-thread stack well below unlimited).
if [ "$RETARGET" = "1" ]; then
    ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true
fi

# Link an emitted .ll into a native compiler exe. On POSIX the .ll carries a
# Windows triple, so link from a RETARGETED COPY - the original .ll stays
# Windows-triple, which is what the stage1==stage2 fixpoint diff compares (the
# compiler always re-emits the Windows triple, so both sides must keep it).
# The sed is portable across GNU and BSD sed (no in-place -i, which differ).
# The compiler that is kept is linked with -O2 (override with OPT=-O0), which makes it about
# 1.7x faster and takes clang 80 s. The ones on the way to it, which compile one file each,
# are drafts: -O0 links in 3 s, and what they emit is the same to the byte.
OPT="${OPT:--O2}"
link_stage() {
    local OPT="${3:-$OPT}"
    if [ "$RETARGET" = "1" ]; then
        # Keep a .ll extension - clang dispatches on it to detect LLVM IR.
        sed -e "2s#e-m:w#e-m:${MANGLE}#" \
            -e "3s#x86_64-pc-windows-msvc[0-9.]*#${HOST_TRIPLE}#" \
            "$1" > "$1.host.ll"
        "$CLANG" $OPT "$1.host.ll" "$RT" -lm -o "$2"
        rm -f "$1.host.ll"
    else
        "$CLANG" $OPT "$1" "$RT" $STACK_LINK -o "$2"
    fi
}

# The same with -O2, in parts and on all cores: a third of the time. The draft that writes itself
# builds what cuts it (tools/split.or), and if any of that fails it is linked whole.
link_in_parts() {
    local work="$DIST/.parts" jobs; jobs="$(getconf _NPROCESSORS_ONLN)"
    [ "$jobs" -gt 1 ] || return 1
    rm -rf "$work"; mkdir -p "$work"
    "$DIST/orion_draft.exe" "$ROOT/tools/split.or" "$work/split.ll" "$ROOT/orbs" "--lib=$ROOT/orbs" > "$work/log" 2>&1 || return 1
    local whole="$1"
    if [ "$RETARGET" = 1 ]; then
        for file in "$work/split.ll" "$1"; do
            sed -e "2s#e-m:w#e-m:${MANGLE}#" -e "3s#x86_64-pc-windows-msvc[0-9.]*#${HOST_TRIPLE}#" "$file" > "$work/host.ll"
            if [ "$file" = "$1" ]; then whole="$work/whole.ll"; mv "$work/host.ll" "$whole"; else mv "$work/host.ll" "$file"; fi
        done
    fi
    "$CLANG" -O1 -w "$work/split.ll" "$ROOT/runtime/orion_cli.c" "$RT" "$ROOT/runtime/net_min.c" $STACK_LINK $([ "$RETARGET" = 0 ] || echo -lm) -o "$work/split.exe" >> "$work/log" 2>&1 || return 1
    "$work/split.exe" "$whole" "$work/part" >> "$work/log" 2>&1 || return 1
    export CLANG OPT
    ls "$work"/part*.ll | xargs -P "$jobs" -I{} bash -c '"$CLANG" $OPT -w -c "$1" -o "${1%.ll}.o"' _ {} >> "$work/log" 2>&1 || return 1
    "$CLANG" $OPT -w "$work"/part*.o "$RT" $STACK_LINK $([ "$RETARGET" = 0 ] || echo -lm) -o "$2" >> "$work/log" 2>&1 || return 1
    rm -rf "$work"
}

echo "==> host: $HOST_OS (retarget=$RETARGET triple=${HOST_TRIPLE:-native})"
[ -x "$ORION" ] || { echo "no dist/orion.exe - bootstrap from the seed first: bash tools/bootstrap_from_ll.sh"; exit 1; }

echo "==> bundling orbs"
bash "$ROOT/tools/bundle_orbs.sh" >/dev/null
BUNDLE="$DIST/orion_self_bundled.or"

echo "==> stage 1: current orion.exe compiles the bundle"
"$ORION" "$BUNDLE" "$DIST/orion_stage1.ll" "--lib=$ROOT/orbs"

# The compiler that is here already, when it writes itself: nothing to link or compare.
made_of() { bash "$ROOT/tools/made_of.sh" "$1" "$RT"; }
if [ "$(made_of "$DIST/orion_stage1.ll")" = "$(cat "$DIST/orion.made" 2>/dev/null)" ]; then
    rm -f "$DIST/orion_stage1.ll"
    echo "==> SUCCESS: orion.exe is what this source makes, nothing to rebuild"
    exit 0
fi

# The old compiler may write the new source otherwise than the new one does: what is
# wanted is a compiler that writes itself. One round when only its text changed, two when
# what it emits did.
was=1
for now in 2 3; do
    echo "==> stage $now: the compiler of stage $was compiles the bundle"
    link_stage "$DIST/orion_stage$was.ll" "$DIST/orion_draft.exe" -O0
    "$DIST/orion_draft.exe" "$BUNDLE" "$DIST/orion_stage$now.ll" "--lib=$ROOT/orbs"
    if cmp -s "$DIST/orion_stage$was.ll" "$DIST/orion_stage$now.ll"; then
        echo "==> it writes itself: linking it with $OPT"
        link_in_parts "$DIST/orion_stage$now.ll" "$DIST/orion_new.exe" || { echo "==> not in parts, see dist/.parts/log"; link_stage "$DIST/orion_stage$now.ll" "$DIST/orion_new.exe"; }
        "$DIST/orion_new.exe" "$BUNDLE" "$DIST/orion_stage$was.ll" "--lib=$ROOT/orbs" > /dev/null
        cmp "$DIST/orion_stage$was.ll" "$DIST/orion_stage$now.ll" || { echo "==> FAILED: $OPT changes what the compiler writes, orion.exe NOT replaced"; exit 1; }
        mv -f "$DIST/orion_new.exe" "$ORION"
        made_of "$DIST/orion_stage$now.ll" > "$DIST/orion.made"
        rm -f "$DIST"/orion_stage[123].ll "$DIST/orion_draft.exe"
        echo "==> SUCCESS: orion.exe rebuilt, self-hosted, fixpoint reached at stage $now"
        exit 0
    fi
    was=$now
done
echo "==> FAILED: still diverging (stage2 != stage3) - non-deterministic compile, orion.exe NOT replaced"
exit 1
