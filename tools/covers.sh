#!/usr/bin/env bash
# covers.sh - which lines of the language and the engine do the tests run, and which do they not?
#
#   bash tools/covers.sh                  # every gate that runs programs here, then the count
#   bash tools/covers.sh orb_test sound   # only gates whose name contains a word; the others keep
#                                         # what they said last time
#   bash tools/covers.sh --count          # count again what is there
#
# A copy of the tree in dist/.covers/tree gets a compiler and an orbit that tell of each place
# they come to (ORION_COVERS, see `covers_ran` in runtime/orion_rt.c), and there the gates run as
# they are. Every program they build tells the same way. dist/.covers/ran/<gate> is what one gate
# came to, and tools/covers.or makes dist/covers.txt of it all, which examples/covers shows.
#
# It does not see what runs in a browser or in the C runtime, and what runs on the graphics card
# is counted by itself. It takes a
# quarter of an hour on four cores, so it is nobody's gate.
set -eu

# A place is named by its file in the tree, wherever the gate stood. What `orbit test` lays beside
# an orb to ask its tests is no part of it.
cd "$(dirname "$0")/.."
. tools/orb_files.sh
named() { sed -E 's#^.*/((orbs|kits|packs)/[^/]*/[^/]*\.or:)#\1#; s#^.*/(tools/orbit\.or:)#\1#' | grep -v '/__tests_'; }
if [ "${1:-}" = --names ]; then named; exit; fi

ROOT="$PWD" HOME_OF="$PWD/dist/.covers" TREE="$PWD/dist/.covers/tree"
[ -x dist/orion.exe ] && [ -x dist/orbit.exe ] || { echo "build first: bash tools/bootstrap.sh"; exit 1; }
ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true
mkdir -p "$HOME_OF/ran" "$HOME_OF/log"

# These time things, look at how a program is built, run what another runs, look at texts, or run only in a page or with the bare seed.
LEFT_OUT=" loops_test count_test value_check docs_check seed_check sends_test guard_test setup_test orb_deps orb_form_test shared_names_test "
GATES="test demos_smoke"
for f in tools/*_test.sh tools/*_check.sh; do
    name="$(basename "$f" .sh)"
    case "$LEFT_OUT" in *" $name "*) ;; *) GATES="$GATES $name" ;; esac
done

fresh_tree() {
    rm -rf "$TREE"; mkdir -p "$TREE/dist"
    git ls-files -z --cached --others --exclude-standard | tar --null --ignore-failed-read -T - -cf - 2>/dev/null | tar -xf - -C "$TREE"
    # Some gates ask git what is theirs.
    git -C "$TREE" init -q && git -C "$TREE" add -A
    cp dist/orion.exe "$TREE/dist/plain.exe"
    # What tells of every line takes clang minutes to make fast, and is run once.
    mkdir -p "$HOME_OF/bin"
    printf '#!/usr/bin/env bash\nfor a in "$@"; do shift; [ "$a" != -O2 ] || a=-O0; set -- "$@" "$a"; done\nexec "%s" "$@"\n' "$(command -v "${CLANG:-clang}")" > "$HOME_OF/bin/clang"
    chmod +x "$HOME_OF/bin/clang"
    export ORION_COVERS="$HOME_OF/ran/build"
    echo "==> a compiler and an orbit that tell where they have been"
    (cd "$TREE" && told tools/orion_driver.or orion orion_rt.c && told tools/orbit.or orbit orion_cli.c orion_rt.c live.c)
    case "$picked" in *lsp_test*) (cd "$TREE" && ORION_COVERS="$HOME_OF/ran/lsp_test" PATH="$HOME_OF/bin:$PATH" bash tools/build_lsp.sh) > "$HOME_OF/log/build_lsp.log" 2>&1 || true ;; esac
    unset ORION_COVERS
}

# told program name part-of-the-runtime...
told() {
    local from="$1" name="$2" parts=() part host=x86_64-unknown-linux-gnu mangle=e; shift 2
    for part in "$@"; do parts+=("runtime/$part"); done
    dist/plain.exe "$from" "dist/$name.ll" "$PWD/orbs" "--lib=$PWD/orbs" --quiet || return 1
    case "$(uname -s)" in
        Darwin) mangle=o; host=x86_64-apple-macosx; [ "$(uname -m)" != arm64 ] || host=arm64-apple-macosx ;;
        Linux) ;;
        *) echo "covers.sh runs on Linux and Mac"; return 1 ;;
    esac
    sed -e "2s#e-m:w#e-m:$mangle#" -e "3s#x86_64-pc-windows-msvc[0-9.]*#$host#" "dist/$name.ll" > "dist/$name.host.ll"
    "${CLANG:-clang}" -O0 -w "dist/$name.host.ll" "${parts[@]}" -lm -o "dist/$name.exe"
    rm "dist/$name.ll" "dist/$name.host.ll"
}

run_gate() {
    local t=$SECONDS word=ok
    rm -f "$HOME_OF/ran/$1" "$HOME_OF/ran/$1.marks"
    # A page tells of nothing, so the pictures are drawn in a window only.
    [ "$1" != screen_test ] || printf '#!/bin/sh\nexit 1\n' > "$HOME_OF/bin/node"
    [ "$1" = screen_test ] || rm -f "$HOME_OF/bin/node"
    [ ! -f "$HOME_OF/bin/node" ] || chmod +x "$HOME_OF/bin/node"
    # These play their pages in node, which can tell.
    case "$1" in speed_test|play_test) export ORION_COVERS_PAGES=1 NODE_OPTIONS="--require $TREE/tools/covers_page.js" ;; *) unset ORION_COVERS_PAGES NODE_OPTIONS ;; esac
    # Pictures and the orbs' tests are slow without -O2, and what is cut off in the middle looks as if nobody tested it.
    local most=900; case "$1" in screen_test|orb_test) most=3600 ;; esac
    (cd "$TREE" && unset CLANG && PATH="$HOME_OF/bin:$PATH" ORION_COVERS="$HOME_OF/ran/$1" timeout "$most" bash "tools/$1.sh") > "$HOME_OF/log/$1.log" 2>&1 || word=RED
    rm -f "$HOME_OF/ran/$1.marks"
    echo "$word" > "$HOME_OF/log/$1.word"
    printf '  %-4s %-24s %4ds %7d places\n' "$word" "$1" $((SECONDS - t)) "$(cat "$HOME_OF/ran/$1" 2>/dev/null | wc -l)"
}
export -f run_gate
export HOME_OF TREE

if [ "${1:-}" != --count ]; then
    picked=""
    for gate in $GATES; do
        [ $# -gt 0 ] || picked="$picked $gate"
        for word in "$@"; do case "$gate" in *"$word"*) picked="$picked $gate"; break ;; esac; done
    done
    [ -n "$picked" ] || { echo "no gate matches: $*"; exit 1; }
    fresh_tree
    # What tells of itself is slow. So the compiler does it for the gates that are about the compiler,
    # and the usual one builds the orbs' own tests and what waits for a program that is built anew.
    # Those that use every core go one at a time.
    whole="" rest="" orbs=""
    for gate in $picked; do
        case "$gate" in
            test) whole="$gate" ;;
            bridge_test|orb_test|screen_test|speed_test|play_test) orbs="$orbs $gate" ;;
            *) rest="$rest $gate" ;;
        esac
    done
    [ -z "$whole" ] || run_gate test
    [ -z "$rest" ] || printf '%s\n' $rest | xargs -P 4 -I{} bash -c 'run_gate {}'
    cp "$TREE/dist/plain.exe" "$TREE/dist/orion.exe"
    for gate in $orbs; do run_gate "$gate"; done
fi

# Every place once.
for file in "$HOME_OF"/ran/*; do
    case "$file" in *.marks|*/build) continue ;; esac
    named < "$file" | grep -E '^(orbs|kits|packs|tools)/' | sort -u > "$file.new" || true
    mv "$file.new" "$file"
done

echo "==> every place there is"
mkdir -p "$HOME_OF/places"; rm -f "$HOME_OF"/places/*
# An orb alone: what it says of the orbs it uses, they say themselves.
places() {
    dist/orion.exe "$1" places orbs kits packs 2>/dev/null | grep -E '^(IN|AT) ' | awk -v at="$1:" '
        /^IN / { mine = index($4, at) == 1 } mine' > "$HOME_OF/places/$(echo "$1" | tr / +)"
}
export -f places
{ for dir in orbs/*/ kits/*/ packs/*/; do orb_files "${dir%/}"; done; echo tools/orbit.or; } | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'places {}'
[ ! -f tools/covers.or ] || dist/orbit.exe run tools/covers.or
