#!/usr/bin/env bash
# fuzz.sh - feed the compiler damaged source and watch how it REACTS.
#
# A fuzzer does not need to know what a program means. It only needs to know
# what a healthy reaction looks like, and for a compiler there are exactly two:
#
#   * it compiles, and what it writes is code that clang takes
#   * it refuses, with an error naming `file:line:col`
#
# Anything else is a finding: a hang, a crash, an internal trap ("list index -1
# out of range"), an error with no location, or silence with no output. Five bugs
# of exactly that shape turned up BY ACCIDENT while writing tests today - an
# unterminated interpolation hole that spun forever, an argument list with no
# no-progress guard, a match arm with no value. This looks for the rest.
#
#   bash tools/fuzz.sh            # 200 mutations, some ten seconds
#   ITERS=5000 bash tools/fuzz.sh # a real hunt
#   SEED=7 bash tools/fuzz.sh     # reproduce a run
#
# Every core takes a share. tools/fuzz_test.sh is the gate, always with the same seed, and
# .github/workflows/hunt.yml looks each night with a new one.
# Findings are kept in dist/.fuzz-findings/ with the input that caused them.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORION="$ROOT/dist/orion.exe"
CORPUS="$ROOT/tests/suite/tests"
ITERS="${ITERS:-200}"
SEED="${SEED:-1}"
# A broken name may be one that `editor` has, and then all of its 51 orbs are read: some 14 s, and more on a busy
# machine. What hangs never answers.
TIMEOUT="${FUZZ_TIMEOUT:-60}"
[ -x "$ORION" ] || { echo "no dist/orion.exe - bash tools/bootstrap.sh"; exit 1; }

WORK="$ROOT/dist/.fuzz"
FIND="$ROOT/dist/.fuzz-findings"
# Both directories: leaving old findings behind made a FIXED hang look like it
# was still there on the next run.
if [ -z "${SHARE:-}" ]; then
    rm -rf "$WORK" "$FIND"; mkdir -p "$WORK" "$FIND"
    # Always eight shares, so that a seed gives the same mutations however many cores there are.
    echo "  fuzzing $ITERS mutations (seed=$SEED)"
    export ITERS SEED
    seq 8 | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} env SHARE={} bash "$0" > "$WORK/said"
    grep -v '^tally ' "$WORK/said" | sort
    awk -v want="$(( (ITERS + 7) / 8 * 8 ))" '/^tally / { all += $2; for (i = 3; i <= NF; i += 2) n[$i] += $(i + 1) }
        END { printf "\n  %d healthy, %d hang, %d crash, %d internal, %d unlocated, %d refused by clang\n", n["ok"], n["hang"], n["crash"], n["internal"], n["unlocated"], n["broken"]
              if (all < want) { print "  only " all " of " want " were tried"; exit 1 }
              exit n["ok"] < all }' "$WORK/said" || { echo "  inputs kept in dist/.fuzz-findings/"; exit 1; }
    rm -rf "$WORK" "$FIND"
    echo "  fuzz: nothing found"
    exit 0
fi
WORK="$WORK/$SHARE"; mkdir -p "$WORK"
RANDOM=$((SEED * 8 + SHARE))
ITERS=$(( (ITERS + 7) / 8 ))
CLANG="${CLANG:-$(command -v clang || echo "C:/Program Files/LLVM/bin/clang.exe")}"

# Characters that mean something to the lexer and parser - the ones most likely
# to put it in a state nobody wrote code for.
CHARS='{}():[]"\|><~,.=-+*/#'"'"

# The same order on every machine.
LC_ALL=C
seeds=()
for f in "$CORPUS"/*.or; do seeds+=("$f"); done
[ "${#seeds[@]}" -gt 0 ] || { echo "no corpus at $CORPUS"; exit 1; }

mutate() {  # $1 = source, $2 = destination
    local src="$1" dst="$2"
    local size lines op pos ch n
    size=$(wc -c < "$src")
    lines=$(wc -l < "$src")
    [ "$size" -lt 8 ] && { cp "$src" "$dst"; return; }
    op=$((RANDOM % 7))
    pos=$((RANDOM % (size - 1)))
    case "$op" in
        0)  # drop one byte
            { head -c "$pos" "$src"; tail -c "+$((pos + 2))" "$src"; } > "$dst" ;;
        1)  # duplicate one byte
            { head -c "$((pos + 1))" "$src"; head -c "$((pos + 1))" "$src" | tail -c 1; tail -c "+$((pos + 2))" "$src"; } > "$dst" ;;
        2)  # cut the file short
            head -c "$pos" "$src" > "$dst" ;;
        3)  # insert a character the parser cares about
            # Not inside $( ): there bash throws dice of its own, and a seed is not the same run twice.
            ch="${CHARS:$((RANDOM % ${#CHARS})):1}"
            { head -c "$pos" "$src"; printf '%s' "$ch"; tail -c "+$((pos + 1))" "$src"; } > "$dst" ;;
        4)  # delete a line
            if [ "$lines" -lt 2 ]; then cp "$src" "$dst"; else
                n=$((RANDOM % lines + 1)); sed "${n}d" "$src" > "$dst"; fi ;;
        6)  # put another of its own words in a word's place: it parses, and means nonsense
            awk -v a="$RANDOM" -v b="$RANDOM" '
                { line[NR] = $0; if ($0 ~ /^ *#/) next
                  rest = $0; off = 0
                  while (match(rest, /"[^"]*"|[A-Za-z_][A-Za-z_0-9]*|[0-9]+/)) {
                      n++; at[n] = NR; from[n] = off + RSTART; len[n] = RLENGTH; word[n] = substr(rest, RSTART, RLENGTH)
                      off += RSTART + RLENGTH - 1; rest = substr(rest, RSTART + RLENGTH) } }
                END { a = a % n + 1; b = b % n + 1; r = at[a]
                      line[r] = substr(line[r], 1, from[a] - 1) word[b] substr(line[r], from[a] + len[a])
                      for (i = 1; i <= NR; i++) print line[i] }' "$src" > "$dst" ;;
        5)  # repeat a line
            if [ "$lines" -lt 2 ]; then cp "$src" "$dst"; else
                n=$((RANDOM % lines + 1)); awk -v n="$n" '{print; if (NR == n) print}' "$src" > "$dst"; fi ;;
    esac
}

hangs=0; crashes=0; internals=0; unlocated=0; broken=0; ok=0
report() {  # $1 = kind, $2 = input, $3 = detail
    local kind="$1" input="$2" detail="$3"
    local keep="$FIND/${kind}_${SHARE}_$(basename "$input")"
    cp "$input" "$keep" 2>/dev/null
    printf "  %-9s %s\n" "$kind" "$detail"
}

for i in $(seq "$ITERS"); do
    seed_file="${seeds[$((RANDOM % ${#seeds[@]}))]}"
    case_file="$WORK/case_$i.or"
    mutate "$seed_file" "$case_file"

    TO="$(command -v timeout || command -v gtimeout || true)"
    out=$(${TO:+"$TO" "$TIMEOUT"} "$ORION" "$case_file" "$WORK/out.ll" "--lib=$ROOT/orbs" "$ROOT/orbs" 2>&1)
    code=$?
    # A damaged name may be one the engine has, and then all of the engine is read with it. That is slow and no hang.
    if [ "$code" = "124" ]; then
        out=$("$TO" $((TIMEOUT * 9)) "$ORION" "$case_file" "$WORK/out.ll" "--lib=$ROOT/orbs" "$ROOT/orbs" 2>&1)
        code=$?
    fi

    if [ "$code" = "124" ]; then
        hangs=$((hangs + 1)); report HANG "$case_file" "$(basename "$seed_file") -> no answer in $((TIMEOUT * 9))s"
        continue
    fi
    # A signal. The compiler's own no is 255.
    [ "$code" -le 128 ] || [ "$code" -gt 160 ] || out="$out Segmentation fault"
    case "$out" in
        *"ACCESS VIOLATION"*|*"Segmentation fault"*)
            crashes=$((crashes + 1)); report CRASH "$case_file" "$(basename "$seed_file")"; continue ;;
    esac
    # The compiler tripping its OWN runtime guard is an internal error: a malformed
    # program deserves a diagnostic, not a trap, and it may come after some.
    trap="$(echo "$out" | grep -v "ERROR" | grep -m1 -oE "^orion: (list index|no key|too deep|division|.*does not fit|.*out of range).*")"
    if [ -n "$trap" ]; then
        internals=$((internals + 1)); report INTERNAL "$case_file" "$(echo "$trap" | cut -c1-200)"; continue
    fi
    if [ "$code" = "0" ]; then
        # Only read, never run: nobody knows what such a program would do.
        if said="$("$CLANG" -c -O0 -Wno-override-module "$WORK/out.ll" -o "$WORK/out.o" 2>&1)"; then ok=$((ok + 1))
        else broken=$((broken + 1)); report BROKEN "$case_file" "$(basename "$seed_file") -> $(echo "$said" | grep -m1 error | sed 's/.*error: //' | cut -c1-90)"; fi
        continue
    fi
    # Rejected: EVERY error must say where. `ERROR at <path>:<line>:<col>` is the
    # healthy shape; `line 0:0` means the node carried no position.
    lost="$(echo "$out" | grep "ERROR" | grep -vE "ERROR at .+\.or:[1-9][0-9]*:[0-9]+")"
    if [ -n "$lost" ]; then
        unlocated=$((unlocated + 1)); report UNLOCATED "$case_file" "$(echo "$lost" | head -1 | cut -c1-70)"
    elif [ -n "$(echo "$out" | grep "orion:")" ]; then
        ok=$((ok + 1))
    else
        internals=$((internals + 1)); report SILENT "$case_file" "exit $code, no message"
    fi
done

echo "tally $ITERS ok $ok hang $hangs crash $crashes internal $internals unlocated $unlocated broken $broken"
