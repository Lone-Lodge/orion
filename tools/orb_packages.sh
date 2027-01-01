#!/usr/bin/env bash
# orb_packages.sh [version] [folder] - a small package of every orb and kit, so that an Orion need not hold them all.
#
#   bash tools/orb_packages.sh 0.2.0          # into dist/packages/0.2.0
#
#   physics.tar.gz      the orb as it lies here, with its source
#   outlines/           what an installed Orion has of the orbs it has not fetched: of each the orbs it is
#                       made with and the names it offers, which is all the compiler needs to say what a program reaches
#   outlines/sums       the sha256 of each package. `orbit` takes no other
#   outlines/from       where the packages are to be found
#
# `orbit` fetches what a program lacks when it is built (`fetch_what_lacks` in tools/orbit.or).
set -eu
cd "$(dirname "$0")/.."
version="${1:-$(date +%Y.%m.%d)}"
to="${2:-dist/packages/$version}"
ORION="$PWD/dist/orion.exe"
[ -x "$ORION" ] && [ -x dist/orbit.exe ] || { echo "build first: bash tools/bootstrap.sh"; exit 1; }
rm -rf "$to"; mkdir -p "$to/outlines"
to="$(cd "$to" && pwd)"
export ORION to
. tools/orb_files.sh

one() { # orbs/physics
    name="${1##*/}"
    out="$to/outlines/$1"
    mkdir -p "$out"
    # Only what git knows, all with one time and one owner: the same orb is the same package wherever it is made.
    git ls-files -z "$1" | tar --null -T - --sort=name --mtime='2000-01-01' --owner=0 --group=0 --numeric-owner -cf - | gzip -n > "$to/$name.tar.gz"
    said="$("$ORION" "$(orb_files "$1" | head -1)" orbs orbs kits packs | tr -d '\r' | sed -n 's/^ORB //p' | sort)"
    [ -n "$said" ] || [ "$name" = core ] || { echo "orb_packages: the compiler says nothing of $1" >&2; exit 1; }
    {
        awk -F'\t' -v name="$name" '$1 == name {print "# " $4 "."}' "$to/says"
        for orb in $said; do [ "$orb" = "$name" ] || echo "use $orb"; done
        sed -nE 's/^public define ([A-Za-z_0-9]+).*/public define \1()/p; s/^public type ([A-Za-z_0-9]+).*/public type \1: a: number/p' $(orb_files "$1") | sort -u
    } > "$out/lib.or"
    [ ! -f "$1/Orb.toml" ] || cp "$1/Orb.toml" "$out/"
    for more in $(orb_files "$1" engine) $(orb_files "$1" "no main"); do cp "$more" "$out/"; done
}
export -f one
dist/orbit.exe orbs --plain | tr -d '\r' > "$to/says"
ls -d orbs/*/ kits/*/ packs/*/ | sed 's|/$||' | xargs -P "$(nproc)" -I{} bash -euc 'one {}'
rm "$to/says"
(cd "$to" && sha256sum -- *.tar.gz | sed 's/ [ *]/ /; s/\.tar\.gz$//' > outlines/sums)
echo "https://github.com/Lone-Lodge/orion/releases/download/v$version" > "$to/outlines/from"
echo "$(wc -l < "$to/outlines/sums") packages in $to, $(du -ch "$to"/*.tar.gz | tail -1 | cut -f1)"
