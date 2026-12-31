# orb_files.sh - what an orb is, for the scripts: `. tools/orb_files.sh`.
#
#   is_orb orbs/physics            a folder with an Orb.toml, or with nothing but a lib.or
#   orb_files orbs/physics         its files, one a line; those that begin `with engine` are not the orb itself
#   orb_files orbs/physics engine  but these are
is_orb() { [ -f "$1/Orb.toml" ] || [ -f "$1/lib.or" ]; }
orb_files() {
    is_orb "$1" || return 0
    local file
    for file in "$1"/*.or; do
        case "${file##*/}" in (_*|"*.or") continue ;; esac
        [ "$(tr -d '\r' < "$file" | awk '/^[ \t]*(#.*)?$/ { next } { if (/^with /) print substr($0, 6); exit }')" = "${2:-}" ] && echo "$file"
    done
    return 0
}
export -f is_orb orb_files
