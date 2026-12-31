#!/usr/bin/env bash
# orb_form_test.sh - every orb and kit says what it is in the same form.
#
# An Orb.toml holds `name`, which is the folder's own, `version` and `description`, one line that no other orb has.
# It may also say what it reaches of the computer, `uses = "net"`, see orbs/orion_reach.
# What an orb uses stands in its `use` lines and nowhere else: a list beside them was kept by hand,
# read by nothing, and wrong in 19 of 90. The compiler's own parts, `orion_*`, are left out.
set -u
cd "$(dirname "$0")/.."

red="$(for dir in orbs/*/ kits/*/; do
    dir="${dir%/}"; orb="${dir##*/}"
    case "$orb" in (orion_*) continue ;; esac
    ls "$dir"/*.or > /dev/null 2>&1 || continue
    [ -f "$dir/Orb.toml" ] || { echo "$dir has no Orb.toml"; continue; }
    [ -f "$dir/README.md" ] || echo "$dir has no README.md"
    tr -d '\r' < "$dir/Orb.toml" | awk -v at="$dir/Orb.toml" -v orb="$orb" '
        /^name = "/ { if ($0 != "name = \"" orb "\"") print at ": the name is not the folder'"'"'s, " orb; name = 1; next }
        /^version = "[0-9]+\.[0-9]+\.[0-9]+"$/ { version = 1; next }
        /^description = ".+"$/ { description = 1; next }
        /^uses = ".+"$/ { next }
        /^[ \t]*(#.*)?$/ { next }
        { print at ": `" $0 "` does not belong here"; if (/^\[/) exit }
        END { if (!name) print at ": no name"; if (!version) print at ": no version as 1.2.3"; if (!description) print at ": no description" }'
done
grep -h '^description' orbs/*/Orb.toml kits/*/Orb.toml | tr -d '\r' | sort | uniq -d | sed 's/$/ stands in two orbs/')"

# Who says "proven by" something names a test or a file that is there. The bash of a Mac needs both brackets of a `case` in here.
there="$(grep -hoE '(define |^)test_[A-Za-z0-9_]+' orbs/*/*.or kits/*/*.or tests/*/*.or | sed 's/define //'; ls tests/suite/tests | sed 's/\.or$//')"
red="$red$(grep -oE 'proven by [A-Za-z0-9_./]+' orbs/*/*.or kits/*/*.or | sed 's|:proven by |: |; s|\.$||' | sort -u | awk '{ print $2, $1 }' | while read -r what where; do
    case "$what" in
        (test_*) printf '%s\n' "$there" | grep -qx "${what%.or}" || echo "$where there is no $what" ;;
        (*/*) [ -e "$what" ] || echo "$where there is no $what" ;;
    esac
done)"

if [ -n "$red" ]; then printf '%s\n' "$red" | sed 's/^/  FAIL  /'; exit 1; fi
echo "orb form ok"
