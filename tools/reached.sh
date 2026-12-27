#!/usr/bin/env bash
# reached.sh file... - does the compiler still take each of these programs and orbs?
#
# Read and checked, not linked or run: that is what a changed name or type breaks far away,
# and it costs seconds where a build costs minutes. A gate of `tools/gates.sh --touched`.
set -u
cd "$(dirname "$0")/.."
export ROOT="$PWD" WORK="$PWD/dist/.reached"
rm -rf "$WORK"; mkdir -p "$WORK"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;; esac
one() {
    local out="$WORK/$(echo "$1" | tr / _)" lib="--lib=$ROOT/orbs"
    # An orb is read whole, a program with what it uses of each orb, as `orbit build` does.
    case "$1" in orbs/*|kits/*) lib="" ;; esac
    if "$ROOT/dist/orion.exe" "$1" "$out.ll" "$ROOT/orbs" "$ROOT/kits" $lib > "$out.log" 2>&1; then rm -f "$out.ll"
    else echo "  FAIL  $1"; grep -m 6 ERROR "$out.log" | sed 's/^/        /'; touch "$WORK/red"; fi
}
export -f one
printf '%s\n' "$@" | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'one {}'
[ ! -f "$WORK/red" ] || exit 1
echo "reached: $# programs and orbs, all taken"
