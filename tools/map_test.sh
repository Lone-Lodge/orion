#!/usr/bin/env bash
# map_test.sh - does `orbit map` find the sources, each of them once?
#
#   bash tools/map_test.sh
#
# What it says of a name is tested in the orb, orion_map.
set -u
cd "$(dirname "$0")/.."
fail=0
want() { # want <name> <text in the answer>
    said="$(dist/orbit.exe map "$1" | tr -d '\r')"
    case "$said" in *"$2"*) ;; *) echo "  FAIL $1: no \`$2\` in:"; echo "$said"; fail=1;; esac
}
want names_sheet "orion_names.names_sheet  orbs/orion_names/lib.or:"
want names_sheet "sheets_with"
want orion_map "map_answer(files: list of map_file, words: list of text) -> text:"
# Who knows the trade finds what we have by its own words.
for pair in "navmesh|type Paths" "raycast|define ray(" "prefab|make_template" "decal|SurfaceMark" "quaternion|quat_about" "lerp|define mix(" \
    "blend animation|MoveLayer" "spawn object|define create(" "collision layer|layers_of" "ragdoll|define fall(" "tween|define ease(" "instancing|define copies("; do
    said="$(dist/orbit.exe map ${pair%%|*} | tr -d '\r' | head -6)"
    case "$said" in *"${pair#*|}"*) ;; *) echo "  FAIL ${pair%%|*}: \`${pair#*|}\` is not among the first:"; echo "$said"; fail=1;; esac
done
if [ "$fail" = 0 ]; then echo "  map: ok"; else exit 1; fi
