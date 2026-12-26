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
want names_sheet "orbs/orion_lsp/lib.or: sheets_with"
want orion_map "map_answer(files: list of map_file, words: list of text) -> text:"
if [ "$fail" = 0 ]; then echo "  map: ok"; else exit 1; fi
