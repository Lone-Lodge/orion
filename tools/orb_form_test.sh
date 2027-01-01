#!/usr/bin/env bash
# orb_form_test.sh - every orb and kit says what it is in the same form.
#
# An Orb.toml holds `name`, which is the folder's own, `version` and `description`, one line that no other orb has.
# A pack in packs/ is files and a list, and its `lib.or` is written from that: tools/packs.sh. One of ours says as well its `group`, where one finds it when choosing orbs, and its `layer`: 1 base, 2 what touches the
# computer, 3 the parts of a game, 4 the engine, 5 the tools. An orb uses those of its own layer and below, and a file that
# begins `with engine` the engine too. What breaks that today stands in tools/orb_layers.txt, a list that may only shrink.
# It may also say what it reaches of the computer, `uses = "net"`, see orbs/orion_reach.
# What an orb uses stands in its `use` lines and nowhere else: a list beside them was kept by hand,
# read by nothing, and wrong in 19 of 90. The compiler's own parts, `orion_*`, are left out.
set -u
cd "$(dirname "$0")/.."

red="$(for dir in orbs/*/ kits/*/ packs/*/; do
    dir="${dir%/}"; orb="${dir##*/}"
    case "$orb" in (orion_*) continue ;; esac
    ls "$dir"/*.or > /dev/null 2>&1 || continue
    [ -f "$dir/Orb.toml" ] || { echo "$dir has no Orb.toml"; continue; }
    [ -f "$dir/README.md" ] || echo "$dir has no README.md"
    tr -d '\r' < "$dir/Orb.toml" | awk -v at="$dir/Orb.toml" -v orb="$orb" -v ours="${dir%%/*}" '
        /^name = "/ { if ($0 != "name = \"" orb "\"") print at ": the name is not the folder'"'"'s, " orb; name = 1; next }
        /^version = "[0-9]+\.[0-9]+\.[0-9]+"$/ { version = 1; next }
        /^description = ".+"$/ { description = 1; next }
        /^uses = ".+"$/ { next }
        ours == "orbs" && /^group = "[A-Z][a-z]+"$/ { group = 1; next }
        ours == "orbs" && /^layer = [1-5]$/ { layer = 1; next }
        /^[ \t]*(#.*)?$/ { next }
        { print at ": `" $0 "` does not belong here"; if (/^\[/) exit }
        END { if (!name) print at ": no name"; if (!version) print at ": no version as 1.2.3"; if (!description) print at ": no description"
            if (ours == "orbs" && !group) print at ": no group"; if (ours == "orbs" && !layer) print at ": no layer" }'
done
grep -h '^description' orbs/*/Orb.toml kits/*/Orb.toml packs/*/Orb.toml | tr -d '\r' | sort | uniq -d | sed 's/$/ stands in two orbs/')"

# Who says "proven by" something names a test or a file that is there. The bash of a Mac needs both brackets of a `case` in here.
there="$(grep -hoE '(define |^)test_[A-Za-z0-9_]+' orbs/*/*.or kits/*/*.or packs/*/*.or tests/*/*.or | sed 's/define //'; ls tests/suite/tests | sed 's/\.or$//')"
red="$red$(grep -oE 'proven by [A-Za-z0-9_./]+' orbs/*/*.or kits/*/*.or | sed 's|:proven by |: |; s|\.$||' | sort -u | awk '{ print $2, $1 }' | while read -r what where; do
    case "$what" in
        (test_*) printf '%s\n' "$there" | grep -qx "${what%.or}" || echo "$where there is no $what" ;;
        (*/*) [ -e "$what" ] || echo "$where there is no $what" ;;
    esac
done)"

# Who uses what lies above it.
above="$(awk '
    FNR == 1 { split(FILENAME, at, "/"); orb = at[2]; engine = 0; if (orb ~ /^orion_/) nextfile }
    { sub(/\r$/, "") }
    FILENAME ~ /Orb.toml$/ { if (/^layer = /) layer[orb] = $3; next }
    /^with (engine|no main)/ { engine = 1; next }
    /^(public )?use [a-z0-9]/ {
        used = $1 == "public" ? $3 : $2; sub(/[^a-z0-9_].*/, "", used)
        most = engine && layer[orb] < 4 ? 4 : layer[orb]
        if (used in layer && layer[used] > most) print orb, used
    }' orbs/*/Orb.toml orbs/*/*.or | sort -u)"
known="$(grep -v '^#' tools/orb_layers.txt | tr -d '\r' | sort -u)"
red="$red$(comm -23 <(printf '%s\n' "$above") <(printf '%s\n' "$known") | sed '/^$/d; s/\([^ ]*\) \(.*\)/orbs\/\1 uses `\2`, which lies in a layer above it/')"
red="$red$(comm -13 <(printf '%s\n' "$above") <(printf '%s\n' "$known") | sed '/^$/d; s/\(.*\)/tools\/orb_layers.txt: `\1` is mended, take the line out/')"

red="$red$(bash tools/packs.sh --check)"

if [ -n "$red" ]; then printf '%s\n' "$red" | sed 's/^/  FAIL  /'; exit 1; fi
echo "orb form ok"
