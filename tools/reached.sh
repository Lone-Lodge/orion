#!/usr/bin/env bash
# reached.sh [file...] - does the compiler still take each of these programs and orbs?
#
# Read and checked, not linked or run: that is what a changed name or type breaks far away,
# and it costs seconds where a build costs minutes. A gate of `tools/gates.sh --touched`,
# which names them in REACHED. SLICE=2/3: the second third of them.
set -u
cd "$(dirname "$0")/.."
export ROOT="$PWD" WORK="$PWD/dist/.reached"
rm -rf "$WORK"; mkdir -p "$WORK"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;; esac
said() { echo "  FAIL  $1"; grep -m 6 -E 'ERROR|error' "$2" | sed 's/^/        /'; touch "$WORK/red"; }
one() {
    local out="$WORK/$(echo "$1" | tr / _)" lib="--lib=$ROOT/orbs" dir="${1%/*}"
    local file="$1"
    # What orbit writes of Orbit.toml, for the programs that hold it.
    if [ -f "$dir/Orbit.toml" ]; then
        cp -R "$dir" "$out"; mkdir -p "$out/build"; file="$out/${1##*/}"
        for part in name title game.config; do echo "# $part" > "$out/build/orbit.$part"; done
    fi
    # An orb is read whole, a program with what it uses of each orb, as `orbit build` does.
    case "$1" in orbs/*|kits/*) lib="" ;; esac
    "$ROOT/dist/orion.exe" "$file" "$out.ll" "$ROOT/orbs" "$ROOT/kits" $lib > "$out.log" 2>&1 || said "$1" "$out.log"
    rm -rf "$out" "$out.ll"
}
export -f one said
[ $# -gt 0 ] || set -- ${REACHED:-}
at="${SLICE:-1/1}"
set -- $(printf '%s\n' "$@" | awk -v at="${at%/*}" -v of="${at#*/}" 'NR % of == at % of')
[ $# -gt 0 ] || { echo "reached: nothing in this share"; exit 0; }
printf '%s\n' "$@" | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'one {}'
[ ! -f "$WORK/red" ] || exit 1
echo "reached: $# programs and orbs, all taken"
