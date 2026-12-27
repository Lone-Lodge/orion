#!/usr/bin/env bash
# orb_shapes.sh - every exported type and the fields it holds, written down.
#
#   bash tools/orb_shapes.sh            # rewrite tools/shapes/
#   bash tools/orb_shapes.sh --check    # fail if a committed file is stale
#
# WHY WRITE IT DOWN. The compiler already knows: `orion <file> symbols` prints
# `TYPE Name|field:type,...|orb` straight off the AST, before lowering renames
# anything. Knowing is not the same as noticing. A field that changes type, a
# field that moves, a field that quietly disappears - all of it is invisible in
# a review today, and a world snapshot is bytes on disk: a fact whose shape
# drifted is a save file that no longer loads.
#
# So the shape of every type becomes a line in a committed file, one file for each
# orb, and a change to one is a line in a diff someone has to look at. That is the rule the README already
# states - derive it, write it down, let the change show - applied to the thing
# a serialized world is most fragile about.
#
# It does NOT judge. A shape that changed on purpose is rewritten with the
# no-argument form and committed alongside the change that caused it.
#
# One parse per orb, no lowering: `symbols` answers before type checking, so an
# orb needs neither a main nor a green build to be listed.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORION="${ORION:-$ROOT/dist/orion.exe}"
ORBS="${ORBS:-$ROOT/orbs}"
OUT="$ROOT/tools/shapes"
export ORION ORBS

[ -x "$ORION" ] || { echo "no $ORION - bash tools/bootstrap.sh"; exit 1; }

# shapes_of lib.or: its lines, in the file $NOW/<orb>.txt if there are any.
shapes_of() {
    local orb; orb="$(basename "$(dirname "$1")")"
    # An orb compiled as the entry carries no OrbMark, so its OWN types come
    # back with an empty orb field - which is exactly how they are told apart
    # from the types of the orbs it uses.
    "$ORION" "$1" symbols "$ORBS" 2>/dev/null | tr -d '\r' \
        | awk -v orb="$orb" -F'|' '
            # TYPE is a record, SUM is a sum type. CONST is a value and not
            # a shape, so it is not one of these.
            /^TYPE |^SUM / && $NF == "" {
                split($1, head, " ")
                printf "%s %s.%s %s\n", head[1], orb, head[2], $2
            }' \
        | LC_ALL=C sort > "$NOW/$orb.txt"
    [ -s "$NOW/$orb.txt" ] || rm "$NOW/$orb.txt"
}
export -f shapes_of

export NOW="$ROOT/dist/.shapes"
rm -rf "$NOW" "$NOW.was"; mkdir -p "$NOW" "$NOW.was"
ls "$ORBS"/*/lib.or "$ROOT"/kits/*/lib.or 2>/dev/null \
    | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'shapes_of {}'
types=$(cat "$NOW"/*.txt | wc -l | tr -d ' ')

if [ "${1:-}" = "--check" ]; then
    # A checkout on Windows may have carriage returns.
    for file in "$OUT"/*.txt; do tr -d '\r' < "$file" > "$NOW.was/${file##*/}"; done
    if diff -r "$NOW.was" "$NOW" > "$NOW.diff"; then
        echo "  shapes: up to date ($types types)"
        exit 0
    fi
    echo "  shapes: STALE - a type's shape changed. The diff:"
    head -40 "$NOW.diff"
    echo "  (intended? run: bash tools/orb_shapes.sh, and commit it with the change)"
    exit 1
fi

mkdir -p "$OUT"
rm -f "$OUT"/*.txt
cp "$NOW"/*.txt "$OUT"
echo "wrote tools/shapes/ ($types types)"
