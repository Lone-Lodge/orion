#!/usr/bin/env bash
# orb_versions_test.sh - is an orb's version raised as much as what it offers has changed, and otherwise left alone?
set -eu
cd "$(dirname "$0")/.."
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
mkdir -p "$work/tools" "$work/kits/hill"; cp tools/orb_versions.sh "$work/tools/"; cd "$work"
git init -q .; save() { git add -A; git -c user.name=a -c user.email=a@b.c commit -qm "$1"; }
echo 'version = "0.5.0"' > Orbit.toml
new() { mkdir -p "orbs/$1"; printf 'name = "%s"\nversion = "%s"\n' "$1" "$2" > "orbs/$1/Orb.toml"; printf 'public define high(x: number) -> number:\n    x + 1\n' > "orbs/$1/lib.or"; }
new still 0.1.0; new inside 0.1.4; new broken 0.1.4; new more 1.1.4; new gone 1.1.4; new by_hand 0.1.0
save first; echo '# later' >> Orbit.toml; save later
new born 0.1.0
printf 'public define high(x: number) -> number:\n    x + 2\n' > orbs/inside/lib.or
printf 'public define high(x: text) -> number:\n    1\n' > orbs/broken/lib.or
printf 'public define low() -> number: 0\n' >> orbs/more/lib.or
rm orbs/gone/lib.or; echo '# nothing' > orbs/gone/other.or
echo '# more' >> orbs/by_hand/lib.or; sed -i.old 's/0\.1\.0/0.3.0/' orbs/by_hand/Orb.toml; rm orbs/by_hand/*.old
want='broken 0.1.4 -> 0.2.0
gone 1.1.4 -> 2.0.0
inside 0.1.4 -> 0.1.5
more 1.1.4 -> 1.2.0'
got="$(bash tools/orb_versions.sh)"
[ "$got" = "$want" ] || { echo "  FAIL  wanted"; printf '%s\n' "$want"; echo "  and got"; printf '%s\n' "$got"; exit 1; }
[ -z "$(bash tools/orb_versions.sh)" ] || { echo "  FAIL  a second run raised them again"; exit 1; }
echo "orb versions ok"
