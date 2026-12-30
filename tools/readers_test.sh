#!/usr/bin/env bash
# What a game reads that somebody else has written, talks, quests, rules, films, tunes, models, pictures, sounds, letters over the net,
# is read hurt some thousand times each. A fault may be told, but nothing may stop the program or go on for ever.
#
#   bash tools/readers_test.sh                 # all of them, always the same hurts
#   bash tools/readers_test.sh film            # one
#   FROM=9000 MANY=100000 bash tools/readers_test.sh film      # others, and more
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
work="$ROOT/dist/.readers"
rm -rf "$work"; mkdir -p "$work"; cp tests/readers/readers.or "$work/"; cd "$work"
"$ROOT/dist/orbit.exe" build readers.or > build.log 2>&1 || { cat build.log; echo "readers: FAIL, it does not build"; exit 1; }
program=./readers; [ -f "$program" ] || program=./readers.exe
from="${FROM:-0}" many="${MANY:-1000}"
export program from many work
# A Mac has no `timeout`.
limit() { if command -v timeout > /dev/null; then timeout "$@"; else perl -e 'alarm shift; exec @ARGV' "$@"; fi; }
one() {
    # Whoever hangs says as little as whoever stops.
    limit 120 "$program" "$from" $((from + many)) "$1" ../.. > "$1.txt" 2>&1 && { tail -1 "$1.txt"; exit 0; }
    grep -m1 "cannot be read when nothing" "$1.txt" && exit 1
    at="$(grep -E "^$1 [0-9]+$" "$1.txt" | tail -1 | cut -d' ' -f2)"
    for n in $(seq "${at:-$from}" $((${at:-$from} + 16))); do
        limit 10 "$program" "$n" $((n + 1)) "$1" ../.. > last.txt 2>&1 && continue
        echo "  FAIL $1 $n stops the program, or takes more than ten seconds: $work/hurt.$1"
        grep -v "^$1 " last.txt | head -5
        exit 1
    done
    echo "  FAIL $1 took more than two minutes"; exit 1
}
export -f one limit
printf '%s\n' ${*:-talk quests goods minds rules props brains config film tune bones model png jpg wav ogg letter saved json squeezed pattern zip asked} | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'one {}' || exit 1
echo "readers: ok"
