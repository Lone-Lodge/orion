#!/usr/bin/env bash
# shared_names_test.sh - a public name means one thing: no two orbs offer the same.
#
# A program that uses both has to say which, and one that worked stops building when an orb it never asked for
# takes the name. tools/shared_names.txt holds those that are left from before. It may only grow shorter.
set -u
cd "$(dirname "$0")/.."
. tools/orb_files.sh

now="$(for dir in orbs/*/ kits/*/ packs/*/; do
    dir="${dir%/}"; orb="${dir##*/}"
    case "$orb" in (orion_*) continue ;; esac
    files="$(orb_files "$dir")"
    # shellcheck disable=SC2086
    [ -z "$files" ] || cat $files | tr -d '\r' | awk -v orb="$orb" '
        /^public / { for (i = 2; i < NF; i++) if ($i == "define" || $i == "type") { name = $(i + 1); sub(/[^A-Za-z0-9_].*/, "", name); print name, orb; break } }' | sort -u
done | LC_ALL=C sort -u | awk '{ held[$1] = held[$1] " " $2; many[$1]++ } END { for (name in held) if (many[name] > 1) print name ":" held[name] }' | LC_ALL=C sort)"
before="$(tr -d '\r' < tools/shared_names.txt)"
new="$(LC_ALL=C comm -23 <(echo "$now") <(echo "$before"))"
gone="$(LC_ALL=C comm -13 <(echo "$now") <(echo "$before"))"
if [ -n "$new" ]; then
    echo "$new" | sed 's/^/  FAIL  in two orbs: /'
    echo "  Give the newer one a name of its own: \`dist/orbit.exe map <name>\` says who uses which."
    exit 1
fi
[ -z "$gone" ] || { echo "$gone" | sed 's/^/  FAIL  no longer shared, take it out of tools\/shared_names.txt: /'; exit 1; }
echo "shared names: none new, $(echo "$before" | grep -c .) left"
