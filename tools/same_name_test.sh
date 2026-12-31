#!/usr/bin/env bash
# same_name_test.sh - a name that several orbs share means what the file that writes it has, or sees.
#
#     bash tools/same_name_test.sh
#
# A value, a function, a field, a parameter, a type and a choice, each beside each of the others in another orb.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
np() { cygpath -m "$1" 2>/dev/null || echo "$1"; }
[ -x "$ROOT/dist/orbit.exe" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$ROOT/dist/.same_name"
rm -rf "$WORK"; mkdir -p "$WORK"
node "$(np "$ROOT/tools/same_name_test.mjs")" "$(np "$ROOT")" "$(np "$WORK")"
