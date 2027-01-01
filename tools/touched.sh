#!/usr/bin/env bash
# touched.sh [base] - what the changes since they left `base` (origin/dev) touch and reach.
#
#   bash tools/touched.sh        # one line for each: file, orb, compiler, reached
#
#   file tools/orbit.or          it was changed (also what is not committed yet)
#   orb 2d                       an orb or kit whose files were changed
#   compiler                     the compiler or its runtime was, or an orb every program has
#   base                         or something that has no part in drawing or playing, so that
#                                the language, the tools or any program may lean on it
#   reached examples/first/...   a program or orb that is built with one of those orbs
#   within orbs/ui/ui.or        so is this, and it is read as a part of one that is reached
#
# Which orbs a program is made of is the compiler's own answer (`orion file.or orbs`), since
# most orbs are found by the names a program uses, with no `use` line. An orb that uses a
# name nobody has any more no longer leads anywhere, so its `use` lines are not enough either:
# what the programs were made of before the change is asked of `base` too.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
base="${1:-origin/dev}"
from="$(git merge-base "$base" HEAD)" || { echo "touched.sh: $base is not known here, git fetch origin dev" >&2; exit 1; }
mkdir -p "$ROOT/dist"
work="$(mktemp -d "$ROOT/dist/.touched.XXXXXX")"
trap 'rm -rf "$work"' EXIT
mkdir "$work/was"
files="$( { git diff --name-only --no-renames "$from"; git ls-files --others --exclude-standard; } | sort -u)"
printf '%s\n' $files | sed 's/^/file /'

all=""
# What is only written about an orb changes no program.
orbs="$(printf '%s\n' $files | grep -vE '/(Orb\.toml|README\.md)$' | sed -n -E 's#^(orbs|kits|packs)/([^/]+)/.*#\2#p' | sort -u)"
for orb in $orbs; do
    echo "orb $orb"
    case "$orb" in orion_lsp|orion_fmt|orion_map|orion_names|orion_split) ;; orion_*|core|iter|assert) all=yes ;; esac
done
case "$files" in *runtime/*|*tools/orion_driver.or*|*tools/bundle_orbs.sh*) all=yes ;; esac
[ -z "$all" ] || echo compiler
# An orb for games has `math` in it; the others are what everything stands on.
for orb in $orbs; do
    lib="orbs/$orb/lib.or"; [ -f "$lib" ] || lib="kits/$orb/lib.or"; [ -f "$lib" ] || lib="packs/$orb/lib.or"
    [ "$orb" = math ] || dist/orion.exe "$lib" orbs orbs kits packs 2>/dev/null | tr -d '\r' | grep -qx "ORB math" || { echo base; break; }
done
[ -n "$orbs$all" ] || exit 0

# But for those that miss a file until their gate has put it beside them.
entries() { (cd "$1" && ls orbs/*/lib.or kits/*/lib.or packs/*/lib.or examples/*/*.or templates/*/*.or tests/*/*.or tests/speed/*/*.or tools/orbit.or 2>/dev/null) | grep -vE '^tests/(broken_files|beside|open)/|^tests/page/stands.or'; }

# Every program and orb there is, and what each is made of, now and before.
made() {
    entries "$1" | xargs -n 12 -P "$(getconf _NPROCESSORS_ONLN)" bash -c '
        orion="$1" tree="$2" out="$3.$$"; shift 3
        for file in "$@"; do echo "OF $file"; "$orion" "$tree/$file" orbs "$tree/orbs" "$tree/kits" "$tree/packs" 2>/dev/null; done > "$out"
    ' _ "$ROOT/dist/orion.exe" "$1" "$2"
}
made "$ROOT" "$work/made.now"
if [ -z "$all" ]; then
    git archive "$from" orbs kits $(git ls-tree --name-only "$from" packs) examples templates tests tools/orbit.or | tar -x -C "$work/was"
    made "$work/was" "$work/made.then"
fi
entries "$ROOT" > "$work/there"
# What is read whole as a part of another that is reached needs no reading of its own.
cat "$work/there" "$work"/made.* | tr -d '\r' | awk -v all="$all" -v orbs="$(echo $orbs)" '
    BEGIN { n = split(orbs, o, " "); for (i = 1; i <= n; i++) hit[o[i]] = 1 }
    !/^(OF|ORB) / { there[$0] = 1; next }
    /^OF / { file = $2; split(file, p, "/"); orb = p[1] == "orbs" || p[1] == "kits" || p[1] == "packs"; if (all != "" || (orb && (p[2] in hit))) reached[file] = 1; next }
    /^ORB / { if ($2 in hit) reached[file] = 1; part[file, ++parts[file]] = $2 }
    END {
        for (file in reached) if (file in there) for (i = 1; i <= parts[file]; i++) {
            name = part[file, i]; dir = file; sub(/[^\/]*$/, "", dir)
            if (file ~ /^(orbs|kits|packs)\//) { inside["orbs/" name "/lib.or"] = 1; inside["kits/" name "/lib.or"] = 1; inside["packs/" name "/lib.or"] = 1 }
            else inside[dir name ".or"] = 1
        }
        for (file in reached) if (file in there) print ((file in inside) ? "within " : "reached ") file
    }
' | sort
