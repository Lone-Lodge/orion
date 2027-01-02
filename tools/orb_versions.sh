#!/usr/bin/env bash
# orb_versions.sh [since] - raises the version of each orb and kit that is another than it was at `since`, which is the
# commit that Orion's own version was raised in last. `tools/cl.sh version` runs it, so nobody has to think of it.
#
# A public line that is gone or reads otherwise breaks who uses the orb: 0.1.4 becomes 0.2.0, and 1.1.4 becomes 2.0.0.
# A new public line makes 1.1.4 into 1.2.0. Everything else, and all that is only new before 1.0.0, is the last number.
set -eu
cd "$(dirname "$0")/.."
now="$(sed -n 's/^version = "\(.*\)"$/\1/p' Orbit.toml | head -1)"
since="${1:-$(git log -1 --format=%H -S"version = \"$now\"" -- Orbit.toml)}"
offers() { tr -d '\r' | sed -nE 's/^public ((define|type|const|external|event|component|singleton|data) .*)$/\1/p' | sed -E 's/[ ]*#.*$//; s/\):.*$/)/; s/( ->[^:]*):.*$/\1/' | sort -u; }

for dir in orbs/*/ kits/*/ packs/*/; do
    dir="${dir%/}"; toml="$dir/Orb.toml"
    case "$dir" in (orbs/orion_*) continue ;; esac  # the compiler's own have Orion's version
    [ -f "$toml" ] || continue
    # One that was not there has the version it was born with, and one raised by hand keeps that.
    was="$(git show "$since:$toml" 2>/dev/null | sed -n 's/^version = "\(.*\)".*$/\1/p')" || continue
    [ -n "$was" ] && grep -q "^version = \"$was\"" "$toml" || continue
    files() { git ls-tree --name-only "$since" "$dir/" | grep '\.or$' || true; }
    [ -n "$(git diff --name-only "$since" -- "$dir/*.or")" ] || continue
    before="$(files | while read -r f; do git show "$since:$f"; done | offers)"
    after="$(cat "$dir"/*.or | offers)"
    IFS=. read -r major minor patch <<< "$was"
    if [ -n "$(comm -23 <(printf '%s\n' "$before") <(printf '%s\n' "$after"))" ]; then
        [ "$major" = 0 ] && next="0.$((minor + 1)).0" || next="$((major + 1)).0.0"
    elif [ "$major" != 0 ] && [ "$before" != "$after" ]; then next="$major.$((minor + 1)).0"
    else next="$major.$minor.$((patch + 1))"; fi
    sed -i.old "s/^version = \"$was\"/version = \"$next\"/" "$toml" && rm "$toml.old"
    echo "${dir#*/} $was -> $next"
done
